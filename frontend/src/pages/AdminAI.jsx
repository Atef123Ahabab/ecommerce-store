import React, { useState } from "react";
import { Box, Typography, Tabs, Tab, TextField, Button, Paper } from "@mui/material";
import ai from "../api/ai";

export default function AdminAI() {
  const [tab, setTab] = useState(0);
  const [pdfFile, setPdfFile] = useState(null);
  const [descInput, setDescInput] = useState({ name: "", voltage: "", wattage: "", warranty: "" });
  const [ocrFile, setOcrFile] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleTabChange = (_, v) => setTab(v);

  const runPdfImport = async () => {
    if (!pdfFile) return;
    setLoading(true);
    try {
      const r = await ai.uploadImport(pdfFile);
      setResult(r);
    } catch (e) { setResult({ error: e.response?.data || e.message }); }
    setLoading(false);
  };

  const runDescribe = async () => {
    setLoading(true);
    try {
      const r = await ai.describe(descInput);
      setResult(r);
    } catch (e) { setResult({ error: e.response?.data || e.message }); }
    setLoading(false);
  };

  const runOcr = async () => {
    if (!ocrFile) return;
    setLoading(true);
    try {
      const r = await ai.ocr(ocrFile);
      setResult(r);
    } catch (e) { setResult({ error: e.response?.data || e.message }); }
    setLoading(false);
  };

  return (
    <Box sx={{ p: 3 }}>
      <Typography variant="h4" gutterBottom>AI Admin</Typography>
      <Tabs value={tab} onChange={handleTabChange} sx={{ mb: 2 }}>
        <Tab label="PDF Import" />
        <Tab label="Describe Product" />
        <Tab label="OCR Image" />
      </Tabs>

      {tab === 0 && (
        <Box>
          <input type="file" accept=".pdf" onChange={(e) => setPdfFile(e.target.files[0])} />
          <Button variant="contained" sx={{ ml: 2 }} onClick={runPdfImport} disabled={loading || !pdfFile}>Upload PDF</Button>
        </Box>
      )}

      {tab === 1 && (
        <Box sx={{ display: "grid", gap: 1, maxWidth: 500 }}>
          {Object.keys(descInput).map((k) => (
            <TextField key={k} size="small" label={k} value={descInput[k]}
              onChange={(e) => setDescInput({ ...descInput, [k]: e.target.value })} />
          ))}
          <Button variant="contained" onClick={runDescribe} disabled={loading}>Generate Description</Button>
        </Box>
      )}

      {tab === 2 && (
        <Box>
          <input type="file" accept="image/*" onChange={(e) => setOcrFile(e.target.files[0])} />
          <Button variant="contained" sx={{ ml: 2 }} onClick={runOcr} disabled={loading || !ocrFile}>Run OCR</Button>
        </Box>
      )}

      {result && (
        <Paper sx={{ p: 2, mt: 3, maxHeight: 400, overflow: "auto" }}>
          <pre>{JSON.stringify(result, null, 2)}</pre>
        </Paper>
      )}
    </Box>
  );
}
