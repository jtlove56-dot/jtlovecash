/**
 * Jt Love Cash — API helper
 * Wraps fetch calls and handles session state (localStorage for prototype simplicity)
 */

async function apiPost(url, body) {
  try {
    const res = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      credentials: "include",
      body: JSON.stringify(body),
    });
    const data = await res.json();
    if (!res.ok) {
      showToast(data.error || "Request failed", "error");
      return null;
    }
    return data;
  } catch (e) {
    showToast("Network error — is the server running?", "error");
    return null;
  }
}

async function apiGet(url) {
  try {
    const res = await fetch(url, { credentials: "include" });
    const data = await res.json();
    if (!res.ok) {
      if (res.status !== 401) showToast(data.error || "Request failed", "error");
      return null;
    }
    return data;
  } catch (e) {
    showToast("Network error", "error");
    return null;
  }
}

/* ===== Session helpers ===== */
function saveUser(user) {
  localStorage.setItem("jtbank_user", JSON.stringify(user));
}

function getUser() {
  const raw = localStorage.getItem("jtbank_user");
  if (!raw) {
    if (!window.location.pathname.includes("index") && window.location.pathname !== "/") {
      window.location.href = "/";
    }
    return null;
  }
  return JSON.parse(raw);
}

function clearUser() {
  localStorage.removeItem("jtbank_user");
}
