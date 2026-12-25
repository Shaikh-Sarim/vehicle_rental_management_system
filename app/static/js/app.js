function escapeHtml(value) {
  return String(value ?? "").replace(/[&<>"']/g, (character) => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#39;",
  }[character]));
}

function addResponsiveTableLabels(table) {
  const labels = Array.from(table.querySelectorAll("thead th"), (header) => header.textContent.trim());
  table.querySelectorAll("tbody tr").forEach((row) => {
    const cells = Array.from(row.children).filter((cell) => cell.tagName === "TD");
    if (cells.length === 1 && cells[0].hasAttribute("colspan")) return;
    cells.forEach((cell, index) => {
      cell.dataset.label = labels[index] || "";
    });
  });
}

document.querySelectorAll("table").forEach((table) => {
  addResponsiveTableLabels(table);
  const body = table.tBodies[0];
  if (body) {
    new MutationObserver(() => addResponsiveTableLabels(table)).observe(body, {
      childList: true,
      subtree: true,
    });
  }
});

async function apiRequest(url, options = {}) {
  const response = await fetch(url, {
    credentials: "same-origin",
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });

  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    const error = new Error(data.detail || "The request could not be completed.");
    error.status = response.status;
    throw error;
  }
  return data;
}

async function loadRoleContext() {
  try {
    const profile = await apiRequest("/auth/me");
    document.querySelectorAll("[data-role]").forEach((item) => {
      const allowed = item.dataset.role.split(",");
      item.hidden = !allowed.includes(profile.role);
    });

    const customerPaths = ["/dashboard", "/customer/dashboard", "/vehicles", "/bookings"];
    document.querySelectorAll(".sidebar-nav a").forEach((link) => {
      if (profile.role === "customer") {
        link.hidden = !customerPaths.includes(link.getAttribute("href"));
      }
      if (profile.role === "staff" && link.dataset.role === "admin") {
        link.hidden = true;
      }
    });

    document.querySelectorAll("#account-name").forEach((element) => {
      element.textContent = `${profile.full_name} / ${profile.role.toUpperCase()}`;
    });
  } catch (error) {
    if (
      error.status === 401 &&
      !window.location.pathname.includes("login") &&
      !window.location.pathname.includes("signup")
    ) {
      window.location.href = "/login";
    } else if (error.status !== 401) {
      console.error("Unable to load account context:", error);
    }
  }
}
loadRoleContext();

document.querySelectorAll("[data-logout]").forEach((button) => {
  button.addEventListener("click", async () => {
    try {
      await apiRequest("/auth/logout", { method: "POST" });
    } finally {
      window.location.href = "/login";
    }
  });
});

const menuButton = document.querySelector("#mobile-menu");
const sidebar = document.querySelector("#sidebar");
if (menuButton && sidebar) {
  menuButton.addEventListener("click", () => sidebar.classList.toggle("open"));
}
