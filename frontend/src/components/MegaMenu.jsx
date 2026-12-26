import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Box, Menu, Typography, Grid, Stack } from "@mui/material";
import { fetchCategories } from "../api/catalog";
import { tokens } from "../theme/tokens";

export const MegaMenu = ({ anchor, open, onClose }) => {
  const [cats, setCats] = useState([]);
  useEffect(() => { fetchCategories().then((r) => setCats(r.data)); }, []);

  return (
    <Menu anchorEl={anchor} open={open} onClose={onClose}
      PaperProps={{ sx: { width: 900, p: 3, borderRadius: tokens.radii.lg, boxShadow: tokens.shadows.cardHover } }}>
      <Grid container spacing={2}>
        {cats.map((c) => (
          <Grid item xs={12} sm={6} md={4} key={c.id}>
            <Typography variant="subtitle2" sx={{ color: tokens.colors.gold, mb: 1 }}>{c.name}</Typography>
            <Stack spacing={0.5}>
              {(c.children || []).map((ch) => (
                <Link key={ch.id} to={`/catalog?category=${ch.slug}`} onClick={onClose}
                  style={{ color: tokens.colors.text, textDecoration: "none", fontSize: 14 }}>
                  {ch.name}
                </Link>
              ))}
            </Stack>
          </Grid>
        ))}
      </Grid>
    </Menu>
  );
};
