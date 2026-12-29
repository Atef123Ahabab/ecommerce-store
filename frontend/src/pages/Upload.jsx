import { useEffect, useState } from "react";
import {
  Box, Typography, TextField, Button, Stack, MenuItem, Select,
  FormControl, InputLabel, Snackbar, Alert,
} from "@mui/material";
import { fetchCategories, createProduct } from "../api/catalog";
import { getToken } from "../api/auth";

const Upload = () => {
  const [categories, setCategories] = useState([]);
  const [form, setForm] = useState({
    category: "", subcategory: "", sku: "", model_number: "",
    name: "", description: "", warranty: "", datasheet_url: "",
    price: "", stock: "", dealer_price: "", images: [],
  });
  const [snack, setSnack] = useState({ open: false, msg: "", sev: "success" });

  useEffect(() => { fetchCategories().then((r) => setCategories(r.data)); }, []);

  const parent = categories.find((c) => c.id === form.category);

  const submit = () => {
    createProduct(form, getToken())
      .then(() => setSnack({ open: true, msg: "Product submitted (PENDING)", sev: "success" }))
      .catch((e) => setSnack({ open: true, msg: e.message, sev: "error" }));
  };

  return (
    <Box sx={{ p: 3, maxWidth: 700 }}>
      <Typography variant="h4" gutterBottom>Upload Product</Typography>
      <Stack spacing={2}>
        <FormControl fullWidth>
          <InputLabel>Category</InputLabel>
          <Select value={form.category} label="Category"
            onChange={(e) => setForm({ ...form, category: e.target.value, subcategory: "" })}>
            {categories.map((c) => <MenuItem key={c.id} value={c.id}>{c.name}</MenuItem>)}
          </Select>
        </FormControl>
        {parent?.children?.length > 0 && (
          <FormControl fullWidth>
            <InputLabel>Subcategory</InputLabel>
            <Select value={form.subcategory} label="Subcategory"
              onChange={(e) => setForm({ ...form, subcategory: e.target.value })}>
              {parent.children.map((c) => <MenuItem key={c.id} value={c.id}>{c.name}</MenuItem>)}
            </Select>
          </FormControl>
        )}
        <TextField label="SKU" value={form.sku} onChange={(e) => setForm({ ...form, sku: e.target.value })} />
        <TextField label="Model Number" value={form.model_number} onChange={(e) => setForm({ ...form, model_number: e.target.value })} />
        <TextField label="Name" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} />
        <TextField label="Description" multiline rows={3} value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} />
        <TextField label="Warranty" value={form.warranty} onChange={(e) => setForm({ ...form, warranty: e.target.value })} />
        <TextField label="Datasheet URL" value={form.datasheet_url} onChange={(e) => setForm({ ...form, datasheet_url: e.target.value })} />
        <TextField label="Price" type="number" value={form.price} onChange={(e) => setForm({ ...form, price: e.target.value })} required />
        <TextField label="Stock" type="number" value={form.stock} onChange={(e) => setForm({ ...form, stock: e.target.value })} />
        <TextField label="Dealer Price (optional)" type="number" value={form.dealer_price} onChange={(e) => setForm({ ...form, dealer_price: e.target.value })} />
        <Button variant="outlined" component="label">
          Choose Images (1–5)
          <input type="file" hidden multiple accept="image/*"
            onChange={(e) => setForm({ ...form, images: Array.from(e.target.files || []) })} />
        </Button>
        {form.images.length > 0 && (
          <Typography variant="caption">{form.images.length} image(s) selected</Typography>
        )}
        <Button variant="contained" onClick={submit}>Submit</Button>
      </Stack>
      <Snackbar open={snack.open} autoHideDuration={3000} onClose={() => setSnack({ ...snack, open: false })}>
        <Alert severity={snack.sev}>{snack.msg}</Alert>
      </Snackbar>
    </Box>
  );
};

export default Upload;
