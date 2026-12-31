import { useRef, useState } from "react";
import { isAdmin } from "../api/auth";

const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000/api";
const BACKEND_ORIGIN = API.replace(/\/api$/, "");


const ALLOWED_TYPES = ["image/png", "image/jpeg", "image/jpg"];
const ALLOWED_EXT = /\.(png|jpe?g)$/i;

function isAllowedImage(file) {
  if (!file) return false;
  const typeOk = ALLOWED_TYPES.includes(file.type);
  const extOk = ALLOWED_EXT.test(file.name || "");
  return typeOk || extOk;
}

function absolutize(url) {
  if (!url) return "";
  if (url.startsWith("http")) return url;
  return BACKEND_ORIGIN + url;
}

export default function AdminImageDropzone({ p, setP }) {
  const [busy, setBusy] = useState(false);
  const [dragOver, setDragOver] = useState(false);
  const [err, setErr] = useState("");
  const inputRef = useRef(null);

  if (!isAdmin()) return null;
  if (!p) return null;

  const images = p.images || [];
  const hasImage = images.length > 0;

  const upload = async (file) => {
    if (!file) return;
    if (!isAllowedImage(file)) {
      setErr("Only PNG and JPG images are allowed.");
      return;
    }
    setErr("");
    setBusy(true);
    try {
      const fd = new FormData();
      fd.append("image", file);
      const token =
        localStorage.getItem("access") ||
        localStorage.getItem("token") ||
        localStorage.getItem("drjToken");
      const res = await fetch(`${API}/products/${p.id}/upload-image/`, {
        method: "POST",
        headers: { Authorization: `Bearer ${token}` },
        body: fd,
      });
      if (!res.ok) {
        const txt = await res.text();
        throw new Error(`Upload failed (${res.status}): ${txt.slice(0, 200)}`);
      }
      const data = await res.json();
      const newImg = {
        id: data.id ?? `temp-${Date.now()}`,
        image: absolutize(data.url),
      };
      setP((prev) => ({
        ...prev,
        images: [newImg, ...(prev.images || [])],
      }));
    } catch (e) {
      setErr(e.message || "Upload failed");
    } finally {
      setBusy(false);
    }
  };

  const onDrop = (e) => {
    e.preventDefault();
    setDragOver(false);
    const file = e.dataTransfer?.files?.[0];
    upload(file);
  };

  const onPick = (e) => {
    const file = e.target.files?.[0];
    upload(file);
    e.target.value = "";
  };

  const removeImage = async (img, idx) => {
    setErr("");
    setP((prev) => ({
      ...prev,
      images: (prev.images || []).filter((_, i) => i !== idx),
    }));
    try {
      const token =
        localStorage.getItem("access") ||
        localStorage.getItem("token") ||
        localStorage.getItem("drjToken");
      if (img.id && typeof img.id === "number") {
        await fetch(`${API}/products/${p.id}/images/${img.id}/`, {
          method: "DELETE",
          headers: { Authorization: `Bearer ${token}` },
        });
      }
    } catch {
      // ignore — local state already removed
    }
  };

  return (
    <div style={{ marginBottom: 16 }}>
      {err && (
        <div style={{ color: "#b91c1c", fontSize: 12, marginBottom: 6 }}>{err}</div>
      )}

      {!hasImage && (
        <div
          onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
          onDragLeave={() => setDragOver(false)}
          onDrop={onDrop}
          onClick={() => inputRef.current?.click()}
          style={{
            border: `2px dashed ${dragOver ? "#F5A623" : "#cbd5e1"}`,
            borderRadius: 12,
            padding: "36px 16px",
            textAlign: "center",
            cursor: busy ? "wait" : "pointer",
            background: dragOver ? "#FFF7E6" : "#F8FAFC",
            color: "#475569",
            fontSize: 14,
            transition: "all .15s ease",
          }}
        >
          {busy ? "Uploading…" : "Drag & drop an image here, or click to select"}
          <div style={{ fontSize: 12, color: "#94a3b8", marginTop: 6 }}>
            JPG / PNG / WEBP — admin only
          </div>
          <input
            ref={inputRef} type="file" accept="image/png,image/jpeg,.png,.jpg,.jpeg"
            style={{ display: "none" }} onChange={onPick}
          />
        </div>
      )}

      {hasImage && (
        <div>
          <div style={{ display: "flex", flexWrap: "wrap", gap: 10 }}>
            {images.map((img, idx) => (
              <div
                key={img.id ?? idx}
                style={{
                  position: "relative",
                  width: 140, height: 140,
                  borderRadius: 10, overflow: "hidden",
                  border: "1px solid #e2e8f0", background: "#fff",
                }}
              >
                <img
                  src={absolutize(img.image)}
                  alt={img.alt_text || p.name}
                  style={{ width: "100%", height: "100%", objectFit: "contain" }}
                />
                <button
                  type="button"
                  onClick={() => removeImage(img, idx)}
                  title="Remove image"
                  style={{
                    position: "absolute", top: 4, right: 4,
                    width: 24, height: 24, borderRadius: "50%",
                    border: "none", background: "rgba(0,0,0,0.65)",
                    color: "#fff", cursor: "pointer",
                    fontSize: 14, lineHeight: "24px",
                  }}
                >×</button>
              </div>
            ))}
          </div>

          {/* Allow adding more images while images exist */}
          <div style={{ marginTop: 10 }}>
            <label style={{
              display: "inline-block", padding: "6px 14px",
              background: "#F5A623", borderRadius: 6, cursor: "pointer",
              fontSize: 13, fontWeight: 600, color: "#1a1a1a",
            }}>
              {busy ? "Uploading…" : "Add another image"}
              <input type="file" accept="image/png,image/jpeg,.png,.jpg,.jpeg" style={{ display: "none" }} onChange={onPick} />
            </label>
          </div>
        </div>
      )}
    </div>
  );
}
