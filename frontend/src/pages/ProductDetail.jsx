import { useEffect, useState } from "react";
import { useParams, Link } from "react-router-dom";
import {
  Box, Container, Grid, Typography, Chip, Button, Divider, Stack, Paper,
  Table, TableBody, TableRow, TableCell, ToggleButton, ToggleButtonGroup,
  Tabs, Tab, Rating, TextField, Card, CardMedia, CardContent, Breadcrumbs,
} from "@mui/material";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";
import ShoppingCartIcon from "@mui/icons-material/ShoppingCart";
import RequestQuoteIcon from "@mui/icons-material/RequestQuote";
import DownloadIcon from "@mui/icons-material/Download";
import { fetchProduct, fetchProducts } from "../api/catalog";
import { isDealerRole } from "../api/auth";
import AdminImageDropzone from "../components/AdminImageDropzone";
import { Reveal } from "../components/motion/Reveal";
import { GlowCard } from "../components/motion/GlowCard";
import { tokens } from "../theme/tokens";

const API_BASE = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000/api";
const BACKEND_ORIGIN = API_BASE.replace(/\/api$/, "");

function imgUrl(src) {
  if (!src) return "";
  if (src.startsWith("http")) return src;
  if (src.startsWith("/")) return BACKEND_ORIGIN + src;
  // relative without leading slash, e.g. "catalogue/catalogue_page_5.jpg" or "media/..."
  return `${BACKEND_ORIGIN}/media/${src}`;
}


const ProductDetail = () => {
  const { slug } = useParams();
  const [p, setP] = useState(null);
  const [variantIdx, setVariantIdx] = useState(0);
  const [tab, setTab] = useState(0);
  const [qty, setQty] = useState(1);
  const [related, setRelated] = useState([]);

  useEffect(() => {
    fetchProduct(slug).then((r) => {
      setP(r.data);
      if (r.data.category?.slug) {
        fetchProducts({ category: r.data.category.slug, limit: 4 })
          .then((rr) => setRelated((rr.data.results || []).filter((x) => x.slug !== slug)));
      }
    });
  }, [slug]);

  if (!p) return <Container sx={{ pt: { xs: 13, md: 15 } }}><Typography>Loading…</Typography></Container>;
  const variant = p.variants?.[variantIdx];

  return (
    <Container maxWidth="xl" sx={{ pt: 11, pb: 6 }}>
      <Breadcrumbs sx={{ mb: 2 }}>
        <Link to="/" style={{ color: tokens.colors.muted, textDecoration: "none" }}>Home</Link>
        <Link to="/catalog" style={{ color: tokens.colors.muted, textDecoration: "none" }}>Catalogue</Link>
        <Typography color="text.primary">{p.name}</Typography>
      </Breadcrumbs>

      <Grid container spacing={4}>
        {/* Gallery */}
        <Grid item xs={12} md={6}>
          {p.images?.length ? p.images.map((img, i) => (
            <Box key={i} sx={{ mb: 2, borderRadius: tokens.radii.lg, overflow: "hidden", background: "#F8FAFC" }}>
              <img src={imgUrl(img.image)} alt={img.alt_text || p.name}
                style={{ width: "100%", display: "block", objectFit: "contain", maxHeight: 420 }} />
            </Box>
          )) : (
            <Box sx={{ p: 6, textAlign: "center", background: "#F8FAFC", borderRadius: tokens.radii.lg }}>
              <Typography color="text.secondary">No image available</Typography>
            </Box>
          )}
          <AdminImageDropzone p={p} setP={setP} />
        </Grid>

        {/* Info */}
        <Grid item xs={12} md={6}>
          <Stack direction="row" spacing={1} sx={{ mb: 1 }}>
            {p.is_new_arrival && <Chip label="New" size="small" color="success" />}
            {p.is_featured && <Chip label="Featured" size="small" color="warning" />}
            {p.warranty && <Chip label={`Warranty ${p.warranty}`} size="small" />}
          </Stack>
          <Typography variant="h4" sx={{ fontFamily: tokens.fonts.heading }}>{p.name}</Typography>
          <Typography variant="body2" color="text.secondary" sx={{ mt: 0.5 }}>
            SKU: {p.sku} · Model: {p.model_number || "—"} · Brand: {p.brand?.name || "—"}
          </Typography>
          <Stack direction="row" spacing={1} alignItems="center" sx={{ mt: 1.5 }}>
            <Rating value={4.5} precision={0.5} size="small" readOnly />
            <Typography variant="caption" color="text.secondary">(reviews)</Typography>
          </Stack>

          {p.variants?.length > 1 && (
            <>
              <Typography variant="subtitle2" sx={{ mt: 2 }}>Variant</Typography>
              <ToggleButtonGroup exclusive value={variantIdx}
                onChange={(_, v) => v != null && setVariantIdx(v)} sx={{ flexWrap: "wrap", mt: 1 }}>
                {p.variants.map((v, i) => (
                  <ToggleButton key={v.id} value={i} size="small">
                    {[v.watt, v.color, v.pole, v.size, v.capacity].filter(Boolean).join(" / ") || v.sku}
                  </ToggleButton>
                ))}
              </ToggleButtonGroup>
            </>
          )}

          {variant && (
            <Box sx={{ mt: 3, p: 2, borderRadius: tokens.radii.lg, background: "#F8FAFC" }}>
              <Typography variant="h4" sx={{ color: tokens.colors.navy }}>
                ৳{variant.effective_price}
              </Typography>
              {isDealerRole() && variant.dealer_price && (
                <Chip label={`Dealer price: ৳${variant.dealer_price}`} color="primary" sx={{ mt: 1 }} />
              )}
              <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
                Availability: {variant.stock > 0 ? `${variant.stock} in stock` : "Out of stock"}
              </Typography>
              <Stack direction="row" spacing={2} alignItems="center" sx={{ mt: 2 }}>
                <TextField type="number" size="small" label="Qty" value={qty} sx={{ width: 90 }}
                  inputProps={{ min: 1, max: variant.stock }}
                  onChange={(e) => setQty(Math.max(1, parseInt(e.target.value || "1")))} />
                <Button variant="contained" color="secondary" startIcon={<ShoppingCartIcon />}
                  disabled={variant.stock === 0}>Add to Cart</Button>
                <Button variant="outlined" startIcon={<RequestQuoteIcon />}>Add to Quote</Button>
              </Stack>
            </Box>
          )}

          {p.datasheet_url && (
            <Button startIcon={<DownloadIcon />} sx={{ mt: 2 }} href={p.datasheet_url} target="_blank">
              Download Datasheet (PDF)
            </Button>
          )}
        </Grid>
      </Grid>

      {/* Tabs */}
      <Box sx={{ mt: 6 }}>
        <Tabs value={tab} onChange={(_, v) => setTab(v)} sx={{ borderBottom: 1, borderColor: "divider" }}>
          <Tab label="Description" />
          <Tab label="Specifications" />
          <Tab label="Downloads" />
          <Tab label="Reviews" />
        </Tabs>
        <Box sx={{ pt: 3 }}>
          {tab === 0 && (
            <>
              <Typography variant="body1">{p.description || "No description provided."}</Typography>
              {p.features?.length > 0 && (
                <Box component="ul" sx={{ mt: 2 }}>
                  {p.features.map((f, i) => <li key={i}><Typography variant="body2">{f}</Typography></li>)}
                </Box>
              )}
            </>
          )}
          {tab === 1 && (
            <Paper sx={{ borderRadius: tokens.radii.lg, overflow: "hidden" }}>
              <Table>
                <TableBody>
                  {(p.specifications || []).map((s, i) => (
                    <TableRow key={s.id} sx={{ background: i % 2 ? "#F8FAFC" : "#fff" }}>
                      <TableCell sx={{ fontWeight: 600, width: "40%" }}>{s.name}</TableCell>
                      <TableCell>{s.value}</TableCell>
                    </TableRow>
                  ))}
                  {(!p.specifications || p.specifications.length === 0) && (
                    <TableRow><TableCell>No specifications available.</TableCell></TableRow>
                  )}
                </TableBody>
              </Table>
            </Paper>
          )}
          {tab === 2 && (
            <Box>
              {p.datasheet_url && <Button startIcon={<DownloadIcon />} href={p.datasheet_url} target="_blank">Datasheet (PDF)</Button>}
              {p.catalogue_pdf && <Button startIcon={<DownloadIcon />} href={p.catalogue_pdf} target="_blank">Catalogue (PDF)</Button>}
              {!p.datasheet_url && !p.catalogue_pdf && <Typography color="text.secondary">No downloads available.</Typography>}
            </Box>
          )}
          {tab === 3 && (
            <Typography color="text.secondary">No reviews yet. Be the first to review this product.</Typography>
          )}
        </Box>
      </Box>

      {/* Related */}
      {related.length > 0 && (
        <Box sx={{ mt: 6 }}>
          <Typography variant="h5" gutterBottom>Related Products</Typography>
          <Grid container spacing={2}>
            {related.map((rp, idx) => (
              <Grid item xs={12} sm={6} md={3} key={rp.id}>
                <Reveal delay={idx * 0.03}>
                  <GlowCard>
                    <Card component={Link} to={`/product/${rp.slug}`} sx={{ textDecoration: "none", boxShadow: "none" }}>
                      <CardMedia component="img" height="160"
                        image={rp.images?.[0]?.image || "/placeholder.png"} alt={rp.name}
                        sx={{ objectFit: "contain", p: 2, background: "#F8FAFC" }} />
                      <CardContent>
                        <Typography variant="subtitle2" noWrap fontWeight={700}>{rp.name}</Typography>
                        {rp.variants?.[0] && <Typography variant="h6">৳{rp.variants[0].effective_price}</Typography>}
                      </CardContent>
                    </Card>
                  </GlowCard>
                </Reveal>
              </Grid>
            ))}
          </Grid>
        </Box>
      )}
    </Container>
  );
};

export default ProductDetail;
