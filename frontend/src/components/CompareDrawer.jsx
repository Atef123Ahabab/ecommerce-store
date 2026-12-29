import { useEffect, useState } from "react";
import { Drawer, Box, Typography, IconButton, Stack, Table, TableBody, TableRow, TableCell } from "@mui/material";
import CloseIcon from "@mui/icons-material/Close";
import { fetchProduct } from "../api/catalog";

export const CompareDrawer = ({ open, onClose, slugs }) => {
  const [items, setItems] = useState([]);
  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect
    if (!slugs?.length) { setItems([]); return; }
    Promise.all(slugs.map((s) => fetchProduct(s).then((r) => r.data))).then(setItems);
  }, [slugs]);

  const rows = [
    ["Name", (p) => p.name],
    ["SKU", (p) => p.sku],
    ["Brand", (p) => p.brand?.name || "—"],
    ["Warranty", (p) => p.warranty || "—"],
    ["Price", (p) => p.variants?.[0] ? `৳ ${p.variants[0].effective_price}` : "—"],
  ];

  return (
    <Drawer anchor="right" open={open} onClose={onClose}
      PaperProps={{ sx: { width: { xs: "100%", md: 720 }, p: 3 } }}>
      <Stack direction="row" justifyContent="space-between" alignItems="center" sx={{ mb: 2 }}>
        <Typography variant="h6">Compare Products</Typography>
        <IconButton onClick={onClose}><CloseIcon /></IconButton>
      </Stack>
      {items.length === 0 ? (
        <Typography color="text.secondary">Select products to compare.</Typography>
      ) : (
        <Box sx={{ overflowX: "auto" }}>
          <Table>
            <TableBody>
              {rows.map(([label, fn]) => (
                <TableRow key={label}>
                  <TableCell sx={{ fontWeight: 600, width: 140, background: "#F8FAFC" }}>{label}</TableCell>
                  {items.map((p) => (
                    <TableCell key={p.id}>{fn(p)}</TableCell>
                  ))}
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </Box>
      )}
    </Drawer>
  );
};
