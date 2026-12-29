import { useEffect, useState } from "react";
import {
  Box, Typography, Table, TableHead, TableRow, TableCell, TableBody,
  Button, Stack, Snackbar, Alert, Paper,
} from "@mui/material";
import { pendingProducts, moderateProduct, importProducts } from "../api/catalog";
import { getToken, getRole } from "../api/auth";
import { Link } from "react-router-dom";

const AdminGuard = () => {
  const role = getRole();
  if (role !== "ADMIN") {
    return (
      <Box sx={{ p: 4, pt: { xs: 13, md: 15 }, textAlign: "center" }}>
        <Typography variant="h5" gutterBottom>Admin access only</Typography>
        <Button component={Link} to="/" variant="contained">Go home</Button>
      </Box>
    );
  }
  return <Admin />;
};

const Admin = () => {
  const [pending, setPending] = useState([]);
  const [snack, setSnack] = useState({ open: false, msg: "", sev: "success" });
  const [file, setFile] = useState(null);

  const load = () => {
    pendingProducts(getToken())
      .then((r) => setPending(r.data.results || r.data))
      .catch((e) => setSnack({ open: true, msg: e.message, sev: "error" }));
  };

  useEffect(() => { load(); }, []);

  const moderate = (pk, status) =>
    moderateProduct(pk, status, getToken())
      .then(() => { load(); setSnack({ open: true, msg: `Product ${status}`, sev: "success" }); })
      .catch((e) => setSnack({ open: true, msg: e.message, sev: "error" }));

  const onImport = () => {
    if (!file) return;
    importProducts(file, getToken())
      .then((r) => setSnack({ open: true, msg: `Imported ${r.data.created} rows`, sev: "success" }))
      .catch((e) => setSnack({ open: true, msg: e.message, sev: "error" }));
  };

  return (
    <Box sx={{ p: 3 }}>
      <Typography variant="h4" gutterBottom>Admin · Product Moderation</Typography>

      <Paper sx={{ p: 2, mb: 3 }}>
        <Typography variant="h6">Bulk Import (CSV / XLSX)</Typography>
        <Stack direction="row" spacing={2} sx={{ mt: 1 }}>
          <Button variant="outlined" component="label">
            {file ? file.name : "Choose CSV / XLSX"}
            <input type="file" hidden accept=".csv,.xlsx"
              onChange={(e) => setFile(e.target.files?.[0] || null)} />
          </Button>
          <Button variant="contained" onClick={onImport} disabled={!file}>Upload</Button>
        </Stack>
      </Paper>

      <Typography variant="h6">Pending Products ({pending.length})</Typography>
      <Table size="small">
        <TableHead>
          <TableRow>
            <TableCell>SKU</TableCell>
            <TableCell>Name</TableCell>
            <TableCell>Category</TableCell>
            <TableCell>Status</TableCell>
            <TableCell align="right">Actions</TableCell>
          </TableRow>
        </TableHead>
        <TableBody>
          {pending.map((p) => (
            <TableRow key={p.id}>
              <TableCell>{p.sku}</TableCell>
              <TableCell>{p.name}</TableCell>
              <TableCell>{p.category?.name}</TableCell>
              <TableCell>{p.status}</TableCell>
              <TableCell align="right">
                <Button size="small" color="success" onClick={() => moderate(p.id, "APPROVED")}>Approve</Button>
                <Button size="small" color="error" onClick={() => moderate(p.id, "REJECTED")}>Reject</Button>
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>

      <Snackbar open={snack.open} autoHideDuration={3000} onClose={() => setSnack({ ...snack, open: false })}>
        <Alert severity={snack.sev}>{snack.msg}</Alert>
      </Snackbar>
    </Box>
  );
};

export default AdminGuard;
