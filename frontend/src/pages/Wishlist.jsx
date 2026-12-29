import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Container, Grid, Card, CardContent, CardMedia, Typography, Button, Stack } from "@mui/material";
import { getToken } from "../api/auth";
import axios from "axios";

const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000/api";

const Wishlist = () => {
  const [items, setItems] = useState([]);

  const load = () => {
    axios.get(`${API}/catalog/wishlist/`, { headers: { Authorization: `Bearer ${getToken()}` } })
      .then((r) => setItems(r.data))
      .catch(() => setItems([]));
  };

  useEffect(load, []);

  const remove = (id) => {
    axios.delete(`${API}/catalog/wishlist/${id}/`, { headers: { Authorization: `Bearer ${getToken()}` } })
      .then(load);
  };

  return (
    <Container maxWidth="xl" sx={{ pt: { xs: 13, md: 15 }, pb: 6 }}>
      <Typography variant="h4" gutterBottom>My Wishlist</Typography>
      {items.length === 0 && <Typography color="text.secondary">No saved products yet.</Typography>}
      <Grid container spacing={2}>
        {items.map((w) => (
          <Grid item xs={12} sm={6} md={4} lg={3} key={w.id}>
            <Card>
              <CardMedia component="img" height="160"
                image={w.product_image || "/placeholder.png"} alt={w.product_name}
                sx={{ objectFit: "contain", p: 2, background: "#F8FAFC" }} />
              <CardContent>
                <Typography variant="subtitle1" fontWeight={700} noWrap>{w.product_name}</Typography>
                <Stack direction="row" spacing={1} sx={{ mt: 1 }}>
                  <Button size="small" variant="outlined" component={Link} to={`/product/${w.product_slug || ""}`}>View</Button>
                  <Button size="small" color="error" onClick={() => remove(w.id)}>Remove</Button>
                </Stack>
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>
    </Container>
  );
};

export default Wishlist;
