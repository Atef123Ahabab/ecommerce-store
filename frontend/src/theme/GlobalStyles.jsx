import { GlobalStyles as MuiGlobalStyles } from "@mui/material";
import { tokens } from "./tokens";

export const GlobalStyles = () => (
  <MuiGlobalStyles
    styles={{
      "html, body, #root": { height: "100%" },
      body: {
        margin: 0,
        backgroundColor: tokens.colors.bg,
        color: tokens.colors.text,
        fontFamily: tokens.fonts.body,
        WebkitFontSmoothing: "antialiased",
      },
      "*": { boxSizing: "border-box" },
      "::selection": {
        backgroundColor: tokens.colors.gold,
        color: tokens.colors.navy,
      },
      ".electrical-grid-bg": {
        backgroundImage:
          "radial-gradient(rgba(59,130,246,0.06) 1px, transparent 1px), radial-gradient(rgba(15,23,42,0.04) 1px, transparent 1px)",
        backgroundSize: "24px 24px, 24px 24px",
        backgroundPosition: "0 0, 12px 12px",
      },
      ".pcb-bg": {
        backgroundImage:
          "linear-gradient(rgba(59,130,246,0.04) 1px, transparent 1px), linear-gradient(90deg, rgba(59,130,246,0.04) 1px, transparent 1px)",
        backgroundSize: "40px 40px",
      },
      ".hide-scrollbar::-webkit-scrollbar": { display: "none" },
      ".hide-scrollbar": { scrollbarWidth: "none" },
    }}
  />
);
