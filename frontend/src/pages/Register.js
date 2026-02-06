import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { apiFetch } from "../Api";

export default function Register() {
  const [email, setEmail] = useState("");
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState(null);
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      await apiFetch("/register", null, {
        method: "POST",
        body: JSON.stringify({ email, username, password }),
      });
      navigate("/login");
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div className="glass-card">
      <h2 className="text-lg font-semibold mb-2 text-center">Register</h2>
      <form onSubmit={handleSubmit} className="space-y-2">
        <input placeholder="Email" value={email} onChange={(e) => setEmail(e.target.value)} />
        <input placeholder="Username" value={username} onChange={(e) => setUsername(e.target.value)} />
        <input type="password" placeholder="Password" value={password} onChange={(e) => setPassword(e.target.value)} />
        <button className="btn-primary">Register</button>
        {error && <div className="error-message">{error}</div>}
      </form>
    </div>
  );
}
