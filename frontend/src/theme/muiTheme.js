import { createTheme } from "@mui/material/styles";
import { tokens } from "./tokens";

export const muiTheme = createTheme({
  palette: {
    mode: "light",
    primary: { main: tokens.colors.navy, contrastText: "#fff" },
    secondary: { main: tokens.colors.gold, contrastText: tokens.colors.navy },
    info: { main: tokens.colors.electric },
    background: { default: tokens.colors.bg, paper: "#ffffff" },
    text: { primary: tokens.colors.text, secondary: tokens.colors.muted },
  },
  typography: {
    fontFamily: tokens.fonts.body,
    h1: { fontFamily: tokens.fonts.heading, fontWeight: 800, letterSpacing: "-0.02em" },
    h2: { fontFamily: tokens.fonts.heading, fontWeight: 800, letterSpacing: "-0.02em" },
    h3: { fontFamily: tokens.fonts.heading, fontWeight: 700 },
    h4: { fontFamily: tokens.fonts.heading, fontWeight: 700 },
    h5: { fontFamily: tokens.fonts.heading, fontWeight: 700 },
    h6: { fontFamily: tokens.fonts.heading, fontWeight: 700 },
    button: { textTransform: "none", fontWeight: 600, letterSpacing: "0.4px" },
  },
  shape: { borderRadius: tokens.radii.md },
  components: {
    MuiButton: {
      styleOverrides: {
        root: {
          borderRadius: tokens.radii.md,
          paddingInline: 18,
          paddingBlock: 10,
          transition: "all .2s cubic-bezier(.2,.8,.2,1)",
        },
        containedSecondary: {
          boxShadow: "none",
          "&:hover": {
            backgroundColor: tokens.colors.navy,
            color: "#fff",
            boxShadow: tokens.shadows.gold,
          },
        },
        outlinedSecondary: {
          borderColor: tokens.colors.gold,
          color: tokens.colors.gold,
          "&:hover": {
            backgroundColor: "rgba(244,180,0,0.08)",
            borderColor: tokens.colors.gold,
          },
        },
      },
    },
    MuiCard: {
      styleOverrides: {
        root: {
          borderRadius: tokens.radii.lg,
          boxShadow: tokens.shadows.card,
          transition: "transform .25s, box-shadow .25s",
        },
      },
    },
    MuiAppBar: {
      styleOverrides: {
        root: { backgroundColor: tokens.colors.navy, boxShadow: "none" },
      },
    },
  },
});
