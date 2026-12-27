export const ERP_ROLES = {
  SUPER_ADMIN: { label: "Company Owner", dashboard: "/dashboard/executive", modules: ["executive", "users", "products", "inventory", "dealer", "sales", "purchase", "finance", "hr", "reports", "security"] },
  ADMIN: { label: "ERP Administrator", dashboard: "/dashboard/executive", modules: ["executive", "users", "products", "inventory", "dealer", "sales", "purchase", "finance", "reports"] },
  SALES_MANAGER: { label: "Sales Manager", dashboard: "/dashboard/sales", modules: ["sales", "dealer", "reports"] },
  INVENTORY_MANAGER: { label: "Inventory Manager", dashboard: "/dashboard/inventory", modules: ["inventory", "purchase"] },
  DEALER_MANAGER: { label: "Dealer Manager", dashboard: "/dashboard/dealer", modules: ["dealer", "sales"] },
  DISTRIBUTION_MANAGER: { label: "Distribution Manager", dashboard: "/dashboard/dealer", modules: ["dealer", "inventory"] },
  FINANCE_MANAGER: { label: "Finance Manager", dashboard: "/dashboard/finance", modules: ["finance", "reports"] },
  PURCHASE_MANAGER: { label: "Purchase Manager", dashboard: "/dashboard/inventory", modules: ["purchase", "inventory"] },
  HR_MANAGER: { label: "HR Manager", dashboard: "/dashboard/hr", modules: ["hr"] },
  SUPPORT_MANAGER: { label: "Support Manager", dashboard: "/dashboard/support", modules: ["support"] },
  WAREHOUSE_STAFF: { label: "Warehouse Staff", dashboard: "/dashboard/inventory", modules: ["inventory"] },
  DEALER: { label: "Dealer", dashboard: "/dealer", modules: ["dealer", "sales"] },
  DISTRIBUTOR: { label: "Distributor", dashboard: "/dealer", modules: ["dealer", "inventory"] },
  SALES_REP: { label: "Sales Rep", dashboard: "/dealer", modules: ["sales"] },
  SELLER: { label: "Seller", dashboard: "/upload", modules: ["products"] },
  CUSTOMER: { label: "Customer", dashboard: "/profile", modules: ["store"] },
};

export const getDashboardForRole = (role) => ERP_ROLES[role]?.dashboard || "/profile";
export const getModulesForRole = (role) => ERP_ROLES[role]?.modules || ["store"];
