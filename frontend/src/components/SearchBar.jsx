import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { Paper, InputBase, IconButton, Box, Typography, Stack, ClickAwayListener } from "@mui/material";
import SearchIcon from "@mui/icons-material/Search";
import ArrowForwardIcon from "@mui/icons-material/ArrowForward";
import { fetchProducts } from "../api/catalog";
import { tokens } from "../theme/tokens";

export const SearchBar = ({ dark = true }) => {
  const navigate = useNavigate();
  const [q, setQ] = useState("");
  const [open, setOpen] = useState(false);
  const [suggestions, setSuggestions] = useState([]);

  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect
    if (q.length < 2) { setSuggestions([]); return; }
    const id = setTimeout(() => {
      fetchProducts({ q, limit: 5 }).then((r) => setSuggestions(r.data.results || []));
    }, 250);
    return () => clearTimeout(id);
  }, [q]);

  const go = (slug) => {
    setOpen(false);
    if (slug) navigate(`/product/${slug}`);
    else navigate(`/catalog?q=${encodeURIComponent(q)}`);
  };

  return (
    <ClickAwayListener onClickAway={() => setOpen(false)}>
      <Box sx={{ position: "relative", width: { xs: "100%", md: 280 } }}>
        <Paper component="form"
          onSubmit={(e) => { e.preventDefault(); go(); }}
          sx={{
            display: "flex", alignItems: "center", px: 1.5, height: 38, borderRadius: 999,
            background: dark ? "rgba(255,255,255,0.08)" : "#F1F5F9",
            border: `1px solid ${dark ? tokens.colors.border : tokens.colors.borderLight}`,
          }}>
          <SearchIcon sx={{ color: dark ? "rgba(255,255,255,0.7)" : tokens.colors.muted, fontSize: 18, mr: 1 }} />
          <InputBase
            value={q}
            onChange={(e) => { setQ(e.target.value); setOpen(true); }}
            onFocus={() => setOpen(true)}
            placeholder="Search products…"
            sx={{ flex: 1, color: dark ? "#fff" : tokens.colors.text, fontSize: 14 }}
          />
          <IconButton size="small" type="submit" sx={{ color: dark ? "rgba(255,255,255,0.7)" : tokens.colors.muted }}>
            <ArrowForwardIcon fontSize="small" />
          </IconButton>
        </Paper>
        {open && suggestions.length > 0 && (
          <Paper sx={{ position: "absolute", top: 44, left: 0, right: 0, zIndex: 2000, p: 1 }}>
            {suggestions.map((s) => (
              <Stack key={s.id} direction="row" spacing={1} alignItems="center"
                onClick={() => go(s.slug)}
                sx={{ p: 1, borderRadius: 1, cursor: "pointer", "&:hover": { background: "#F1F5F9" } }}>
                <Box component="img" src={s.images?.[0]?.image || "/placeholder.png"} alt={s.name}
                  sx={{ width: 36, height: 36, objectFit: "contain", background: "#F8FAFC", borderRadius: 1 }} />
                <Box sx={{ flex: 1 }}>
                  <Typography variant="body2" fontWeight={600}>{s.name}</Typography>
                  <Typography variant="caption" color="text.secondary">{s.category?.name}</Typography>
                </Box>
                <ArrowForwardIcon fontSize="small" sx={{ color: tokens.colors.gold }} />
              </Stack>
            ))}
          </Paper>
        )}
      </Box>
    </ClickAwayListener>
  );
};
