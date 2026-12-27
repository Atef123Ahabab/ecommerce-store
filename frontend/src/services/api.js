import axios from "axios";

const API = axios.create({
  withCredentials: true,
    baseURL: import.meta.env.VITE_API_URL || "http://127.0.0.1:8000/api/",
});

// Request interceptor
API.interceptors.request.use(
    (config) => {
        // Check if the request is for an endpoint that doesn't require a token
        const noAuthEndpoints = ["register/", "login/"];
        const isNoAuthEndpoint = noAuthEndpoints.some((endpoint) =>
            config.url?.includes(endpoint)
        );

        // Skip attaching the token for these endpoints
        if (!isNoAuthEndpoint) {
            const token = localStorage.getItem("drjToken") || localStorage.getItem("access");
            if (token) {
                config.headers.Authorization = `Bearer ${token}`;
            }
        }

        return config;
    },
    (error) => {
        // Handle request errors
        return Promise.reject(error);
    }
);

// Response interceptor
API.interceptors.response.use(
    (response) => response, // Pass successful responses
    (error) => {
        const status = error.response?.status;

        if (status === 401 || status === 403) {
            // Only clear token and redirect if the failing request was NOT a login/register attempt
            const url = error.config?.url || "";
            const isAuthCall = url.includes("login/") || url.includes("register/");

            if (!isAuthCall) {
                localStorage.removeItem("drjToken");
                localStorage.removeItem("access");
                if (window.location.pathname !== "/login") {
                    window.location.href = "/login";
                }
            }
        }

        // Reject the error to handle it elsewhere if needed
        return Promise.reject(error);
    }
);

export default API;
