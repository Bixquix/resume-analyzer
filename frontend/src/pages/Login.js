import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { apiFetch } from "../Api";

export default function Login() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState(null);
  const { login } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      const data = await apiFetch("/login", null, {
        method: "POST",
        body: JSON.stringify({ email, password }),
      });
      login(data.access_token);
      navigate("/dashboard");
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div className="glass-card">
      <h2 className="text-lg font-semibold mb-2 text-center">Login</h2>
      <form onSubmit={handleSubmit} className="space-y-2">
        <input placeholder="Email" value={email} onChange={(e) => setEmail(e.target.value)} />
        <input type="password" placeholder="Password" value={password} onChange={(e) => setPassword(e.target.value)} />
        <button className="btn-primary">Login</button>
        {error && <div className="error-message">{error}</div>}
      </form>
    </div>
  );
}