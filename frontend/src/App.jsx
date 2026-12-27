import ErpModulePage from "./pages/ErpModulePage";
import RequireRole from "./components/RequireRole";
import ErpDashboard from "./pages/ErpDashboard";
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
import Billing from "./pages/Billing";
import DealerDashboard from "./pages/DealerDashboard";
import { ThemeContext } from "./context/ThemeContext";
import AIChatWidget from './components/ai/AIChatWidget';
import AdminAI from './pages/AdminAI';

const App = () => {
  const { isDarkMode } = useContext(ThemeContext);
  return (
    <div className={isDarkMode ? "dark-theme" : ""}>
      <Router>
        <NavBar />
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/catalog" element={<Catalog />} />
          <Route path="/product/:slug" element={<ProductDetail />} />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route path="/profile" element={<Profile />} />
          <Route path="/upload" element={<Upload />} />
          <Route path="/admin" element={<Admin />} />
          <Route path="/billing" element={<Billing />} />
          <Route path="/dealer" element={<DealerDashboard />} />
          <Route path="/dashboard/:type" element={<ErpDashboard />} />
          <Route path="/erp/inventory" element={<RequireRole roles={["ADMIN","SUPER_ADMIN","INVENTORY_MANAGER","WAREHOUSE_STAFF"]}><ErpModulePage module="inventory" /></RequireRole>} />
          <Route path="/erp/purchase" element={<RequireRole roles={["ADMIN","SUPER_ADMIN","PURCHASE_MANAGER"]}><ErpModulePage module="purchase" /></RequireRole>} />
          <Route path="/erp/finance" element={<RequireRole roles={["ADMIN","SUPER_ADMIN","FINANCE_MANAGER"]}><ErpModulePage module="finance" /></RequireRole>} />
          <Route path="/erp/hr" element={<RequireRole roles={["ADMIN","SUPER_ADMIN","HR_MANAGER"]}><ErpModulePage module="hr" /></RequireRole>} />
          <Route path="/erp/approvals" element={<RequireRole roles={["ADMIN","SUPER_ADMIN"]}><ErpModulePage module="approvals" /></RequireRole>} />
        <Route path="/admin/ai" element={<AdminAI />} />
        </Routes>
      </Router>
      <AIChatWidget />
</div>
  );
};

export default App;