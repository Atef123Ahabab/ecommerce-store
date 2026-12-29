import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import {
  Box, Container, Paper, Typography, TextField, Button, Stack,
  InputAdornment, Divider, Alert, CircularProgress,
} from "@mui/material";
import PersonIcon from "@mui/icons-material/Person";
import EmailIcon from "@mui/icons-material/Email";
import LockIcon from "@mui/icons-material/Lock";
import { registerApi } from "../api/auth";
import { tokens } from "../theme/tokens";

const Register = () => {
  const navigate = useNavigate();
  const [form, setForm] = useState({
    username: "", email: "", password: "", confirm: "",
  });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    if (form.password !== form.confirm) {
      setError("Passwords do not match");
      return;
    }
    setBusy(true);
    try {
      await registerApi(form.username, form.email, form.password);
      navigate("/login");
    } catch (err) {
      const data = err?.response?.data;
      setError(
        data?.username?.[0] || data?.password?.[0] || data?.detail ||
        data?.email?.[0] || "Registration failed"
      );
    } finally {
      setBusy(false);
    }
  };

  return (
    <Container maxWidth="sm" sx={{ pt: { xs: 14, md: 16 }, pb: 8 }}>
      <Paper sx={{ p: { xs: 3, md: 5 }, borderRadius: tokens.radii.xl, boxShadow: tokens.shadows.card }}>
        <Typography variant="h4" fontWeight={800} gutterBottom>Create your account</Typography>
        <Typography variant="body2" color="text.secondary" sx={{ mb: 3 }}>
          Join Luxmate to browse, save, and submit products
        </Typography>

        {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}

        <Box component="form" onSubmit={submit}>
          <Stack spacing={2.5}>
            <TextField
              label="Username" fullWidth required autoFocus
              value={form.username}
              onChange={(e) => setForm({ ...form, username: e.target.value })}
              InputProps={{ startAdornment: (
                <InputAdornment position="start"><PersonIcon fontSize="small" /></InputAdornment>
              ) }}
            />
            <TextField
              label="Email" type="email" fullWidth required
              value={form.email}
              onChange={(e) => setForm({ ...form, email: e.target.value })}
              InputProps={{ startAdornment: (
                <InputAdornment position="start"><EmailIcon fontSize="small" /></InputAdornment>
              ) }}
            />
            <TextField
              label="Password" type="password" fullWidth required
              value={form.password}
              onChange={(e) => setForm({ ...form, password: e.target.value })}
              InputProps={{ startAdornment: (
                <InputAdornment position="start"><LockIcon fontSize="small" /></InputAdornment>
              ) }}
            />
            <TextField
              label="Confirm Password" type="password" fullWidth required
              value={form.confirm}
              onChange={(e) => setForm({ ...form, confirm: e.target.value })}
              InputProps={{ startAdornment: (
                <InputAdornment position="start"><LockIcon fontSize="small" /></InputAdornment>
              ) }}
            />
            <Button type="submit" variant="contained" size="large" fullWidth
              disabled={busy}
              endIcon={busy ? <CircularProgress size={18} /> : null}>
              {busy ? "Creating account..." : "Create account"}
            </Button>
          </Stack>
        </Box>

        <Divider sx={{ my: 3 }}>OR</Divider>

        <Stack direction="row" spacing={1.5}>
          <Button component={Link} to="/login" variant="outlined" fullWidth>Sign in instead</Button>
        </Stack>

        <Typography variant="body2" sx={{ mt: 3, textAlign: "center" }}>
          Already have an account?{" "}
          <Link to="/login" style={{ color: tokens.colors.electric, fontWeight: 600 }}>
            Login here
          </Link>
        </Typography>
      </Paper>
    </Container>
  );
};

export default Register;
