import { Container, Grid, Typography, Box, Card, CardContent, Stack, Button } from "@mui/material";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from "recharts";
import { Link } from "react-router-dom";
import { tokens } from "../theme/tokens";
import { getRole } from "../api/auth";

const DEMO = [
  { name: "Jan", orders: 12 }, { name: "Feb", orders: 18 }, { name: "Mar", orders: 25 },
  { name: "Apr", orders: 22 }, { name: "May", orders: 30 }, { name: "Jun", orders: 28 },
];

const Stat = ({ title, value, sub }) => (
  <Card sx={{ borderRadius: tokens.radii.lg }}>
    <CardContent>
      <Typography variant="caption" color="text.secondary">{title}</Typography>
      <Typography variant="h5" fontWeight={800}>{value}</Typography>
      <Typography variant="caption" color="text.secondary">{sub}</Typography>
    </CardContent>
  </Card>
);

const DealerDashboard = () => {
  const role = getRole();
  if (!["ADMIN", "DEALER", "DISTRIBUTOR", "SALES_REP"].includes(role)) {
    return (
      <Container sx={{ pt: { xs: 13, md: 15 }, textAlign: "center" }}>
        <Typography variant="h5">Dealer access only</Typography>
        <Button component={Link} to="/register" sx={{ mt: 2 }} variant="contained" color="secondary">
          Apply to become a dealer
        </Button>
      </Container>
    );
  }
  return (
    <Container maxWidth="xl" sx={{ pt: { xs: 13, md: 15 }, pb: 6 }}>
      <Typography variant="h4" gutterBottom>Dealer Dashboard</Typography>
      <Grid container spacing={2}>
        <Grid item xs={12} sm={6} md={3}><Stat title="Orders" value="42" sub="this month" /></Grid>
        <Grid item xs={12} sm={6} md={3}><Stat title="Invoices" value="18" sub="unpaid: 3" /></Grid>
        <Grid item xs={12} sm={6} md={3}><Stat title="Pending Quotes" value="5" sub="awaiting reply" /></Grid>
        <Grid item xs={12} sm={6} md={3}><Stat title="Available Credit" value="৳ 250,000" sub="limit ৳ 500,000" /></Grid>
      </Grid>

      <Box sx={{ mt: 4, p: 2, background: "#fff", borderRadius: tokens.radii.lg, boxShadow: tokens.shadows.card }}>
        <Typography variant="h6" gutterBottom>Monthly Purchases</Typography>
        <ResponsiveContainer width="100%" height={280}>
          <BarChart data={DEMO}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="name" />
            <YAxis />
            <Tooltip />
            <Bar dataKey="orders" fill={tokens.colors.gold} radius={[6, 6, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </Box>
    </Container>
  );
};

export default DealerDashboard;
