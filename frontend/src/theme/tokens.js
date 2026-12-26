export const tokens = {
  colors: {
    navy: "#0F172A",
    slate: "#1E293B",
    gold: "#F4B400",
    electric: "#3B82F6",
    bg: "#F8FAFC",
    text: "#111827",
    muted: "#64748B",
    border: "rgba(255,255,255,0.08)",
    borderLight: "rgba(15,23,42,0.08)",
    glow: "rgba(59,130,246,0.35)",
    goldGlow: "rgba(244,180,0,0.35)",
  },
  fonts: {
    heading: '"Manrope", "Space Grotesk", system-ui, sans-serif',
    body: '"Inter", system-ui, sans-serif',
  },
  radii: { sm: 6, md: 10, lg: 14, xl: 20 },
  shadows: {
    card: "0 1px 2px rgba(15,23,42,0.06), 0 8px 24px rgba(15,23,42,0.06)",
    cardHover: "0 12px 40px rgba(15,23,42,0.14), 0 0 0 1px rgba(244,180,0,0.4)",
    gold: "0 0 0 1px rgba(244,180,0,0.55), 0 8px 24px rgba(244,180,0,0.18)",
    blueGlow: "0 0 32px rgba(59,130,246,0.35)",
  },
  motion: {
    fast: { duration: 0.18, ease: [0.2, 0.8, 0.2, 1] },
    base: { duration: 0.28, ease: [0.2, 0.8, 0.2, 1] },
    slow: { duration: 0.5, ease: [0.2, 0.8, 0.2, 1] },
  },
};
