import { Link } from "react-router-dom";
import Button from "@mui/material/Button";

const AuthButtons = () => {
    return (
        <div style={{ display: "flex", gap: 8, marginTop: 12 }}>
            <Button variant="contained" component={Link} to="/login">Login</Button>
            <Button variant="outlined" component={Link} to="/register">Register</Button>
        </div>
    );
};

export default AuthButtons;
