import axios from "axios";

const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000/api";
const aiClient = axios.create({
  baseURL: `${API_URL}/ai/`,
  headers: { "Content-Type": "application/json" },
});

export const ai = {
  ocr: (file) => {
    const form = new FormData();
    form.append("file", file);
    return aiClient.post("ocr/", form, { headers: { "Content-Type": "multipart/form-data" } }).then(r => r.data);
  },
  chat: (message, session_id = "default", history = []) =>
    aiClient.post("chat/", { message, session_id, history }).then(r => r.data),
  search: (q, limit = 12) =>
    aiClient.get("search/", { params: { q, limit } }).then(r => r.data),
  describe: (payload) => aiClient.post("describe/", payload).then(r => r.data),
  compare: (product_ids) => aiClient.post("compare/", { product_ids }).then(r => r.data),
  recommend: (product_id) => aiClient.get(`recommend/${product_id}/`).then(r => r.data),
  uploadImport: (file) => {
    const form = new FormData();
    form.append("file", file);
    return aiClient.post("import/upload/", form, {
      headers: { "Content-Type": "multipart/form-data" },
    }).then(r => r.data);
  },
  getImport: (jobId) => aiClient.get(`import/${jobId}/`).then(r => r.data),
  editImportProduct: (pk, edited) => aiClient.patch(`import/${pk}/edit/`, { edited }).then(r => r.data),
  approveImport: (jobId, product_ids) => aiClient.post(`import/${jobId}/approve/`, { product_ids }).then(r => r.data),
  deleteImport: (jobId) => aiClient.delete(`import/${jobId}/`).then(r => r.data),
};

export default ai;
