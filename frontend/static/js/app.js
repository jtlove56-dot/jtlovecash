/**
 * Jt Love Cash — App logic
 */

/* ===== AUTH ===== */
function switchTab(tab) {
  document.querySelectorAll(".auth-tab").forEach((btn, i) => {
    btn.classList.toggle("active", (i === 0 && tab === "login") || (i === 1 && tab === "register"));
  });
  document.querySelectorAll(".auth-form").forEach(f => f.classList.remove("active"));
  document.getElementById(tab === "login" ? "loginForm" : "registerForm").classList.add("active");
}

async function handleLogin() {
  const username = document.getElementById("loginUsername")?.value?.trim();
  const password = document.getElementById("loginPassword")?.value;
  if (!username || !password) return showToast("Fill in all fields", "error");

  const res = await apiPost("/api/auth/login", { username, password });
  if (res && res.user) {
    saveUser(res.user);
    showToast(`Welcome back, ${res.user.full_name}!`, "success");
    setTimeout(() => { window.location.href = "/dashboard"; }, 800);
  }
}

async function handleRegister() {
  const full_name = document.getElementById("regFullName")?.value?.trim();
  const email     = document.getElementById("regEmail")?.value?.trim();
  const username  = document.getElementById("regUsername")?.value?.trim();
  const password  = document.getElementById("regPassword")?.value;

  if (!full_name || !email || !username || !password) return showToast("Fill in all fields", "error");
  if (password.length < 6) return showToast("Password must be at least 6 characters", "error");

  const res = await apiPost("/api/auth/register", { full_name, email, username, password });
  if (res && res.user_id) {
    showToast("Account created! Please sign in.", "success");
    setTimeout(() => switchTab("login"), 1000);
  }
}

async function logout() {
  await apiPost("/api/auth/logout", {});
  clearUser();
  window.location.href = "/";
}

/* ===== TRANSACTION ROW HELPER ===== */
function txnRow(t) {
  const user = getUser();
  const isDebit = t.direction === "debit";
  const isDeposit = t.type === "deposit";

  let icon, title, sub;
  if (isDeposit) {
    icon = "💰"; title = "Deposit"; sub = "Simulated deposit";
  } else if (isDebit) {
    icon = "📤"; title = `Sent to @${t.receiver}`; sub = t.note || "No note";
  } else {
    icon = "📥"; title = `Received from @${t.sender}`; sub = t.note || "No note";
  }

  const type = isDeposit ? "deposit" : (isDebit ? "debit" : "credit");
  const sign = isDebit ? "−" : "+";
  const date = t.date ? t.date.slice(0, 16).replace("T", " ") : "";

  return `
    <div class="txn-row">
      <div class="txn-icon ${type}">${icon}</div>
      <div class="txn-info">
        <div class="txn-title">${title}</div>
        <div class="txn-sub">${sub}</div>
        <div class="txn-ref">#${t.reference_id}</div>
      </div>
      <div>
        <div class="txn-amount ${type}">${sign}$${parseFloat(t.amount).toFixed(2)}</div>
        <div class="txn-date">${date}</div>
      </div>
    </div>`;
}

/* ===== TOAST ===== */
let toastTimer;
function showToast(msg, type = "info") {
  const el = document.getElementById("toast");
  if (!el) return;
  el.textContent = msg;
  el.className = `toast ${type}`;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.add("hidden"), 3500);
}

/* ===== ENTER KEY SUPPORT ===== */
document.addEventListener("keydown", (e) => {
  if (e.key === "Enter") {
    const path = window.location.pathname;
    if (path === "/") {
      const loginActive = document.getElementById("loginForm")?.classList.contains("active");
      if (loginActive) handleLogin();
      else handleRegister();
    }
  }
});
