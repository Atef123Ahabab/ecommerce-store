import { Dialog, DialogContent, DialogTitle, IconButton, Stack, Typography, Button, Chip, Box } from "@mui/material";
import CloseIcon from "@mui/icons-material/Close";
import { Link } from "react-router-dom";
import { tokens } from "../theme/tokens";
import { isDealerRole } from "../api/auth";

export const QuickView = ({ open, onClose, product }) => {
  if (!product) return null;
  const v = product.variants?.[0];
  return (
    <Dialog open={open} onClose={onClose} maxWidth="md" fullWidth>
      <DialogTitle>
        <Stack direction="row" justifyContent="space-between" alignItems="center">
          <Typography variant="h6" fontWeight={700}>{product.name}</Typography>
          <IconButton onClick={onClose}><CloseIcon /></IconButton>
        </Stack>
      </DialogTitle>
      <DialogContent dividers>
        <Stack direction={{ xs: "column", md: "row" }} spacing={3}>
          <Box component="img" src={product.images?.[0]?.image || "/placeholder.png"} alt={product.name}
            sx={{ width: { xs: "100%", md: 260 }, height: 220, objectFit: "contain", background: "#F8FAFC", borderRadius: tokens.radii.lg }} />
          <Box sx={{ flex: 1 }}>
            <Typography variant="caption" color="text.secondary">{product.sku}</Typography>
            <Typography variant="body2" sx={{ mt: 1 }}>{product.description || "—"}</Typography>
            {v && (
              <>
                <Typography variant="h5" sx={{ mt: 2 }}>৳{v.effective_price}</Typography>
                {isDealerRole() && v.dealer_price && <Chip label={`Dealer ৳${v.dealer_price}`} color="primary" size="small" sx={{ mt: 1 }} />}
              </>
            )}
            <Stack direction="row" spacing={1} sx={{ mt: 2 }}>
              <Button component={Link} to={`/product/${product.slug}`} variant="contained" color="secondary" onClick={onClose}>View full details</Button>
            </Stack>
          </Box>
        </Stack>
      </DialogContent>
    </Dialog>
  );
};
