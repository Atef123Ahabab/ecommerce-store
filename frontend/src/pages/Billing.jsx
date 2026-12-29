import { useState } from "react";
import { Container, Paper, Typography, Button, Alert, Stack, CircularProgress } from "@mui/material";
import { startCheckout } from "../actions/authActions";
import { tokens } from "../theme/tokens";

const Billing = () => {
  const [msg, setMsg] = useState("");
  const [busy, setBusy] = useState(false);

  const checkout = async () => {
    setMsg(""); setBusy(true);
    try {
      const res = await startCheckout();
      if (res.success && res.url) {
        window.location.href = res.url;
      } else {
        setMsg(res.message || "Checkout failed");
      }
    } catch (e) {
      setMsg(e?.message || "Checkout failed");
    } finally {
      setBusy(false);
    }
  };

  return (
    <Container maxWidth="sm" sx={{ pt: { xs: 14, md: 16 }, pb: 8 }}>
      <Paper sx={{ p: { xs: 3, md: 5 }, borderRadius: tokens.radii.xl, boxShadow: tokens.shadows.card }}>
        <Typography variant="h4" fontWeight={800} gutterBottom>Billing</Typography>
        <Typography variant="body2" color="text.secondary" sx={{ mb: 3 }}>
          Subscribe to the Basic plan using Stripe Checkout.
        </Typography>
        {msg && <Alert severity="error" sx={{ mb: 2 }}>{msg}</Alert>}
        <Stack spacing={2}>
          <Button variant="contained" size="large" onClick={checkout} disabled={busy}
            endIcon={busy ? <CircularProgress size={18} /> : null}>
            {busy ? "Redirecting..." : "Subscribe to Basic"}
          </Button>
        </Stack>
      </Paper>
    </Container>
  );
};

export default Billing;
