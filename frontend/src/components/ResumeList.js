import React, { useEffect, useState } from "react";
import { apiFetch } from "../Api.js";
import { useAuth } from "../context/AuthContext";

export default function ResumeList() {
  const [resumes, setResumes] = useState([]);
  const [error, setError] = useState(null);
  const { token } = useAuth();
  const [analysis, setAnalysis] = useState({});
  const [loadingId, setLoadingId] = useState(null);

  const loadResumes = async () => {
    try {
      const data = await apiFetch("/resumes", token, { method: "GET" });
      setResumes(data);
    } catch (err) {
      setError(err.message);
    }
  };

  useEffect(() => {
    loadResumes();
  }, []);

  const download = async (id, filename) => {
    try {
      const blob = await apiFetch(`/resumes/${id}`, token, { method: "GET" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = filename;
      a.click();
      URL.revokeObjectURL(url);
    } catch (err) {
      alert("Download error: " + err.message);
    }
  };

  const extract = async (id) => {
    try {
      const data = await apiFetch(`/resumes/${id}/extract`, token, { method: "GET" });
      alert("Extracted text:\n" + data.extracted_text);
    } catch (err) {
      alert("Extract error: " + err.message);
    }
  };

  const analyze = async (id) => {
    setLoadingId(id);
    try {
      const data = await apiFetch(`/resumes/${id}/analyze`, token, { method: "GET" });
      setAnalysis((prev) => ({ ...prev, [id]: data.analysis }));
    } catch (err) {
      alert("Analyze error: " + err.message);
    } finally {
      setLoadingId(null);
    }
  };

  return (
    <div>
      <button onClick={loadResumes} className="btn-secondary mb-2" style={{width: "auto", padding: "6px 16px", fontSize: "0.95rem"}}>Refresh</button>
      {error && <div className="error-message">{error}</div>}
      <ul style={{padding: 0, margin: 0}}>
        {resumes.map((r) => (
          <li
            key={r.id}
            className="resume-item"
            style={{listStyle: "none"}}
          >
            <div className="font-semibold">{r.filename}</div>
            <div className="text-sm" style={{color: "#bbb"}}>
              Uploaded: {new Date(r.uploaded_at).toLocaleString()}
            </div>

            <div className="flex gap-2 mt-2">
              <button
                onClick={() => download(r.id, r.filename)}
                className="btn-secondary"
                style={{width: "auto", padding: "4px 12px", fontSize: "0.93rem"}}
              >
                Download
              </button>
              <button
                onClick={() => extract(r.id)}
                className="btn-secondary"
                style={{width: "auto", padding: "4px 12px", fontSize: "0.93rem"}}
              >
                Extract
              </button>
              <button
                onClick={() => analyze(r.id)}
                disabled={loadingId === r.id}
                className="btn-primary"
                style={{width: "auto", padding: "4px 12px", fontSize: "0.93rem"}}
              >
                {loadingId === r.id ? "Analyzing..." : "Analyze"}
              </button>
            </div>

            {/* Show analysis result inline */}
            {analysis[r.id] && (
              <div className="analysis-result">
                <div className="font-semibold mb-1" style={{fontSize: "1rem"}}>Analysis Result</div>
                <pre>{analysis[r.id]}</pre>
              </div>
            )}
          </li>
        ))}
      </ul>
    </div>
  );
}