import { Link } from "react-router-dom";
import { Box, Container, Grid, Typography, Stack, TextField, Button, Divider } from "@mui/material";
import { tokens } from "../theme/tokens";

export const Footer = () => (
  <Box component="footer" sx={{ background: tokens.colors.navy, color: "#fff", pt: 8, pb: 4 }}>
    <Container maxWidth="xl">
      <Grid container spacing={4}>
        <Grid item xs={12} md={4}>
          <Typography variant="h6" sx={{ fontFamily: tokens.fonts.heading, letterSpacing: "0.12em" }}>
            LUXMATE
          </Typography>
          <Typography variant="body2" sx={{ color: "rgba(255,255,255,0.7)", mt: 1.5, maxWidth: 320 }}>
            Premium electrical products — lighting, fans, switches, sockets, circuit protection, and accessories.
          </Typography>
        </Grid>
        <Grid item xs={6} md={2}>
          <Typography variant="subtitle2" sx={{ color: tokens.colors.gold, mb: 1.5 }}>Products</Typography>
          <Stack spacing={1}>
            <Link to="/catalog" style={{ color: "rgba(255,255,255,0.7)", textDecoration: "none" }}>Catalogue</Link>
            <Link to="/catalog?category=lighting" style={{ color: "rgba(255,255,255,0.7)", textDecoration: "none" }}>Lighting</Link>
            <Link to="/catalog?category=fans" style={{ color: "rgba(255,255,255,0.7)", textDecoration: "none" }}>Fans</Link>
            <Link to="/catalog?category=circuit-protection" style={{ color: "rgba(255,255,255,0.7)", textDecoration: "none" }}>Circuit Protection</Link>
          </Stack>
        </Grid>
        <Grid item xs={6} md={2}>
          <Typography variant="subtitle2" sx={{ color: tokens.colors.gold, mb: 1.5 }}>Company</Typography>
          <Stack spacing={1}>
            <Link to="/register" style={{ color: "rgba(255,255,255,0.7)", textDecoration: "none" }}>Dealer Registration</Link>
            <Link to="/profile" style={{ color: "rgba(255,255,255,0.7)", textDecoration: "none" }}>My Account</Link>
            <Link to="/billing" style={{ color: "rgba(255,255,255,0.7)", textDecoration: "none" }}>Billing</Link>
          </Stack>
        </Grid>
        <Grid item xs={12} md={4}>
          <Typography variant="subtitle2" sx={{ color: tokens.colors.gold, mb: 1.5 }}>Newsletter</Typography>
          <Stack direction="row" spacing={1}>
            <TextField size="small" placeholder="your@email.com"
              sx={{ flex: 1, input: { color: "#fff" },
                "& .MuiOutlinedInput-notchedOutline": { borderColor: tokens.colors.border } }} />
            <Button variant="contained" color="secondary">Subscribe</Button>
          </Stack>
        </Grid>
      </Grid>
      <Divider sx={{ my: 4, borderColor: tokens.colors.border }} />
      <Typography variant="caption" sx={{ color: "rgba(255,255,255,0.5)" }}>
        © {new Date().getFullYear()} Luxmate. All rights reserved.
      </Typography>
    </Container>
  </Box>
);
