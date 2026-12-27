import React, { useEffect, useState } from "react";
import API from "../services/api";

const ENDPOINTS = {
  inventory: "erp/inventory/",
  purchase: "erp/purchase/",
  finance: "erp/finance/",
  hr: "erp/hr/",
  approvals: "erp/approvals/",
};

export default function ErpModulePage({ module }) {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");
  useEffect(() => {
    API.get(ENDPOINTS[module] || "erp/summary/")
      .then((r) => setData(r.data))
      .catch((e) => setError(e?.response?.data?.detail || "Load failed"));
  }, [module]);

  return (
    <div style={{ padding: 32, color: "#fff", background: "#0b0f1a", minHeight: "85vh" }}>
      <h2 style={{ color: "#fbbf24", textTransform: "capitalize" }}>{module} Module</h2>
      {error && <p style={{ color: "#f87171" }}>{error}</p>}
      {!data && !error && <p>Loading…</p>}
      {data && (
        <pre style={{ background: "#111827", padding: 16, borderRadius: 12, overflow: "auto" }}>
          {JSON.stringify(data, null, 2)}
        </pre>
      )}
    </div>
  );
}
