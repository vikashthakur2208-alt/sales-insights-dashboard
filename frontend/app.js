const API = "http://127.0.0.1:8000/api";
const CURRENCY_API = "http://localhost:4000";

let accessToken = localStorage.getItem("accessToken");
let monthlyChart = null;
let regionChart = null;

const $ = (id) => document.getElementById(id);

// ---------- Auth ----------
$("loginForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  $("loginError").textContent = "";

  const res = await fetch(`${API}/token/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      username: $("username").value,
      password: $("password").value,
    }),
  });

  if (!res.ok) {
    $("loginError").textContent = "Login fail hua. Username/password check karo.";
    return;
  }

  const data = await res.json();
  accessToken = data.access;
  localStorage.setItem("accessToken", accessToken);
  showDashboard();
});

$("logoutBtn").addEventListener("click", () => {
  localStorage.removeItem("accessToken");
  accessToken = null;
  location.reload();
});

// ---------- Helper ----------
async function authFetch(url, options = {}) {
  const res = await fetch(url, {
    ...options,
    headers: { ...(options.headers || {}), Authorization: `Bearer ${accessToken}` },
  });
  if (res.status === 401) {
    localStorage.removeItem("accessToken");
    location.reload();
  }
  return res;
}

// ---------- Upload ----------
$("uploadBtn").addEventListener("click", async () => {
  const file = $("csvFile").files[0];
  if (!file) {
    $("uploadStatus").textContent = "Pehle CSV file select karo.";
    return;
  }

  const formData = new FormData();
  formData.append("file", file);

  $("uploadStatus").textContent = "Uploading...";
  const res = await authFetch(`${API}/upload/`, { method: "POST", body: formData });
  const data = await res.json();

  if (res.ok) {
    $("uploadStatus").className = "success";
    $("uploadStatus").textContent = data.message;
    loadDashboard();
  } else {
    $("uploadStatus").className = "error";
    $("uploadStatus").textContent = data.error;
  }
});

// ---------- Dashboard ----------
async function loadDashboard() {
  const [summaryRes, monthlyRes, regionRes, convRes] = await Promise.all([
    authFetch(`${API}/analysis/summary/`),
    authFetch(`${API}/analysis/monthly/`),
    authFetch(`${API}/analysis/regions/`),
    authFetch(`${API}/analysis/converted/?to=INR`),
  ]);

  const summary = await summaryRes.json();
  $("totalSales").textContent = `$${summary.total_sales}`;
  $("totalOrders").textContent = summary.total_orders;

  if (convRes.ok) {
    const conv = await convRes.json();
    $("totalInr").textContent = `₹${conv.converted}`;
  } else {
    $("totalInr").textContent = "Unavailable";
  }

  renderMonthly(await monthlyRes.json());
  renderRegion(await regionRes.json());
}

function renderMonthly(data) {
  if (monthlyChart) monthlyChart.destroy();
  monthlyChart = new Chart($("monthlyChart"), {
    type: "line",
    data: {
      labels: data.map((d) => d.month),
      datasets: [{
        label: "Sales",
        data: data.map((d) => d.total),
        borderColor: "#2563eb",
        tension: 0.3,
      }],
    },
  });
}

function renderRegion(data) {
  if (regionChart) regionChart.destroy();
  regionChart = new Chart($("regionChart"), {
    type: "bar",
    data: {
      labels: data.map((d) => d.region),
      datasets: [{
        label: "Sales",
        data: data.map((d) => d.total),
        backgroundColor: "#60a5fa",
      }],
    },
  });
}

function showDashboard() {
  $("loginSection").classList.add("hidden");
  $("dashboardSection").classList.remove("hidden");
  $("logoutBtn").classList.remove("hidden");
  loadDashboard();
}

// Page load par agar token hai to dashboard dikhao
if (accessToken) showDashboard();
