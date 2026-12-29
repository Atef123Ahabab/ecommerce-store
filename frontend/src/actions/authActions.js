import API from "../services/api";

/**
 * Log in the user and store the access token.
 * @param {string} username
 * @param {string} password
 * @param {Function} login Function to update the auth state.
 * @returns {Promise<Object>} Response data or error.
 */
export const login = async (username, password, login) => {
    try {
        const { data } = await API.post("login/", { username, password });
        const { access, role, username: uname } = data;

        // Save token to localStorage
        localStorage.setItem("drjToken", access);
        localStorage.setItem("access", access);
        if (role) localStorage.setItem("role", role);
        if (uname) localStorage.setItem("username", uname);

        // Call login function to update auth state
        login();

        return { success: true, message: "Login successful!" };
    } catch (error) {
        const status = error?.response?.status;
        const detail = error?.response?.data?.error || error?.response?.data?.detail || error?.message;
        console.error("Login failed:", status, detail, error);
        return { success: false, message: detail ? `${detail} (${status ?? "network"})` : "Invalid credentials" };
    }
};

export const logout = async () => {
    // Call backend to blacklist refresh token, then clear local session.
    const { getRefresh, getToken, clearSession } = await import("../api/auth");
    const refresh = getRefresh();
    try {
        if (refresh) {
            await fetch(`${import.meta.env.VITE_API_URL || "http://127.0.0.1:8000/api"}/logout/`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    Authorization: `Bearer ${getToken()}`,
                },
                body: JSON.stringify({ refresh }),
            });
        }
    } catch { /* network failure — still clear local session */ }
    clearSession();
    return { success: true };
};

/**
 * Register a new user.
 * @param {string} username
 * @param {string} email
 * @param {string} password
 * @returns {Promise<Object>} Response data or error.
 */
export const register = async (username, email, password) => {
    try {
        await API.post("register/", { username, email, password });
        return { success: true, message: "Registration successful!" };
    } catch (error) {
        console.log(error);
        return { success: false, message: "Error during registration" };
    }
};

/**
 * Fetch the user's profile.
 * @returns {Promise<Object>} User profile data or error.
 */
export const fetchProfile = async () => {
    try {
        const { data } = await API.get("profile/");
        return { success: true, profile: data };
    } catch (error) {
        return {
            success: false,
            message: "Error fetching profile. Please log in.",
        };
    }
};

/**
 * Fetch admin-only data.
 * @returns {Promise<Object>} Admin data or error.
 */
export const fetchAdminData = async () => {
    try {
        const { data } = await API.get("admin/");
        return {
            success: true,
            message: data.message,
            adminDetails: data.adminDetails,
        };
    } catch (error) {
        return { success: false, message: "Access denied. Admins only." };
    }
};


// =========================================================
// ShopHub feature helpers (products, upload, admin, billing)
// =========================================================

export const fetchProducts = async (params = {}) => {
    try {
        const { data } = await API.get("products/", { params });
        return { success: true, ...data };
    } catch (error) {
        return { success: false, message: "Failed to load products" };
    }
};

export const createProduct = async (formData) => {
    try {
        const { data } = await API.post("products/create/", formData, {
            headers: { "Content-Type": "multipart/form-data" },
        });
        return { success: true, product: data };
    } catch (error) {
        return { success: false, message: "Upload failed" };
    }
};

export const fetchPendingProducts = async () => {
    try {
        const { data } = await API.get("admin/products/pending/");
        return { success: true, products: data };
    } catch (error) {
        return { success: false, message: "Access denied. Admins only." };
    }
};

export const moderateProduct = async (id, status) => {
    try {
        const { data } = await API.patch(`products/${id}/moderate/`, { status });
        return { success: true, product: data };
    } catch (error) {
        return { success: false, message: "Moderation failed" };
    }
};

export const changeUserRole = async (userId, role) => {
    try {
        const { data } = await API.patch(`admin/users/${userId}/role/`, { role });
        return { success: true, user: data };
    } catch (error) {
        return { success: false, message: "Role change failed" };
    }
};

export const startCheckout = async () => {
    try {
        const { data } = await API.post("billing/checkout/");
        return { success: true, url: data.url };
    } catch (error) {
        return { success: false, message: "Checkout failed" };
    }
};
