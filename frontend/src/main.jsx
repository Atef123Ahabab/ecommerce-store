import "./styles/main.css";

function showError(err) {
  const root = document.getElementById("root");
  if (root) {
    root.innerHTML =
      '<pre style="color:red;padding:20px;white-space:pre-wrap;font-size:12px;">' +
      "BOOT CRASH:\n" +
      (err && err.stack ? err.stack : String(err)) +
      "</pre>";
  }
}

window.addEventListener("error", (e) => showError(e.error || e.message));
window.addEventListener("unhandledrejection", (e) => showError(e.reason));

try {
  await import("./bootstrap.jsx");
} catch (err) {
  showError(err);
}
