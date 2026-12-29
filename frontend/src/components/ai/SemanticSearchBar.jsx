import React, { useState, useEffect } from "react";
import {
  TextField, List, ListItem, ListItemText,
  Paper, CircularProgress,
} from "@mui/material";
import { useNavigate } from "react-router-dom";
import ai from "../../api/ai";

export default function SemanticSearchBar() {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect
    if (!query.trim()) { setResults([]); return; }
    const t = setTimeout(async () => {
      setLoading(true);
      try {
        const res = await ai.search(query, 5);
        setResults(res.results || []);
      } catch {
        setResults([]);
      }
      setLoading(false);
    }, 300);
    return () => clearTimeout(t);
  }, [query]);

  return (
    <div style={{ position: "relative", width: "100%" }}>
      <TextField fullWidth size="small" placeholder="AI Semantic Search..."
                 value={query} onChange={e => setQuery(e.target.value)} />
      {loading && <CircularProgress size={20} style={{ position: "absolute", right: 10, top: 8 }} />}
      {results.length > 0 && (
        <Paper style={{ position: "absolute", zIndex: 1000, width: "100%", maxHeight: 300, overflowY: "auto" }}>
          <List>
            {results.map(r => (
              <ListItem button key={r.product_id}
                        onClick={() => { setResults([]); setQuery(""); navigate(`/product/${r.slug}`); }}>
                <ListItemText primary={r.name} secondary={`Score: ${r.score?.toFixed(2)}`} />
              </ListItem>
            ))}
          </List>
        </Paper>
      )}
    </div>
  );
}
