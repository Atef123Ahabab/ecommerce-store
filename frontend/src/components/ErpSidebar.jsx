import React, { useState } from "react";
import { Link } from "react-router-dom";
import { Box, Drawer, List, ListItemButton, ListItemText, Typography, Divider, IconButton } from "@mui/material";
import CloseIcon from "@mui/icons-material/Close";
import { ERP_ROLES, getModulesForRole } from "../config/erpRoles";

const MODULE_LINKS = {
  executive: { label: "Executive Dashboard", to: "/dashboard/executive" },
  users: { label: "User & Employee Management", to: "/admin" },
  products: { label: "Product & Catalogue", to: "/admin" },
  inventory: { label: "Inventory & Warehouse", to: "/dashboard/inventory" },
  dealer: { label: "Dealer & Distributor", to: "/dealer" },
  sales: { label: "Sales & Orders", to: "/dashboard/sales" },
  purchase: { label: "Purchase & Suppliers", to: "/dashboard/inventory" },
  finance: { label: "Accounting & Finance", to: "/dashboard/finance" },
  hr: { label: "HR & Payroll", to: "/dashboard/hr" },
  support: { label: "Customer Support", to: "/profile" },
  reports: { label: "Reports & Analytics", to: "/dashboard/executive" },
  security: { label: "Security & Audit", to: "/admin" },
  store: { label: "Browse Catalogue", to: "/catalog" },
};

export default function ErpSidebar() {
  const [open, setOpen] = useState(false);
  const role = localStorage.getItem("role") || "CUSTOMER";
  const roleInfo = ERP_ROLES[role] || ERP_ROLES.CUSTOMER;
  const modules = getModulesForRole(role);

  return (
    <>
      {/* Left-edge trigger */}
      <Box
        onMouseEnter={() => setOpen(true)}
        sx={{
          position: "fixed",
          top: 0,
          left: 0,
          width: 16,
          height: "100vh",
          zIndex: 1300,
          cursor: "pointer",
        }}
      />
      <Drawer
        anchor="left"
        open={open}
        onClose={() => setOpen(false)}
        PaperProps={{
          onMouseLeave: () => setOpen(false),
          sx: { bgcolor: "#111827", color: "#fff", width: 290, borderRight: "1px solid #1f2937" },
        }}
      >
        <Box sx={{ p: 2, display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <Box>
            <Typography variant="h6" sx={{ color: "#fbbf24", fontWeight: 800 }}>
              LUXMATE ERP
            </Typography>
            <Typography variant="caption" sx={{ color: "#9ca3af" }}>
              {roleInfo.label}
            </Typography>
          </Box>
          <IconButton onClick={() => setOpen(false)} sx={{ color: "#fff" }}>
            <CloseIcon />
          </IconButton>
        </Box>
        <Divider sx={{ bgcolor: "#1f2937" }} />
        <List disablePadding>
          {modules.map((mod) => {
            const link = MODULE_LINKS[mod] || MODULE_LINKS.store;
            return (
              <ListItemButton
                key={mod}
                component={Link}
                to={link.to}
                onClick={() => setOpen(false)}
                sx={{ "&:hover": { bgcolor: "#1f2937" } }}
              >
                <ListItemText primary={link.label} primaryTypographyProps={{ sx: { color: "#e5e7eb" } }} />
              </ListItemButton>
            );
          })}
        </List>
      </Drawer>
    </>
  );
}
