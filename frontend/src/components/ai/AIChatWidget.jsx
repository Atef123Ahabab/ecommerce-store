import React, { useState } from "react";
import {
  Fab, Dialog, DialogTitle, DialogContent, DialogActions,
  TextField, Button, Box, Typography,
} from "@mui/material";
import ChatIcon from "@mui/icons-material/Chat";
import { useSnackbar } from "notistack";
import ReactMarkdown from "react-markdown";
import ai from "../../api/ai";

export default function AIChatWidget() {
  const [open, setOpen] = useState(false);
  const [input, setInput] = useState("");
  const [messages, setMessages] = useState([]);
  const { enqueueSnackbar } = useSnackbar();

  const handleSend = async () => {
    if (!input.trim()) return;
    const userMsg = input;
    setInput("");
    setMessages(prev => [...prev, { role: "user", content: userMsg }]);
    try {
      const res = await ai.chat(userMsg, "luxmate-web");
      setMessages(prev => [...prev, { role: "assistant", content: res.answer || "No response" }]);
    } catch {
      enqueueSnackbar("AI Chat failed", { variant: "error" });
    }
  };

  return (
    <>
      <Fab sx={{ position: "fixed", bottom: 24, right: 24, bgcolor: "#F4B400", color: "#000" }}
           onClick={() => setOpen(true)}>
        <ChatIcon />
      </Fab>
      <Dialog open={open} onClose={() => setOpen(false)} maxWidth="sm" fullWidth>
        <DialogTitle>Luxmate AI Assistant</DialogTitle>
        <DialogContent dividers sx={{ minHeight: 300, maxHeight: 500, overflowY: "auto", bgcolor: "#0F172A", color: "#fff" }}>
          {messages.length === 0 && <Typography color="gray">Ask about electrical products...</Typography>}
          {messages.map((m, i) => (
            <Box key={i} sx={{ mb: 2, textAlign: m.role === "user" ? "right" : "left" }}>
              <Typography variant="caption" color="gray">{m.role}</Typography>
              <Box sx={{
                bgcolor: m.role === "user" ? "#3B82F6" : "#1E293B",
                p: 1, borderRadius: 1, display: "inline-block", textAlign: "left",
              }}>
                <ReactMarkdown>{m.content}</ReactMarkdown>
              </Box>
            </Box>
          ))}
        </DialogContent>
        <DialogActions>
          <TextField fullWidth size="small" placeholder="Type..."
                     value={input} onChange={e => setInput(e.target.value)}
                     onKeyDown={e => e.key === "Enter" && handleSend()} />
          <Button onClick={handleSend} variant="contained"
                  sx={{ bgcolor: "#F4B400", color: "#000" }}>Send</Button>
        </DialogActions>
      </Dialog>
    </>
  );
}
