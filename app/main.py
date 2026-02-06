from fastapi import FastAPI, Depends, HTTPException, status, UploadFile, File, Body
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi.responses import FileResponse
from fastapi.openapi.utils import get_openapi
from fastapi.security import OAuth2PasswordBearer
import os
from dotenv import load_dotenv
import shutil

from fastapi.middleware.cors import CORSMiddleware # CORS middleware

from app import models, schemas
from app.database import engine, get_db
from app.utils.resume_parser import extract_text_from_file  # Resume parser util

# ------------------ SETUP ------------------
models.Base.metadata.create_all(bind=engine)
app = FastAPI()
load_dotenv()

# Security / Auth
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
SECRET_KEY = os.getenv("SECRET_KEY", "fallbacksecret")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")

# ------------------ GEMINI SETUP ------------------
import google.generativeai as genai

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise RuntimeError("⚠️ GEMINI_API_KEY not found in .env file")

# Configure Gemini
genai.configure(api_key=GEMINI_API_KEY)
gemini_model = genai.GenerativeModel("gemini-2.5-flash")

# ------------------ CUSTOM OPENAPI (JWT in Swagger UI) ------------------
def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    openapi_schema = get_openapi(
        title="Resume Builder API",
        version="1.0.0",
        description="Upload, parse, analyze resumes with JWT authentication",
        routes=app.routes,
    )
    openapi_schema["components"]["securitySchemes"] = {
        "BearerAuth": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
        }
    }
    for path in openapi_schema["paths"].values():
        for method in path.values():
            method.setdefault("security", [{"BearerAuth": []}])
    app.openapi_schema = openapi_schema
    return app.openapi_schema

app.openapi = custom_openapi

# ------------------ UTILS ------------------
def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    user = db.query(models.User).filter(models.User.id == int(user_id)).first()
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    return user

# ------------------ ROUTES ------------------
@app.post("/register", response_model=schemas.UserResponse)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(models.User.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    # Truncate password to 72 bytes for bcrypt
    safe_password = user.password.encode("utf-8")[:72].decode("utf-8", "ignore")
    hashed_pw = pwd_context.hash(safe_password)
    new_user = models.User(email=user.email, hashed_password=hashed_pw, username=user.username)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@app.post("/login", response_model=schemas.Token)
def login(login_data: schemas.UserLogin = Body(...), db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == login_data.email).first()
    if not user or not pwd_context.verify(login_data.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")

    access_token = create_access_token(data={"sub": str(user.id)})
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/upload-resume")
def upload_resume(file: UploadFile = File(...), db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    uploads_dir = "uploads"
    os.makedirs(uploads_dir, exist_ok=True)
    file_path = os.path.join(uploads_dir, f"user_{current_user.id}_{file.filename}")

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        new_resume = models.Resume(
            filename=file.filename,
            filepath=file_path,
            user_id=current_user.id,
            uploaded_at=datetime.utcnow()
        )
        db.add(new_resume)
        db.commit()
        db.refresh(new_resume)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

    return {"message": "Resume uploaded successfully", "resume_id": new_resume.id}

@app.get("/resumes")
def list_resumes(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    resumes = db.query(models.Resume).filter(models.Resume.user_id == current_user.id).all()
    return [{"id": r.id, "filename": r.filename, "uploaded_at": r.uploaded_at} for r in resumes]

@app.get("/resumes/{resume_id}")
def download_resume(resume_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    resume = db.query(models.Resume).filter(models.Resume.id == resume_id, models.Resume.user_id == current_user.id).first()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    return FileResponse(resume.filepath, filename=resume.filename)

@app.get("/resumes/{resume_id}/extract")
def extract_resume_text(resume_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    resume = db.query(models.Resume).filter(models.Resume.id == resume_id, models.Resume.user_id == current_user.id).first()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    text = extract_text_from_file(resume.filepath)
    return {"resume_id": resume.id, "filename": resume.filename, "extracted_text": text}

# ------------------ NEW GEMINI ANALYSIS ROUTE ------------------
@app.get("/resumes/{resume_id}/analyze")
def analyze_resume(resume_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    resume = db.query(models.Resume).filter(models.Resume.id == resume_id, models.Resume.user_id == current_user.id).first()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")

    text = extract_text_from_file(resume.filepath)
    if not text:
        raise HTTPException(status_code=400, detail="Could not extract text from resume")

    prompt = f"""
You are an AI resume coach. Reorganize and analyze the following resume text. 

Provide the output in this structured format only:

1. **Work Experience**  
    - Summarize and suggest improvements (e.g., quantify achievements, add technologies, highlight leadership).  

2. **Education**  
    - Summarize and suggest improvements (e.g., coursework, GPA, projects).  

3. **Skills**  
    - List current skills from resume.  
    - Suggest additional technical and soft skills relevant for software engineering roles.  

4. **Projects (if any)**  
    - Summarize existing projects.  
    - Suggest improvements (e.g., technologies used, metrics, links).  

5. **ATS Keywords**  
    - Provide a list of important keywords missing that improve Applicant Tracking System (ATS) ranking.  

6. **Overall Improvements**  
    - Formatting and clarity changes.  
    - Extra sections to add (e.g., certifications, achievements, open-source contributions).  
    - Anything else to make this resume stand out for software engineering jobs.  

Resume Text:
{text}
"""

    try:
        response = gemini_model.generate_content([{"role": "user", "parts": [{"text": prompt}]}])
        suggestions = response.text
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Gemini API error: {str(e)}")

    return {"resume_id": resume.id, "filename": resume.filename, "analysis": suggestions}

@app.get("/")
def root():
    return {"message": "Resume Builder API is running 🚀"}

origins = [
    "http://localhost:3000",  # React dev server
    "http://127.0.0.1:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,        # or ["*"] for testing
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



### To run the app: uvicorn app.main:app --reload
### to activate .venv: .venv\Scripts\Activate.ps1
