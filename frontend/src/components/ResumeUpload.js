import React, { useState } from "react";
import { useAuth } from "../context/AuthContext";

export default function ResumeUpload() {
  const [file, setFile] = useState(null);
  const [message, setMessage] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const { token } = useAuth();

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!file) return setMessage("Please select a file first");
    
    setMessage(null);
    setIsLoading(true);

    try {
      const form = new FormData();
      form.append("file", file);

      const res = await fetch(
        `${process.env.REACT_APP_API_BASE_URL || "http://localhost:8000"}/upload-resume`,
        {
          method: "POST",
          headers: { Authorization: `Bearer ${token}` },
          body: form,
        }
      );

      if (!res.ok) throw new Error(await res.text());
      setMessage("✅ Uploaded successfully!");
      setFile(null);
      e.target.reset();
    } catch (err) {
      setMessage(`❌ Error: ${err.message}`);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-2">
      <div className="file-upload-area">
        <input 
          type="file" 
          onChange={(e) => setFile(e.target.files[0])}
          className="hidden"
          id="file-upload"
          accept=".pdf,.doc,.docx"
        />
        <label htmlFor="file-upload" className="cursor-pointer">
          <div className="text-2xl mb-1">📁</div>
          <p>Click to select a resume file</p>
          <p className="text-sm" style={{color: "#bbb"}}>PDF, DOC, DOCX supported</p>
          {file && (
            <p style={{color: "#10b981", fontWeight: 500, marginTop: 6}}>Selected: {file.name}</p>
          )}
        </label>
      </div>
      
      <button 
        type="submit" 
        disabled={isLoading || !file}
        className="btn-primary"
      >
        {isLoading ? "⏳ Uploading..." : "🚀 Upload Resume"}
      </button>
      
      {message && (
        <div className={message.includes("❌") ? "error-message" : "success-message"}>
          {message}
        </div>
      )}
    </form>
  );
}