import axios from "axios";

const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000/api";

export const fetchCategories = () => axios.get(`${API}/catalog/categories/`);
export const fetchProducts = (params = {}) =>
  axios.get(`${API}/catalog/products/`, { params });
export const fetchProduct = (slug) =>
  axios.get(`${API}/catalog/products/${slug}/`);
export const createProduct = (data, token) => {
  const fd = new FormData();
  Object.entries(data).forEach(([k, v]) => {
    if (v === "" || v === undefined || v === null) return;
    if (k === "images") {
      Array.from(v || []).forEach((f) => fd.append("images", f));
    } else {
      fd.append(k, v);
    }
  });
  return axios.post(`${API}/catalog/products/create/`, fd, {
    headers: {
      Authorization: `Bearer ${token}`,
      "Content-Type": "multipart/form-data",
    },
  });
};
export const moderateProduct = (pk, status, token) =>
  axios.patch(`${API}/catalog/products/${pk}/moderate/`, { status }, {
    headers: { Authorization: `Bearer ${token}` },
  });
export const pendingProducts = (token) =>
  axios.get(`${API}/catalog/admin/products/pending/`, {
    headers: { Authorization: `Bearer ${token}` },
  });
export const importProducts = (file, token) => {
  const fd = new FormData();
  fd.append("file", file);
  return axios.post(`${API}/catalog/admin/products/import/`, fd, {
    headers: {
      Authorization: `Bearer ${token}`,
      "Content-Type": "multipart/form-data",
    },
  });
};
