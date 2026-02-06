import React from "react";
import ResumeUpload from "../components/ResumeUpload";
import ResumeList from "../components/ResumeList";

export default function Dashboard() {
  return (
    <div style={{width: "100%"}}>
      <div className="glass-card dashboard-card text-center mb-2">
        <h3 className="text-lg font-semibold mb-2 flex items-center justify-center">
          <span className="mr-2">📤</span> Upload Resume
        </h3>
        <ResumeUpload />
      </div>
      <div className="glass-card dashboard-card text-center">
        <h3 className="text-lg font-semibold mb-2 flex items-center justify-center">
          <span className="mr-2">📄</span> Your Resumes
        </h3>
        <ResumeList />
      </div>
    </div>
  );
}