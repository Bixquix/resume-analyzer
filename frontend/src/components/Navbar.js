import React from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Navbar() {
  const { token, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  return (
    <nav className="navbar-glass flex justify-between items-center mb-4">
      <div style={{ display: "flex", alignItems: "center", gap: "16px" }}>
        <Link to="/" className="navbar-link" style={{ width: "auto", padding: "6px 16px", fontSize: "1.25rem" }}>
          Home
        </Link>
        {token && (
          <Link to="/dashboard" className="navbar-link" style={{ width: "auto", padding: "6px 16px", fontSize: "1.25rem" }}>
            Dashboard
          </Link>
        )}
      </div>
      <div style={{ display: "flex", alignItems: "center", gap: "16px" }}>
        {!token ? (
          <>
            <Link to="/login" style={{ width: "auto", padding: "6px 16px", fontSize: "0.95rem" }}  className="btn-tertiary">
              Login
            </Link>
            <Link to="/register" style={{ width: "auto", padding: "6px 16px", fontSize: "0.95rem" }}  className="btn-tertiary">
              Register
            </Link>
          </>
        ) : (
          <button
            onClick={handleLogout}
            className="btn-secondary"
            style={{ width: "auto", padding: "6px 16px", fontSize: "0.95rem" }}
          >
            Logout
          </button>
        )}
      </div>
    </nav>
  );
}