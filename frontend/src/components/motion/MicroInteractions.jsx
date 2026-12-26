import { motion } from "framer-motion";
import { Box } from "@mui/material";
import { tokens } from "../../theme/tokens";

export const HoverLift = ({ children, sx = {} }) => (
  <Box component={motion.div} whileHover={{ y: -4, scale: 1.01 }} transition={{ duration: 0.18 }} sx={{ ...sx }}>
    {children}
  </Box>
);

export const SpinFan = ({ children }) => (
  <Box component={motion.div} whileHover={{ rotate: 90 }} transition={{ duration: 0.6 }} sx={{ display: "inline-flex" }}>
    {children}
  </Box>
);

export const GlowDot = ({ color = tokens.colors.electric }) => (
  <Box component={motion.span} animate={{ opacity: [0.6, 1, 0.6] }} transition={{ duration: 1.6, repeat: Infinity }}
    sx={{ display: "inline-block", width: 8, height: 8, borderRadius: "50%", background: color, boxShadow: `0 0 12px ${color}` }} />
);
