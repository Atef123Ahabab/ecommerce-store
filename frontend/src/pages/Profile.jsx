import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

const badges = [
  { icon: "💡", label: "বিদ্যুৎ সাশ্রয়ী", sub: "Energy Efficient" },
  { icon: "🛡️", label: "রেডিয়েশন মুক্ত", sub: "Radiation Free" },
  { icon: "🌿", label: "পরিবেশ বান্ধব", sub: "Eco Friendly" },
  { icon: "✨", label: "ফ্লিকার ফ্রি", sub: "Flicker Free" },
  { icon: "👁️", label: "চোখের জন্য নিরাপদ", sub: "Eye Safe Light" },
  { icon: "⚡", label: "সর্বোচ্চ ভোল্টেজ রেঞ্জ", sub: "High Voltage Range" },
];

const products = [
  "LED Lamps (3–22W)",
  "Lotus AC/DC LED",
  "T-Shape LED (20–50W)",
  "Linear LED Tube Light",
  "Night Lamp & GLS Bulb",
  "Piano Series Switches & Sockets",
  "Bed Switch & Fan Dimmer",
  "Power Cord & Extension Sockets",
];

const Profile = () => {
  const navigate = useNavigate();
  const { logout } = useAuth();
  const [user, setUser] = useState({
    username: localStorage.getItem("username") || "Guest",
    role: localStorage.getItem("role") || "CUSTOMER",
  });

  useEffect(() => {
    setUser({
      username: localStorage.getItem("username") || "Guest",
      role: localStorage.getItem("role") || "CUSTOMER",
    });
  }, []);

  const roleLabel =
    {
      ADMIN: "Administrator",
      DEALER: "Dealer",
      DISTRIBUTOR: "Distributor",
      SALES_REP: "Sales Representative",
      SELLER: "Seller",
      CUSTOMER: "Customer",
    }[user.role] || user.role;

  return (
    <div
      style={{
        minHeight: "85vh",
        background: "linear-gradient(180deg,#0b0f1a,#111827)",
        color: "#fff",
        padding: "48px 24px",
      }}
    >
      <div style={{ maxWidth: 1050, margin: "0 auto" }}>
        <div style={{ textAlign: "center", marginBottom: 36 }}>
          <h1 style={{ fontSize: 44, margin: 0, color: "#fbbf24", letterSpacing: 1 }}>
            Welcome to LUXMATE
          </h1>
          <p style={{ color: "#9ca3af", fontSize: 18, marginTop: 10 }}>
            লাক্সমেটি পণ্য সব দোকানের জন্য
          </p>
          <p style={{ color: "#d1d5db", marginTop: 6 }}>
            Lighting, fans, switches, sockets, circuit protection & accessories —
            engineered for reliability.
          </p>
        </div>

        <div
          style={{
            background: "#111827",
            border: "1px solid #1f2937",
            borderRadius: 18,
            padding: 28,
            marginBottom: 24,
          }}
        >
          <div style={{ display: "flex", alignItems: "center", gap: 20 }}>
            <div
              style={{
                width: 76,
                height: 76,
                borderRadius: "50%",
                background: "#2563eb",
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                fontSize: 34,
              }}
            >
              👤
            </div>
            <div>
              <h2 style={{ margin: 0 }}>{user.username}</h2>
              <p style={{ margin: "4px 0 0", color: "#fbbf24", fontWeight: 600 }}>
                {roleLabel}
              </p>
            </div>
          </div>

          <p style={{ color: "#d1d5db", lineHeight: 1.8, marginTop: 22 }}>
            <strong>Luxmate</strong> is marketed by{" "}
            <strong>TISHA Electro Products Ltd.</strong>, Dhaka, Bangladesh.
            We bring dependable, energy-efficient electrical products to homes,
            shops and dealers across the country. Every Luxmate product is
            backed by our in-house <strong>R &amp; D</strong> and{" "}
            <strong>BSTI</strong> quality certification — so you can be confident
            in safer power, better light and a better quality of living in every
            space you use.
          </p>

          <div
            style={{
              display: "flex",
              flexWrap: "wrap",
              gap: 12,
              marginTop: 20,
            }}
          >
            {badges.map((b) => (
              <span
                key={b.label}
                style={{
                  background: "#1f2937",
                  border: "1px solid #374151",
                  borderRadius: 999,
                  padding: "8px 16px",
                  fontSize: 14,
                }}
              >
                {b.icon} {b.label}{" "}
                <span style={{ color: "#9ca3af", fontSize: 12 }}>({b.sub})</span>
              </span>
            ))}
          </div>
        </div>

        <div
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(auto-fit,minmax(240px,1fr))",
            gap: 18,
          }}
        >
          <div
            style={{
              background: "#111827",
              border: "1px solid #1f2937",
              borderRadius: 18,
              padding: 22,
            }}
          >
            <h3 style={{ color: "#fbbf24", marginTop: 0 }}>
              Explore Our Catalogue
            </h3>
            <ul style={{ color: "#9ca3af", paddingLeft: 18, lineHeight: 1.8 }}>
              {products.slice(0, 5).map((p) => (
                <li key={p}>{p}</li>
              ))}
            </ul>
            <button
              onClick={() => navigate("/catalog")}
              style={{
                background: "#fbbf24",
                color: "#111827",
                border: 0,
                borderRadius: 8,
                padding: "10px 16px",
                fontWeight: 700,
                cursor: "pointer",
                marginTop: 8,
              }}
            >
              View Products
            </button>
          </div>

          <div
            style={{
              background: "#111827",
              border: "1px solid #1f2937",
              borderRadius: 18,
              padding: 22,
            }}
          >
            <h3 style={{ color: "#fbbf24", marginTop: 0 }}>
              Dealer &amp; Partner Tools
            </h3>
            <p style={{ color: "#9ca3af", lineHeight: 1.7 }}>
              Dealers, distributors and sales representatives get dedicated
              dashboards, pricing and partner features. Ask us about becoming a
              Luxmate dealer.
            </p>
            <button
              onClick={() => navigate("/dealer")}
              style={{
                background: "#2563eb",
                color: "#fff",
                border: 0,
                borderRadius: 8,
                padding: "10px 16px",
                fontWeight: 700,
                cursor: "pointer",
              }}
            >
              Go to Dealer Dashboard
            </button>
          </div>

          <div
            style={{
              background: "#111827",
              border: "1px solid #1f2937",
              borderRadius: 18,
              padding: 22,
            }}
          >
            <h3 style={{ color: "#fbbf24", marginTop: 0 }}>
              Need Help? We&apos;re Here.
            </h3>
            <p style={{ color: "#9ca3af", lineHeight: 1.7 }}>
              Hotline: <strong>01963 628 407</strong>,{" "}
              <strong>01963 628 409</strong>
              <br />
              Dhaka, Bangladesh
            </p>
            <button
              onClick={() => {
                logout();
                navigate("/login");
              }}
              style={{
                background: "#ef4444",
                color: "#fff",
                border: 0,
                borderRadius: 8,
                padding: "10px 16px",
                fontWeight: 700,
                cursor: "pointer",
              }}
            >
              Log Out
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Profile;
