import { useContext, useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import {
  AppBar, Toolbar, Typography, Button, Box, Container, IconButton,
  Menu, MenuItem, InputBase, Paper, Stack, Chip,
} from "@mui/material";
import SearchIcon from "@mui/icons-material/Search";
import MenuIcon from "@mui/icons-material/Menu";
import { ThemeContext } from "../context/ThemeContext";
import { useAuth } from "../context/AuthContext";
import { logout as logoutUser } from "../actions/authActions";
import { getRole, isDealerRole } from "../api/auth";
import { SearchBar } from "./SearchBar";
import { MegaMenu } from "./MegaMenu";
import { tokens } from "../theme/tokens";

const NAV_ITEMS = [
  { label: "Home", to: "/" },
  { label: "Products", to: "/catalog" },
  { label: "Solutions", to: "/catalog" },
  { label: "Dealer", to: "/register" },
  { label: "Catalogue", to: "/catalog" },
  { label: "Contact", to: "/catalog" },
];

const NavBar = () => {
  const { logout } = useAuth();
  const { isLoggedIn } = useAuth();
  const navigate = useNavigate();
  const [scrolled, setScrolled] = useState(false);
  const [search, setSearch] = useState("");
  const [mobileOpen, setMobileOpen] = useState(false);
  const [anchor, setAnchor] = useState(null);
  const [megaOpen, setMegaOpen] = useState(null);

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 24);
    window.addEventListener("scroll", onScroll);
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  const onSearch = (e) => {
    e.preventDefault();
    navigate(`/catalog?q=${encodeURIComponent(search)}`);
  };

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
            {NAV_ITEMS.map((item) => (
              item.label === "Products" ? (
                <Button key={item.label}
                  onMouseEnter={(e) => setMegaOpen(e.currentTarget)}
                  sx={{ color: "rgba(255,255,255,0.8)", fontWeight: 500, "&:hover": { color: tokens.colors.gold } }}>
                  {item.label}
                </Button>
              ) : (
                <Button key={item.label} component={Link} to={item.to}
                  sx={{ color: "rgba(255,255,255,0.8)", fontWeight: 500, "&:hover": { color: tokens.colors.gold } }}>
                  {item.label}
                </Button>
              )
            ))}
          </Box>

          <SearchBar dark />

          {!isLoggedIn && (
            <Stack direction="row" spacing={1}>
              <Button component={Link} to="/login" sx={{ color: "#fff" }}>Login</Button>
              <Button component={Link} to="/register" variant="contained" color="secondary">Register</Button>
            </Stack>
          )}
          {isLoggedIn && (
            <Stack direction="row" spacing={1} alignItems="center">
              <Button component={Link} to="/wishlist" color="inherit">Wishlist</Button>
          <Button component={Link} to="/catalog" sx={{ color: "#fff" }}>Catalog</Button>
              {isDealerRole() && <Button component={Link} to="/dealer" sx={{ color: "#fff" }}>Dealer</Button>}
              {isDealerRole() && <Button component={Link} to="/upload" sx={{ color: "#fff" }}>Upload</Button>}
              {getRole() === "ADMIN" && <Button component={Link} to="/admin" sx={{ color: "#fff" }}>Admin</Button>}
              <Button component={Link} to="/profile" sx={{ color: "#fff" }}>Profile</Button>
              <Button onClick={() => logoutUser(logout)} sx={{ color: tokens.colors.gold }}>Log Out</Button>
            </Stack>
          )}

          <IconButton
            sx={{ display: { md: "none" }, color: "#fff" }}
            onClick={() => setMobileOpen(true)}
          >
            <MenuIcon />
          </IconButton>
        </Toolbar>
      </Container>
    </AppBar>
    <MegaMenu anchor={megaOpen} open={Boolean(megaOpen)} onClose={() => setMegaOpen(null)} />
    </>
  );
};

export default NavBar;
