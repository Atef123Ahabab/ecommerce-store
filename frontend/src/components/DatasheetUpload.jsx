import { useState } from "react";
import { Button, Stack, Snackbar, Alert } from "@mui/material";
import CloudUploadIcon from "@mui/icons-material/CloudUpload";
import axios from "axios";
import { getToken } from "../api/auth";

const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000/api";

export const DatasheetUpload = ({ productId, kind = "datasheet", label = "Upload PDF" }) => {
  const [snack, setSnack] = useState({ open: false, msg: "", sev: "success" });
  const [busy, setBusy] = useState(false);

  const onChange = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setBusy(true);
    try {
      const fd = new FormData();
      fd.append("file", file);
      fd.append("kind", kind);
      const r = await axios.post(`${API}/catalog/products/${productId}/upload-datasheet/`, fd, {
        headers: { Authorization: `Bearer ${getToken()}`, "Content-Type": "multipart/form-data" },
      });
      setSnack({ open: true, msg: `Uploaded: ${r.data.url}`, sev: "success" });
    } catch (err) {
      setSnack({ open: true, msg: err?.response?.data?.detail || err.message, sev: "error" });
    } finally {
      setBusy(false);
    }
  };

  return (
    <Stack direction="row" spacing={1} alignItems="center">
      <Button component="label" variant="outlined" startIcon={<CloudUploadIcon />} disabled={busy}>
        {label}
        <input type="file" hidden accept=".pdf" onChange={onChange} />
      </Button>
      <Snackbar open={snack.open} autoHideDuration={4000} onClose={() => setSnack({ ...snack, open: false })}>
        <Alert severity={snack.sev}>{snack.msg}</Alert>
      </Snackbar>
    </Stack>
  );
};
