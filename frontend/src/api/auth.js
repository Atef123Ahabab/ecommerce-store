const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000/api";

export const getToken = () =>
  localStorage.getItem("drjToken") || localStorage.getItem("access") || localStorage.getItem("token") || "";

export const getRefresh = () => localStorage.getItem("refresh") || "";

export const getRole = () => localStorage.getItem("role") || "";

export const isDealerRole = () =>
  ["ADMIN", "DEALER", "DISTRIBUTOR", "SALES_REP"].includes(getRole());

export const setSession = (data) => {
  if (data.access) localStorage.setItem("access", data.access);
  if (data.refresh) localStorage.setItem("refresh", data.refresh);
  if (data.role) localStorage.setItem("role", data.role);
};

export const clearSession = () => {
  ["access", "refresh", "role", "token"].forEach((k) => localStorage.removeItem(k));
};

export const login = (username, password) =>
  fetch(`${API}/login/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password }),
  }).then(async (r) => {
    if (!r.ok) throw new Error("Invalid credentials");
    const data = await r.json();
    setSession(data);
    return data;
  });

export const register = (username, email, password) =>
  fetch(`${API}/register/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, email, password }),
  }).then(async (r) => {
    if (!r.ok) throw new Error("Registration failed");
    return r.json();
  });

export const profile = () =>
  fetch(`${API}/profile/`, {
    headers: { Authorization: `Bearer ${getToken()}` },
  }).then((r) => r.json());

export const refreshToken = () =>
  fetch(`${API}/login/refresh/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ refresh: getRefresh() }),
  }).then((r) => r.json());

// Aliases for the login/register pages
export const loginApi = (username, password) => login(username, password);
export const registerApi = (username, email, password) =>
  register({ username, email, password });

export const isAdmin = () => getRole() === "ADMIN";
