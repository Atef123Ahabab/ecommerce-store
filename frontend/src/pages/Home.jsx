import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Box, Container, Grid, Typography, Button, Stack, Card, CardContent, CardMedia } from "@mui/material";
import LightbulbIcon from "@mui/icons-material/Lightbulb";
import AirIcon from "@mui/icons-material/Air";
import ToggleOnIcon from "@mui/icons-material/ToggleOn";
import ElectricalServicesIcon from "@mui/icons-material/ElectricalServices";
import PowerIcon from "@mui/icons-material/Power";
import ExtensionIcon from "@mui/icons-material/Extension";
import ArrowForwardIcon from "@mui/icons-material/ArrowForward";
import { fetchCategories, fetchProducts } from "../api/catalog";
import { ElectricBackground } from "../components/motion/ElectricBackground";
import { Reveal } from "../components/motion/Reveal";
import { GlowCard } from "../components/motion/GlowCard";
import { tokens } from "../theme/tokens";

const ICONS = {
  lighting: <LightbulbIcon />,
  fans: <AirIcon />,
  "electrical-switches": <ToggleOnIcon />,
  "sockets-plugs": <PowerIcon />,
  "power-products": <ExtensionIcon />,
  "circuit-protection": <ElectricalServicesIcon />,
  accessories: <ExtensionIcon />,
};

const Home = () => {
  const [categories, setCategories] = useState([]);
  const [featured, setFeatured] = useState([]);
  const [newArrivals, setNewArrivals] = useState([]);

  useEffect(() => {
    fetchCategories().then((r) => setCategories(r.data));
    fetchProducts({ featured: "true", limit: 8 }).then((r) => setFeatured(r.data.results || []));
    fetchProducts({ new: "true", limit: 8 }).then((r) => setNewArrivals(r.data.results || []));
  }, []);

  return (
    <Box>
      {/* HERO */}
      <ElectricBackground>
        <Container maxWidth="xl" sx={{ py: { xs: 12, md: 18 }, minHeight: "80vh", display: "flex", alignItems: "center" }}>
          <Grid container spacing={4} alignItems="center">
            <Grid item xs={12} md={7}>
              <Typography variant="overline" sx={{ color: tokens.colors.gold, letterSpacing: "0.24em" }}>
                PREMIUM ELECTRICAL ENGINEERING
              </Typography>
              <Typography variant="h2" sx={{ color: "#fff", mt: 2, lineHeight: 1.05 }}>
                Powering Every Home
                <Box component="span" sx={{ display: "block", color: tokens.colors.gold }}>
                  With Premium Electrical Solutions
                </Box>
              </Typography>
              <Typography variant="body1" sx={{ color: "rgba(255,255,255,0.75)", mt: 3, maxWidth: 560 }}>
                Lighting, fans, switches, sockets, circuit protection, and accessories — engineered for reliability.
              </Typography>
              <Stack direction="row" spacing={2} sx={{ mt: 4 }}>
                <Button component={Link} to="/catalog" variant="contained" color="secondary" size="large">
                  Explore Products
                </Button>
                <Button component={Link} to="/register" variant="outlined" sx={{ borderColor: "#fff", color: "#fff" }}>
                  Dealer Registration
                </Button>
              </Stack>
            </Grid>
            <Grid item xs={12} md={5}>
              <Box sx={{ position: "relative", height: 360 }}>
                <Box
                  sx={{
                    position: "absolute", inset: 0,
                    background: "radial-gradient(circle at 50% 50%, rgba(59,130,246,0.45), transparent 65%)",
                    filter: "blur(20px)",
                  }}
                />
                <Box
                  sx={{
                    position: "absolute", top: "50%", left: "50%",
                    width: 180, height: 180, borderRadius: "50%",
                    transform: "translate(-50%, -50%)",
                    background: "radial-gradient(circle, #FDE68A 0%, #F4B400 30%, transparent 70%)",
                    boxShadow: "0 0 120px rgba(244,180,0,0.55)",
                  }}
                />
              </Box>
            </Grid>
          </Grid>
        </Container>
      </ElectricBackground>

      {/* SHOP BY CATEGORY */}
      <Container maxWidth="xl" sx={{ py: 8 }}>
        <Typography variant="h4" gutterBottom>Shop by Category</Typography>
        <Grid container spacing={2}>
          {categories.map((c, idx) => (
            <Grid item xs={6} sm={4} md={3} lg={2} key={c.id}>
              <Reveal delay={idx * 0.04}>
                <GlowCard>
                  <Box
                    component={Link}
                    to={`/catalog?category=${c.slug}`}
                    sx={{ p: 2.5, textDecoration: "none", color: tokens.colors.text, display: "block" }}
                  >
                    <Box sx={{ color: tokens.colors.electric, mb: 1 }}>
                      {ICONS[c.slug] || <LightbulbIcon />}
                    </Box>
                    <Typography variant="subtitle1" fontWeight={700}>{c.name}</Typography>
                    <Typography variant="caption" color="text.secondary">
                      {c.children?.length || 0} subcategories
                    </Typography>
                    <Box sx={{ mt: 1, color: tokens.colors.gold, display: "flex", alignItems: "center", gap: 0.5 }}>
                      <Typography variant="caption" fontWeight={600}>Explore</Typography>
                      <ArrowForwardIcon sx={{ fontSize: 14 }} />
                    </Box>
                  </Box>
                </GlowCard>
              </Reveal>
            </Grid>
          ))}
        </Grid>
      </Container>

      {/* FEATURED */}
      <Container maxWidth="xl" sx={{ py: 8 }}>
        <Typography variant="h4" gutterBottom>Featured Products</Typography>
        <Grid container spacing={3}>
          {featured.map((p, idx) => (
            <Grid item xs={12} sm={6} md={4} lg={3} key={p.id}>
              <Reveal delay={idx * 0.03}>
                <GlowCard>
                  <Card component={Link} to={`/product/${p.slug}`} sx={{ textDecoration: "none", boxShadow: "none" }}>
                    <CardMedia
                      component="img"
                      height="180"
                      image={p.images?.[0]?.image || "/placeholder.png"}
                      alt={p.name}
                      sx={{ objectFit: "contain", p: 2, background: "#F8FAFC" }}
                    />
                    <CardContent>
                      <Typography variant="subtitle2" noWrap fontWeight={700}>{p.name}</Typography>
                      {p.variants?.[0] && (
                        <Typography variant="h6" sx={{ color: tokens.colors.navy, mt: 0.5 }}>
                          ৳{p.variants[0].effective_price}
                        </Typography>
                      )}
                    </CardContent>
                  </Card>
                </GlowCard>
              </Reveal>
            </Grid>
          ))}
        </Grid>
      </Container>

      {/* NEW ARRIVALS */}
      <Container maxWidth="xl" sx={{ py: 8 }}>
        <Typography variant="h4" gutterBottom>New Arrivals</Typography>
        <Grid container spacing={3}>
          {newArrivals.map((p, idx) => (
            <Grid item xs={12} sm={6} md={4} lg={3} key={p.id}>
              <Reveal delay={idx * 0.03}>
                <GlowCard>
                  <Card component={Link} to={`/product/${p.slug}`} sx={{ textDecoration: "none", boxShadow: "none" }}>
                    <CardMedia
                      component="img"
                      height="180"
                      image={p.images?.[0]?.image || "/placeholder.png"}
                      alt={p.name}
                      sx={{ objectFit: "contain", p: 2, background: "#F8FAFC" }}
                    />
                    <CardContent>
                      <Typography variant="subtitle2" noWrap fontWeight={700}>{p.name}</Typography>
                    </CardContent>
                  </Card>
                </GlowCard>
              </Reveal>
            </Grid>
          ))}
        </Grid>
      </Container>

      {/* WHY LUXMATE */}
      <Box sx={{ background: tokens.colors.navy, color: "#fff", py: 10 }}>
        <Container maxWidth="xl">
          <Typography variant="h4" gutterBottom>Why Luxmate</Typography>
          <Grid container spacing={3}>
            {[
              { t: "Engineered Reliability", d: "Every product tested to international standards." },
              { t: "Premium Materials", d: "Fire-retardant housing, copper internals, long-life LEDs." },
              { t: "Dealer Network", d: "Nationwide distributor and dealer support." },
              { t: "2-Year Warranty", d: "Backed by responsive after-sales service." },
            ].map((item, i) => (
              <Grid item xs={12} sm={6} md={3} key={i}>
                <Reveal delay={i * 0.05}>
                  <Box sx={{ p: 3, border: `1px solid ${tokens.colors.border}`, borderRadius: tokens.radii.lg }}>
                    <Typography variant="h6" sx={{ color: tokens.colors.gold }}>{item.t}</Typography>
                    <Typography variant="body2" sx={{ color: "rgba(255,255,255,0.7)", mt: 1 }}>{item.d}</Typography>
                  </Box>
                </Reveal>
              </Grid>
            ))}
          </Grid>
        </Container>
      </Box>

      {/* DEALER CTA */}
      <Container maxWidth="xl" sx={{ py: 10 }}>
        <Box
          sx={{
            p: { xs: 4, md: 6 },
            borderRadius: tokens.radii.xl,
            background: `linear-gradient(120deg, ${tokens.colors.navy}, ${tokens.colors.slate})`,
            color: "#fff",
            display: "flex",
            flexDirection: { xs: "column", md: "row" },
            justifyContent: "space-between",
            alignItems: { xs: "flex-start", md: "center" },
            gap: 3,
          }}
        >
          <Box>
            <Typography variant="h5">Are you a dealer or distributor?</Typography>
            <Typography variant="body1" sx={{ color: "rgba(255,255,255,0.75)", mt: 1 }}>
              Register to unlock dealer pricing, quotes, and bulk ordering.
            </Typography>
          </Box>
          <Button component={Link} to="/register" variant="contained" color="secondary" size="large">
            Dealer Registration
          </Button>
        </Box>
      </Container>
    </Box>
  );
};

export default Home;
