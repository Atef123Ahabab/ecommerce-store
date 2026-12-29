import { useContext } from "react";
import { BrowserRouter as Router, Routes, Route } from "react-router-dom";
import NavBar from "./components/Navbar";
import Home from "./pages/Home";
import Catalog from "./pages/Catalog";
import ProductDetail from "./pages/ProductDetail";
import Login from "./pages/Login";
import Register from "./pages/Register";
import Profile from "./pages/Profile";
import Upload from "./pages/Upload";
import Admin from "./pages/Admin";
import ErpDashboard from "./pages/ErpDashboard";
import AdminAI from "./pages/AdminAI";
import Billing from "./pages/Billing";
import Wishlist from "./pages/Wishlist";
import DealerDashboard from "./pages/DealerDashboard";
import { ThemeContext } from "./context/ThemeContext";
import { PageTransition } from "./components/PageTransition";

const App = () => {
  const { isDarkMode } = useContext(ThemeContext);
  return (
    <div className={isDarkMode ? "dark-theme" : ""}>
      <Router>
        <NavBar />
        <PageTransition>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/catalog" element={<Catalog />} />
          <Route path="/product/:slug" element={<ProductDetail />} />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route path="/profile" element={<Profile />} />
          <Route path="/upload" element={<Upload />} />
          <Route path="/admin" element={<Admin />} />
          <Route path="/wishlist" element={<Wishlist />} />
          <Route path="/billing" element={<Billing />} />
          <Route path="/dealer" element={<DealerDashboard />} />
                <Route path="/erp" element={<ErpDashboard />} />
        <Route path="/admin-ai" element={<AdminAI />} />
      </Routes>
        </PageTransition>
      </Router>
    </div>
  );
};

export default App;
