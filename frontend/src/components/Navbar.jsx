import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import {
  AppBar, Toolbar, Typography, Button, Box, Container, IconButton,
  Stack, Drawer, List, ListItemButton, ListItemText, Divider, Chip,
} from "@mui/material";
import MenuIcon from "@mui/icons-material/Menu";
import CloseIcon from "@mui/icons-material/Close";
import { useAuth } from "../context/AuthContext";
import { logout as logoutUser } from "../actions/authActions";
import { getRole, isDealerRole } from "../api/auth";
import { SearchBar } from "./SearchBar";
import { MegaMenu } from "./MegaMenu";
import { tokens } from "../theme/tokens";
import SemanticSearchBar from "./ai/SemanticSearchBar";
import ErpSidebar from "./ErpSidebar";

const MAIN_NAV = [
  { label: "Home", to: "/" },
  { label: "Products", to: "/catalog" },
  { label: "Catalogue", to: "/catalog" },
  { label: "Contact", to: "/catalog" },
];

const NavBar = () => {
  const { logout, isLoggedIn } = useAuth();
  const navigate = useNavigate();
  const [scrolled, setScrolled] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [leftOpen, setLeftOpen] = useState(false);
  const [megaOpen, setMegaOpen] = useState(null);

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 24);
    window.addEventListener("scroll", onScroll);
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  const accountLinks = [
    { label: "Profile", to: "/profile" },
    ...(isDealerRole() ? [{ label: "Dealer Dashboard", to: "/dealer" }] : []),
    ...(isDealerRole() ? [{ label: "Upload Product", to: "/upload" }] : []),
    ...(getRole() === "ADMIN" ? [{ label: "Admin Panel", to: "/admin" }] : []),
    { label: "Catalog", to: "/catalog" },
  ];

  return (
    <>
      <AppBar
        position="fixed"
        sx={{
          background: scrolled ? tokens.colors.navy : "rgba(15,23,42,0.55)",
          backdropFilter: "blur(12px)",
          borderBottom: scrolled ? `1px solid ${tokens.colors.border}` : "1px solid transparent",
          transition: "background .3s, border-color .3s",
          zIndex: 1200,
        }}
      >
        <Container maxWidth="xl">
          <Toolbar disableGutters sx={{ height: 68 }}>
            <Typography
              component={Link}
              to="/"
              variant="h6"
              sx={{
                fontWeight: 800,
                letterSpacing: "0.12em",
                color: "#fff",
                textDecoration: "none",
                fontFamily: tokens.fonts.heading,
                mr: 4,
              }}
            >
              LUXMATE
            </Typography>

            <Box sx={{ display: { xs: "none", md: "flex" }, gap: 1, flex: 1 }}>
              {MAIN_NAV.map((item) =>
                item.label === "Products" ? (
                  <Button
                    key={item.label}
                    onMouseEnter={(e) => setMegaOpen(e.currentTarget)}
                    sx={{
                      color: "rgba(255,255,255,0.85)",
                      fontWeight: 500,
                      "&:hover": { color: tokens.colors.gold },
                    }}
                  >
                    {item.label}
                  </Button>
                ) : (
                  <Button
                    key={item.label}
                    component={Link}
                    to={item.to}
                    sx={{
                      color: "rgba(255,255,255,0.85)",
                      fontWeight: 500,
                      "&:hover": { color: tokens.colors.gold },
                    }}
                  >
                    {item.label}
                  </Button>
                )
              )}
            </Box>

            <SearchBar dark />

            {!isLoggedIn ? (
              <Stack direction="row" spacing={1} sx={{ ml: 2 }}>
                <Button component={Link} to="/login" sx={{ color: "#fff" }}>
                  Login
                </Button>
                <Button component={Link} to="/register" variant="contained" color="secondary">
                  Register
                </Button>
              </Stack>
            ) : (
              <Stack direction="row" spacing={1} alignItems="center" sx={{ ml: 2 }}>
                <Button
                  onClick={() => logoutUser(logout)}
                  sx={{ color: "#f87171", fontWeight: 700 }}
                >
                  Log Out
                </Button>
              </Stack>
            )}

            <IconButton
              sx={{ display: { md: "none" }, color: "#fff", ml: 1 }}
              onClick={() => setMobileOpen(true)}
            >
              <MenuIcon />
            </IconButton>
          </Toolbar>
        </Container>
        <SemanticSearchBar />
      </AppBar>
      {isLoggedIn && <ErpSidebar />}

      <MegaMenu
        anchor={megaOpen}
        open={Boolean(megaOpen)}
        onClose={() => setMegaOpen(null)}
      />

      {/* Left-edge invisible hover trigger */}
      {isLoggedIn && (
        <Box
          onMouseEnter={() => setLeftOpen(true)}
          sx={{
            position: "fixed",
            top: 0,
            left: 0,
            width: 18,
            height: "100vh",
            zIndex: 1250,
            cursor: "pointer",
          }}
        />
      )}

      {/* Left slide-out account drawer */}
      <Drawer
        anchor="left"
        open={leftOpen}
        onClose={() => setLeftOpen(false)}
        PaperProps={{
          onMouseLeave: () => setLeftOpen(false),
          sx: {
            bgcolor: "#111827",
            color: "#fff",
            width: 280,
            top: 132,
            height: "calc(100vh - 132px)",
            borderRight: "1px solid #1f2937",
          },
        }}
      >
        <Box sx={{ display: "flex", justifyContent: "space-between", alignItems: "center", p: 2 }}>
          <Typography variant="h6" sx={{ color: tokens.colors.gold, fontWeight: 700 }}>
            LUXMATE
          </Typography>
          <IconButton onClick={() => setLeftOpen(false)} sx={{ color: "#fff" }}>
            <CloseIcon />
          </IconButton>
        </Box>
        <Divider sx={{ bgcolor: "#1f2937" }} />

        <Box sx={{ px: 2, py: 1.5 }}>
          <Typography variant="caption" sx={{ color: "#9ca3af" }}>
            Account &amp; Tools
          </Typography>
        </Box>

        <List disablePadding>
          {accountLinks.map((item) => (
            <ListItemButton
              key={item.label}
              component={Link}
              to={item.to}
              onClick={() => setLeftOpen(false)}
              sx={{ "&:hover": { bgcolor: "#1f2937" } }}
            >
              <ListItemText
                primary={item.label}
                primaryTypographyProps={{ sx: { color: "#e5e7eb", fontWeight: 500 } }}
              />
            </ListItemButton>
          ))}
        </List>

        <Divider sx={{ bgcolor: "#1f2937", mt: 1 }} />
        <Box sx={{ p: 2 }}>
          <Button
            fullWidth
            onClick={() => {
              setLeftOpen(false);
              logoutUser(logout);
            }}
            sx={{ color: "#f87171", fontWeight: 700 }}
          >
            Log Out
          </Button>
        </Box>
      </Drawer>

      {/* Mobile drawer */}
      <Drawer
        anchor="right"
        open={mobileOpen}
        onClose={() => setMobileOpen(false)}
        PaperProps={{ sx: { bgcolor: "#111827", color: "#fff", width: 280 } }}
      >
        <Box sx={{ display: "flex", justifyContent: "space-between", alignItems: "center", p: 2 }}>
          <Typography variant="h6" sx={{ color: tokens.colors.gold, fontWeight: 700 }}>
            LUXMATE
          </Typography>
          <IconButton onClick={() => setMobileOpen(false)} sx={{ color: "#fff" }}>
            <CloseIcon />
          </IconButton>
        </Box>
        <Divider sx={{ bgcolor: "#1f2937" }} />
        <List disablePadding>
          {MAIN_NAV.map((item) => (
            <ListItemButton
              key={item.label}
              component={Link}
              to={item.to}
              onClick={() => setMobileOpen(false)}
              sx={{ "&:hover": { bgcolor: "#1f2937" } }}
            >
              <ListItemText primary={item.label} />
            </ListItemButton>
          ))}
          {isLoggedIn &&
            accountLinks.map((item) => (
              <ListItemButton
                key={item.label}
                component={Link}
                to={item.to}
                onClick={() => setMobileOpen(false)}
                sx={{ "&:hover": { bgcolor: "#1f2937" } }}
              >
                <ListItemText primary={item.label} />
              </ListItemButton>
            ))}
        </List>
        {!isLoggedIn && (
          <Box sx={{ p: 2, display: "flex", flexDirection: "column", gap: 1 }}>
            <Button component={Link} to="/login" onClick={() => setMobileOpen(false)} sx={{ color: "#fff" }}>
              Login
            </Button>
            <Button
              component={Link}
              to="/register"
              onClick={() => setMobileOpen(false)}
              variant="contained"
              color="secondary"
            >
              Register
            </Button>
          </Box>
        )}
      </Drawer>
    </>
  );
};

export default NavBar;
