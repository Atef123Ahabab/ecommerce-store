import API from "../services/api";
import React, { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { Box, Typography, Grid, Paper } from "@mui/material";
import { ERP_ROLES } from "../config/erpRoles";

const KPIS = {
  executive: [
    { title: "Total Revenue", value: "৳ 12.4M", sub: "+12% this month" },
    { title: "Pending Approvals", value: "8", sub: "Dealer & Products" },
    { title: "Inventory Value", value: "৳ 4.1M", sub: "3 Warehouses" },
    { title: "Outstanding Payments", value: "৳ 850K", sub: "Dealers" },
  ],
  sales: [
    { title: "Total Sales", value: "৳ 3.2M", sub: "Monthly" },
    { title: "Pending Quotations", value: "14", sub: "Awaiting reply" },
    { title: "Conversion Rate", value: "68%", sub: "Dealer leads" },
    { title: "Sales Reps", value: "12", sub: "Active" },
  ],
  inventory: [
    { title: "Total Stock", value: "18,400", sub: "Units" },
    { title: "Low Stock Alerts", value: "6", sub: "Below reorder" },
    { title: "Incoming Shipments", value: "4", sub: "This week" },
    { title: "Damaged Items", value: "12", sub: "Reported" },
  ],
  finance: [
    { title: "Receivables", value: "৳ 920K", sub: "Dealers" },
    { title: "Payables", value: "৳ 410K", sub: "Suppliers" },
    { title: "Monthly Profit", value: "৳ 1.8M", sub: "+8%" },
    { title: "Unpaid Invoices", value: "18", sub: "Action needed" },
  ],
  hr: [
    { title: "Total Employees", value: "48", sub: "Across branches" },
    { title: "Present Today", value: "44", sub: "92%" },
    { title: "Pending Leaves", value: "5", sub: "Requires approval" },
    { title: "Payroll Due", value: "৳ 320K", sub: "This month" },
  ],
};

export default function ErpDashboard({ type: propType }) {
  const [live, setLive] = useState(null);
  useEffect(() => {
    API.get("erp/summary/").then((r) => setLive(r.data)).catch(() => {});
  }, []);
  const { type } = useParams();
  const dashboardType = propType || type || "executive";
  const kpis = KPIS[dashboardType] || KPIS.executive;

  return (
    <Box sx={{ p: 4, minHeight: "85vh", bgcolor: "#0b0f1a", color: "#fff" }}>
      <Typography variant="h4" sx={{ color: "#fbbf24", fontWeight: 800, mb: 1 }}>
        Luxmate {dashboardType.toUpperCase()} Dashboard
      </Typography>
      <Typography variant="body2" sx={{ color: "#9ca3af", mb: 4 }}>
        Role-based ERP module view {live && `— Role: ${live.role}`}
      </Typography>

      <Grid container spacing={3}>
        {kpis.map((k) => (
          <Grid item xs={12} sm={6} md={3} key={k.title}>
            <Paper sx={{ p: 3, bgcolor: "#111827", color: "#fff", border: "1px solid #1f2937", borderRadius: 3 }}>
              <Typography variant="caption" sx={{ color: "#9ca3af" }}>{k.title}</Typography>
              <Typography variant="h5" sx={{ fontWeight: 800, my: 1 }}>{k.value}</Typography>
              <Typography variant="caption" sx={{ color: "#34d399" }}>{k.sub}</Typography>
            </Paper>
          </Grid>
        ))}
      </Grid>
    </Box>
  );
}
