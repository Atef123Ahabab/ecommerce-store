import { motion } from "framer-motion";
import { Box } from "@mui/material";
import { tokens } from "../../theme/tokens";

export const GlowCard = ({ children, sx = {}, glow = "blue", hoverLift = true }) => {
  const glowColor = glow === "gold" ? tokens.colors.goldGlow : tokens.colors.glow;
  return (
    <Box
      component={motion.div}
      whileHover={hoverLift ? { y: -4 } : {}}
      transition={tokens.motion.fast}
      sx={{
        borderRadius: tokens.radii.lg,
        background: "#fff",
        boxShadow: tokens.shadows.card,
        transition: "box-shadow .25s, border-color .25s",
        position: "relative",
        "&:hover": {
          boxShadow: `0 12px 40px rgba(15,23,42,0.14), 0 0 0 1px ${tokens.colors.gold}`,
        },
        "&::after": {
          content: '""',
          position: "absolute",
          inset: 0,
          borderRadius: tokens.radii.lg,
          pointerEvents: "none",
          opacity: 0,
          transition: "opacity .25s",
          boxShadow: `0 0 0 1px ${tokens.colors.electric}, 0 0 32px ${glowColor}`,
        },
        "&:hover::after": { opacity: 1 },
        ...sx,
      }}
    >
      {children}
    </Box>
  );
};
