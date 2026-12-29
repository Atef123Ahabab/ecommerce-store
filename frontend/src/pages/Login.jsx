import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import {
  Box, Container, Paper, Typography, TextField, Button, Stack,
  InputAdornment, Divider, Alert, CircularProgress,
} from "@mui/material";
import PersonIcon from "@mui/icons-material/Person";
import LockIcon from "@mui/icons-material/Lock";
import { loginApi } from "../api/auth";
import { useAuth } from "../context/AuthContext";
import { tokens } from "../theme/tokens";

const Login = () => {
  const navigate = useNavigate();
  const { setUser } = useAuth();
  const [form, setForm] = useState({ username: "", password: "" });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    setBusy(true);
    try {
      const data = await loginApi(form.username, form.password);
      setUser?.(data.user || { username: form.username, role: data.role });
      navigate("/");
    } catch (err) {
      setError(err?.response?.data?.error || "Invalid credentials");
    } finally {
      setBusy(false);
    }
  };

  return (
    <Container maxWidth="sm" sx={{ pt: { xs: 14, md: 16 }, pb: 8 }}>
      <Paper sx={{ p: { xs: 3, md: 5 }, borderRadius: tokens.radii.xl, boxShadow: tokens.shadows.card }}>
        <Typography variant="h4" fontWeight={800} gutterBottom>Welcome back</Typography>
        <Typography variant="body2" color="text.secondary" sx={{ mb: 3 }}>
          Sign in to your Luxmate account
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
              label="Password" type="password" fullWidth required
              value={form.password}
              onChange={(e) => setForm({ ...form, password: e.target.value })}
              InputProps={{ startAdornment: (
                <InputAdornment position="start"><LockIcon fontSize="small" /></InputAdornment>
              ) }}
            />
            <Button type="submit" variant="contained" size="large" fullWidth
              disabled={busy}
              endIcon={busy ? <CircularProgress size={18} /> : null}>
              {busy ? "Signing in..." : "Sign in"}
            </Button>
          </Stack>
        </Box>

        <Divider sx={{ my: 3 }}>OR</Divider>

        <Stack direction="row" spacing={1.5}>
          <Button component={Link} to="/register" variant="outlined" fullWidth>Create account</Button>
        </Stack>

        <Typography variant="body2" sx={{ mt: 3, textAlign: "center" }}>
          Already have an account?{" "}
          <Link to="/register" style={{ color: tokens.colors.electric, fontWeight: 600 }}>
            Register here
          </Link>
        </Typography>
      </Paper>
    </Container>
  );
};

export default Login;
