import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  Container, Paper, Typography, Stack, Box, Avatar, Divider,
  Button, CircularProgress, Alert,
} from "@mui/material";
import PersonIcon from "@mui/icons-material/Person";
import LogoutIcon from "@mui/icons-material/Logout";
import EditIcon from "@mui/icons-material/Edit";
import { fetchProfile } from "../actions/authActions";
import { logout as logoutApi } from "../actions/authActions";
import { tokens } from "../theme/tokens";

const Profile = () => {
  const navigate = useNavigate();
  const [profile, setProfile] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    fetchProfile()
      .then((r) => {
        if (r.success) setProfile(r.profile);
        else { setError(r.message || "Not logged in"); setTimeout(() => navigate("/login"), 1200); }
      })
      .catch(() => { setError("Failed to load profile"); setTimeout(() => navigate("/login"), 1200); })
      .finally(() => setLoading(false));
  }, [navigate]);

  const onLogout = async () => {
    try { await logoutApi(); } catch { /* ignore */ }
    navigate("/login");
  };

  if (loading) {
    return (
      <Container maxWidth="sm" sx={{ pt: { xs: 14, md: 16 }, pb: 8, textAlign: "center" }}>
        <CircularProgress />
      </Container>
    );
  }

  if (error) {
    return (
      <Container maxWidth="sm" sx={{ pt: { xs: 14, md: 16 }, pb: 8 }}>
        <Alert severity="error">{error}</Alert>
      </Container>
    );
  }

  return (
    <Container maxWidth="sm" sx={{ pt: { xs: 14, md: 16 }, pb: 8 }}>
      <Paper sx={{ p: { xs: 3, md: 5 }, borderRadius: tokens.radii.xl, boxShadow: tokens.shadows.card }}>
        <Stack alignItems="center" spacing={2}>
          <Avatar sx={{ width: 88, height: 88, background: tokens.colors.navy }}>
            <PersonIcon sx={{ fontSize: 48, color: "#fff" }} />
          </Avatar>
          <Typography variant="h4" fontWeight={800}>{profile?.username || "User"}</Typography>
        </Stack>
        <Divider sx={{ my: 3 }} />
        <Stack spacing={1.5}>
          <Box>
            <Typography variant="caption" color="text.secondary">Email</Typography>
            <Typography variant="body1">{profile?.email || "—"}</Typography>
          </Box>
          <Box>
            <Typography variant="caption" color="text.secondary">Role</Typography>
            <Typography variant="body1" fontWeight={600}>{profile?.role || "CUSTOMER"}</Typography>
          </Box>
        </Stack>
        <Divider sx={{ my: 3 }} />
        <Stack direction={{ xs: "column", sm: "row" }} spacing={1.5}>
          <Button variant="outlined" startIcon={<EditIcon />} fullWidth
            onClick={() => navigate("/edit-profile")} disabled>
            Edit profile (coming soon)
          </Button>
          <Button variant="contained" color="error" startIcon={<LogoutIcon />} fullWidth
            onClick={onLogout}>
            Log out
          </Button>
        </Stack>
      </Paper>
    </Container>
  );
};

export default Profile;
