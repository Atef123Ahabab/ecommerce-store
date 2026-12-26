import React, { useState } from "react";
import {
  Box, Typography, Tabs, Tab, TextField, Button, Paper,
  Table, TableHead, TableRow, TableCell, TableBody,
  CircularProgress, Alert, IconButton,
} from "@mui/material";
import DeleteIcon from "@mui/icons-material/Delete";
import CheckIcon from "@mui/icons-material/Check";
import ai from "../api/ai";

export default function AdminAI() {
  const [tab, setTab] = useState(0);

  // PDF import state
  const [pdfFile, setPdfFile] = useState(null);
  const [job, setJob] = useState(null);
  const [rows, setRows] = useState([]);
  const [jobLoading, setJobLoading] = useState(false);

  // Describe state
  const [descInput, setDescInput] = useState({ name: "", voltage: "", wattage: "", warranty: "" });
  const [descResult, setDescResult] = useState(null);
  const [descLoading, setDescLoading] = useState(false);

  // OCR state
  const [ocrFile, setOcrFile] = useState(null);
  const [ocrResult, setOcrResult] = useState(null);
  const [ocrLoading, setOcrLoading] = useState(false);

  const [error, setError] = useState("");

  // ─── PDF flow ────────────────────────────────────────────────
  const uploadPdf = async () => {
    if (!pdfFile) return;
    setError(""); setJobLoading(true); setRows([]);
    try {
      const res = await ai.uploadImport(pdfFile);
      const jobId = res.job_id;
      setJob({ id: jobId, status: res.status });
      // Poll for preview ready
      for (let i = 0; i < 30; i++) {
        await new Promise(r => setTimeout(r, 2000));
        const detail = await ai.getImport(jobId);
        if (detail.status === "PREVIEW" || detail.status === "SAVED") {
          setJob(detail);
          setRows(detail.products || []);
          break;
        }
        if (detail.status === "FAILED") {
          throw new Error("Job failed: " + (detail.error || "unknown"));
        }
      }
    } catch (e) {
      setError(e.response?.data?.error || e.message || "Upload failed");
    }
    setJobLoading(false);
  };

  const updateRow = async (idx, field, value) => {
    const row = rows[idx];
    const newEdited = { ...(row.edited || row.raw || {}), [field]: value };
    setRows(prev => {
      const copy = [...prev];
      copy[idx] = { ...row, edited: newEdited };
      return copy;
    });
    try {
      await ai.editImportProduct(row.id, newEdited);
    } catch (e) { /* ignore inline errors */ }
  };

  const approveAll = async () => {
    if (!job) return;
    setJobLoading(true);
    try {
      const ids = rows.filter(r => r.status !== "REJECTED").map(r => r.id);
      const res = await ai.approveImport(job.id, ids);
      setJob({ ...job, status: "SAVED", products: rows });
      setError("");
      alert(`✅ Approved ${res.created} products. Errors: ${res.errors?.length || 0}`);
    } catch (e) {
      setError(e.response?.data?.error || e.message);
    }
    setJobLoading(false);
  };

  const rejectRow = async (idx) => {
    const row = rows[idx];
    setRows(prev => {
      const copy = [...prev];
      copy[idx] = { ...row, status: "REJECTED" };
      return copy;
    });
    try {
      await ai.editImportProduct(row.id, { ...(row.edited || row.raw || {}), _status: "REJECTED" });
    } catch (e) { /* ignore */ }
  };

  // ─── Describe flow ───────────────────────────────────────────
  const runDescribe = async () => {
    setError(""); setDescLoading(true);
    try {
      const r = await ai.describe(descInput);
      setDescResult(r);
    } catch (e) { setError(e.response?.data?.error || e.message); }
    setDescLoading(false);
  };

  // ─── OCR flow ────────────────────────────────────────────────
  const runOcr = async () => {
    if (!ocrFile) return;
    setError(""); setOcrLoading(true);
    try {
      const r = await ai.ocr(ocrFile);
      setOcrResult(r);
    } catch (e) { setError(e.response?.data?.error || e.message); }
    setOcrLoading(false);
  };

  return (
    <Box sx={{ p: 3 }}>
      <Typography variant="h4" gutterBottom>AI Admin</Typography>
      {error && <Alert severity="error" sx={{ mb: 2 }} onClose={() => setError("")}>{error}</Alert>}

      <Tabs value={tab} onChange={(_, v) => setTab(v)} sx={{ mb: 2 }}>
        <Tab label="PDF Import" />
        <Tab label="Describe Product" />
        <Tab label="OCR Image" />
      </Tabs>

      {/* ─── PDF Import tab ───────────────────────────────── */}
      {tab === 0 && (
        <Box>
          <Paper sx={{ p: 2, mb: 2, display: "flex", gap: 2, alignItems: "center" }}>
            <input type="file" accept=".pdf"
                   onChange={(e) => setPdfFile(e.target.files[0])} />
            <Button variant="contained"
                    disabled={jobLoading || !pdfFile}
                    onClick={uploadPdf}>
              {jobLoading ? <CircularProgress size={20} /> : "Upload PDF"}
            </Button>
            {job && (
              <Typography variant="body2" sx={{ ml: 2 }}>
                Job #{job.id} — <b>{job.status}</b>
              </Typography>
            )}
          </Paper>

          {rows.length > 0 && (
            <>
              <Paper sx={{ overflow: "auto", maxHeight: 500 }}>
                <Table size="small" stickyHeader>
                  <TableHead>
                    <TableRow>
                      <TableCell>#</TableCell>
                      <TableCell>SKU</TableCell>
                      <TableCell>Name</TableCell>
                      <TableCell>Price</TableCell>
                      <TableCell>Warranty</TableCell>
                      <TableCell>Category</TableCell>
                      <TableCell>Actions</TableCell>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    {rows.map((r, idx) => {
                      const d = r.edited || r.raw || {};
                      return (
                        <TableRow key={r.id} sx={{ opacity: r.status === "REJECTED" ? 0.4 : 1 }}>
                          <TableCell>{idx + 1}</TableCell>
                          <TableCell>
                            <TextField size="small" variant="standard"
                                       value={d.sku || ""}
                                       onChange={(e) => updateRow(idx, "sku", e.target.value)} />
                          </TableCell>
                          <TableCell>
                            <TextField size="small" variant="standard"
                                       value={d.name || ""}
                                       onChange={(e) => updateRow(idx, "name", e.target.value)} />
                          </TableCell>
                          <TableCell>
                            <TextField size="small" variant="standard"
                                       value={d.price || ""}
                                       onChange={(e) => updateRow(idx, "price", e.target.value)} />
                          </TableCell>
                          <TableCell>
                            <TextField size="small" variant="standard"
                                       value={d.warranty || ""}
                                       onChange={(e) => updateRow(idx, "warranty", e.target.value)} />
                          </TableCell>
                          <TableCell>{d.category || ""}</TableCell>
                          <TableCell>
                            <IconButton color="success" size="small"
                                        disabled={r.status === "REJECTED"}
                                        onClick={() => approveAll()} title="Approve all">
                              <CheckIcon />
                            </IconButton>
                            <IconButton color="error" size="small"
                                        onClick={() => rejectRow(idx)} title="Reject row">
                              <DeleteIcon />
                            </IconButton>
                          </TableCell>
                        </TableRow>
                      );
                    })}
                  </TableBody>
                </Table>
              </Paper>
              <Button variant="contained" color="success"
                      sx={{ mt: 2 }} disabled={jobLoading}
                      onClick={approveAll}>
                Approve All ({rows.filter(r => r.status !== "REJECTED").length})
              </Button>
            </>
          )}
        </Box>
      )}

      {/* ─── Describe tab ─────────────────────────────────── */}
      {tab === 1 && (
        <Box sx={{ display: "grid", gap: 1, maxWidth: 500 }}>
          {Object.keys(descInput).map(k => (
            <TextField key={k} size="small" label={k} value={descInput[k]}
                       onChange={e => setDescInput({ ...descInput, [k]: e.target.value })} />
          ))}
          <Button variant="contained" disabled={descLoading} onClick={runDescribe}>
            {descLoading ? <CircularProgress size={20} /> : "Generate Description"}
          </Button>
          {descResult && (
            <Paper sx={{ p: 2, mt: 2 }}>
              <pre>{JSON.stringify(descResult, null, 2)}</pre>
            </Paper>
          )}
        </Box>
      )}

      {/* ─── OCR tab ──────────────────────────────────────── */}
      {tab === 2 && (
        <Box>
          <Paper sx={{ p: 2, display: "flex", gap: 2, alignItems: "center" }}>
            <input type="file" accept="image/*"
                   onChange={e => setOcrFile(e.target.files[0])} />
            <Button variant="contained" disabled={ocrLoading || !ocrFile} onClick={runOcr}>
              {ocrLoading ? <CircularProgress size={20} /> : "Run OCR"}
            </Button>
          </Paper>
          {ocrResult && (
            <Paper sx={{ p: 2, mt: 2 }}>
              <pre>{JSON.stringify(ocrResult, null, 2)}</pre>
            </Paper>
          )}
        </Box>
      )}
    </Box>
  );
}
