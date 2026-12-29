import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  Box, Container, Grid, Card, CardContent, CardMedia, Typography,
  TextField, MenuItem, Select, FormControl, InputLabel, Pagination,
  Chip, Stack, List, ListItemButton, ListItemText, Paper, Divider,
} from "@mui/material";
import { fetchCategories, fetchProducts } from "../api/catalog";
import { isDealerRole } from "../api/auth";
import { Reveal } from "../components/motion/Reveal";
import { GlowCard } from "../components/motion/GlowCard";
import { CompareDrawer } from "../components/CompareDrawer";
import { QuickView } from "../components/QuickView";
import { Button } from "@mui/material";
import { tokens } from "../theme/tokens";

const Catalog = () => {
  const [categories, setCategories] = useState([]);
  const [products, setProducts] = useState([]);
  const [meta, setMeta] = useState({ page: 1, pages: 1, total: 0 });
  const [compareSlugs, setCompareSlugs] = useState([]);
  const [compareOpen, setCompareOpen] = useState(false);
  const [quickProduct, setQuickProduct] = useState(null);
  const [filters, setFilters] = useState({
    q: "", category: "", brand: "", minPrice: "", maxPrice: "",
    sort: "newest", page: 1, limit: 12,
  });

  useEffect(() => { fetchCategories().then((r) => setCategories(r.data)); }, []);

  useEffect(() => {
    const params = Object.fromEntries(
      Object.entries(filters).filter(([, v]) => v !== "" && v != null)
    );
    fetchProducts(params).then((r) => {
      setProducts(r.data.results || []);
      setMeta({ page: r.data.page, pages: r.data.pages, total: r.data.total });
    });
  }, [filters]);

  const set = (patch) => setFilters((f) => ({ ...f, ...patch, page: 1 }));

  return (
    <Container maxWidth="xl" sx={{ pt: { xs: 13, md: 15 }, pb: 6 }}>
      <Box sx={{ display: "flex", gap: 3, alignItems: "flex-start" }}>
        {/* Sidebar */}
        <Paper
          sx={{
            width: 280, p: 2, position: "sticky", top: 88,
            maxHeight: "calc(100vh - 100px)", overflowY: "auto",
            display: { xs: "none", md: "block" },
            borderRadius: tokens.radii.lg, boxShadow: tokens.shadows.card,
          }}
        >
          <Typography variant="h6" gutterBottom>Categories</Typography>
          <List dense>
            <ListItemButton selected={!filters.category} onClick={() => set({ category: "" })}>
              <ListItemText primary="All" />
            </ListItemButton>
            {categories.map((c) => (
              <Box key={c.id}>
                <ListItemButton selected={filters.category === c.slug} onClick={() => set({ category: c.slug })}>
                  <ListItemText primary={c.name} />
                </ListItemButton>
                {c.children?.map((ch) => (
                  <ListItemButton key={ch.id} sx={{ pl: 4 }}
                    selected={filters.category === ch.slug}
                    onClick={() => set({ category: ch.slug })}>
                    <ListItemText primary={ch.name} />
                  </ListItemButton>
                ))}
                <Divider />
              </Box>
            ))}
          </List>
        </Paper>

        {/* Main */}
        <Box sx={{ flex: 1 }}>
          <Typography variant="h4" gutterBottom>
            Luxmate Catalogue {meta.total ? `(${meta.total})` : ""}
          </Typography>

          <Stack direction="row" spacing={2} sx={{ mb: 3, flexWrap: "wrap" }}>
            <TextField label="Search" value={filters.q} onChange={(e) => set({ q: e.target.value })} />
            <TextField label="Brand" value={filters.brand} onChange={(e) => set({ brand: e.target.value })} />
            <TextField label="Min Price" type="number" value={filters.minPrice}
              onChange={(e) => set({ minPrice: e.target.value })} sx={{ width: 130 }} />
            <TextField label="Max Price" type="number" value={filters.maxPrice}
              onChange={(e) => set({ maxPrice: e.target.value })} sx={{ width: 130 }} />
            <FormControl sx={{ minWidth: 160 }}>
              <InputLabel>Sort</InputLabel>
              <Select value={filters.sort} label="Sort" onChange={(e) => set({ sort: e.target.value })}>
                <MenuItem value="newest">Newest</MenuItem>
                <MenuItem value="price_asc">Price ↑</MenuItem>
                <MenuItem value="price_desc">Price ↓</MenuItem>
                <MenuItem value="oldest">Oldest</MenuItem>
              </Select>
            </FormControl>
          </Stack>

          <Grid container spacing={2}>
            {products.map((p, idx) => (
              <Grid item xs={12} sm={6} md={4} lg={3} key={p.id}>
                <Reveal delay={idx * 0.03}>
                  <GlowCard>
                    <Card component={Link} to={`/product/${p.slug}`} sx={{ textDecoration: "none", boxShadow: "none", height: "100%" }}>
                      <CardMedia component="img" height="160"
                        image={p.images?.[0]?.image || "/placeholder.png"} alt={p.name}
                        sx={{ objectFit: "contain", p: 2, background: "#F8FAFC" }} />
                      <CardContent>
                        <Typography variant="subtitle1" noWrap fontWeight={700}>{p.name}</Typography>
                        <Typography variant="caption" color="text.secondary">{p.sku}</Typography>
                        {p.variants?.[0] && (
                          <Stack direction="row" spacing={1} alignItems="center" sx={{ mt: 1 }}>
                            <Typography variant="h6">৳{p.variants[0].effective_price}</Typography>
                            {isDealerRole() && p.variants[0].dealer_price && (
                              <Chip label="Dealer" size="small" color="primary" />
                            )}
                          </Stack>
                        )}
                        <Stack direction="row" spacing={1} sx={{ mt: 1 }}>
                          {p.is_new_arrival && <Chip label="New" size="small" color="success" />}
                          {p.is_featured && <Chip label="Featured" size="small" color="warning" />}
                        </Stack>
                        <Button size="small" variant="outlined" sx={{ mt: 1 }}
                          onClick={(e) => { e.preventDefault();
                            setCompareSlugs((prev) =>
                              prev.includes(p.slug) ? prev.filter((x) => x !== p.slug) : [...prev, p.slug].slice(-3));
                          }}>
                          {compareSlugs.includes(p.slug) ? "Remove" : "Compare"}
                        </Button>
                        <Button size="small" variant="text" sx={{ mt: 1, ml: 1 }}
                          onClick={(e) => { e.preventDefault(); setQuickProduct(p); }}>Quick View</Button>
                      </CardContent>
                    </Card>
                  </GlowCard>
                </Reveal>
              </Grid>
            ))}
          </Grid>

          <Pagination sx={{ mt: 3 }} page={meta.page} count={meta.pages || 1}
            onChange={(_, v) => setFilters((f) => ({ ...f, page: v }))} />
        </Box>
      </Box>
    <Button variant="contained" color="secondary" sx={{ position: "fixed", bottom: 24, right: 24, zIndex: 1200, boxShadow: 4, display: { xs: "none", md: "inline-flex" } }}
            disabled={compareSlugs.length < 2}
            onClick={() => setCompareOpen(true)}>
            Compare ({compareSlugs.length})
          </Button>
          <CompareDrawer open={compareOpen} onClose={() => setCompareOpen(false)} slugs={compareSlugs} />
          <QuickView open={Boolean(quickProduct)} onClose={() => setQuickProduct(null)} product={quickProduct} />
        </Container>
  );
};

export default Catalog;
