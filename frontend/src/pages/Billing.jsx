import { useState } from "react";
import { startCheckout } from "../actions/authActions";

const Billing = () => {
    const [msg, setMsg] = useState("");

    const checkout = async () => {
        const res = await startCheckout();
        if (res.success && res.url) {
            window.location.href = res.url;
        } else {
            setMsg(res.message);
        }
    };

    return (
        <div style={{ padding: 16 }}>
            <h2>Billing — Subscribe</h2>
            <p>Subscribe to the Basic plan using Stripe Checkout.</p>
            <button onClick={checkout}>Subscribe</button>
            {msg && <p style={{ color: "crimson" }}>{msg}</p>}
        </div>
    );
};

export default Billing;
