import React from "react";
import { Navigate } from "react-router-dom";
import { getRole } from "../api/auth";

export default function RequireRole({ roles, children }) {
  const role = getRole();
  if (!roles || roles.length === 0) return children;
  if (!roles.includes(role)) return <Navigate to="/profile" replace />;
  return children;
}
