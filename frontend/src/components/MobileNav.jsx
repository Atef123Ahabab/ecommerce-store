import { Link, useLocation } from "react-router-dom";
import { BottomNavigation, BottomNavigationAction, Paper } from "@mui/material";
import HomeIcon from "@mui/icons-material/Home";
import CategoryIcon from "@mui/icons-material/Category";
import SearchIcon from "@mui/icons-material/Search";
import FavoriteIcon from "@mui/icons-material/Favorite";
import PersonIcon from "@mui/icons-material/Person";

export const MobileNav = () => {
  const { pathname } = useLocation();
  const items = [
    { label: "Home", icon: <HomeIcon />, to: "/" },
    { label: "Categories", icon: <CategoryIcon />, to: "/catalog" },
    { label: "Search", icon: <SearchIcon />, to: "/catalog" },
    { label: "Wishlist", icon: <FavoriteIcon />, to: "/profile" },
    { label: "Profile", icon: <PersonIcon />, to: "/profile" },
  ];
  return (
    <Paper sx={{ position: "fixed", bottom: 0, left: 0, right: 0, display: { xs: "block", md: "none" }, zIndex: 1300 }}>
      <BottomNavigation showLabels value={items.findIndex((i) => i.to === pathname)}>
        {items.map((i) => (
          <BottomNavigationAction key={i.label} label={i.label} icon={i.icon} component={Link} to={i.to} />
        ))}
      </BottomNavigation>
    </Paper>
  );
};
