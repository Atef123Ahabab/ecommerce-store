import { motion } from "framer-motion";
import { Box } from "@mui/material";
import { tokens } from "../../theme/tokens";

export const ElectricBackground = ({ children }) => (
  <Box sx={{ position: "relative", overflow: "hidden", background: tokens.colors.navy }}>
    {/* PCB grid */}
    <Box
      className="pcb-bg"
      sx={{
        position: "absolute",
        inset: 0,
        opacity: 0.5,
        backgroundSize: "48px 48px",
        maskImage: "radial-gradient(circle at 50% 40%, rgba(0,0,0,1), transparent 75%)",
      }}
    />
    {/* Floating particles */}
    {Array.from({ length: 18 }).map((_, i) => (
      <motion.div
        key={i}
        initial={{ opacity: 0 }}
        animate={{ opacity: [0, 0.6, 0] }}
        transition={{ duration: 3 + (i % 5), repeat: Infinity, delay: i * 0.2 }}
        style={{
          position: "absolute",
          top: `${(i * 37) % 100}%`,
          left: `${(i * 53) % 100}%`,
          width: 3,
          height: 3,
          borderRadius: "50%",
          background: i % 3 === 0 ? tokens.colors.gold : tokens.colors.electric,
          boxShadow: `0 0 12px ${i % 3 === 0 ? tokens.colors.gold : tokens.colors.electric}`,
        }}
      />
    ))}
    {/* Soft glow */}
    <Box
      sx={{
        position: "absolute",
        top: "10%",
        left: "50%",
        transform: "translateX(-50%)",
        width: 600,
        height: 600,
        background: "radial-gradient(circle, rgba(59,130,246,0.35), transparent 60%)",
        filter: "blur(40px)",
        pointerEvents: "none",
      }}
    />
    <Box sx={{ position: "relative", zIndex: 1 }}>{children}</Box>
  </Box>
);
