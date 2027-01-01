// Shared helpers for every authenticated page (everything except the login page).

function requireLogin() {
  if (!isLoggedIn()) {
    window.location.href = "/index.html";
    return false;
  }
  return true;
}

function initShell() {
  const signOutBtn = document.getElementById("sign-out-btn");
  signOutBtn.addEventListener("click", () => {
    clearToken();
    window.location.href = "/index.html";
  });
}

// The signed-in email in the top bar opens the change-password page.
function showAccountLink(user) {
  const link = document.createElement("a");
  link.href = "/account.html";
  link.className = "row-link";
  link.title = "Change password";
  link.textContent = `${user.email} \u00b7 ${user.role}`;
  document.getElementById("current-user").replaceChildren(link);
}

async function loadShellUser() {
  try {
    const user = await getCurrentUser();
    showAccountLink(user);
    if (user.role === "admin") enableUsersLink(); return user;
  } catch (err) {
    window.location.href = "/index.html";
    return null;
  }
}

// Like apiFetch, but an expired/invalid session sends the user back to login.
async function authFetch(path, options) {
  const response = await apiFetch(path, options);
  if (response.status === 401) {
    window.location.href = "/index.html";
  }
  return response;
}

async function readError(response, fallback) {
  try {
    const data = await response.json();
    if (typeof data.detail === "string") {
      return data.detail;
    }
    // Validation errors (422) arrive as a list, one entry per bad field.
    if (Array.isArray(data.detail) && data.detail.length > 0) {
      return data.detail.map(describeFieldError).join(". ");
    }
  } catch (err) {
    // body wasn't JSON; fall through to the fallback message
  }
  return fallback;
}

// Turns { loc: ["body", "full_name"], msg: "..." } into "Full name: ...".
function describeFieldError(error) {
  const field = String(error.loc[error.loc.length - 1]).replace(/_/g, " ");
  const label = field.charAt(0).toUpperCase() + field.slice(1);
  if (field === "email" && error.type === "string_pattern_mismatch") {
    return `${label}: enter a valid email address`;
  }
  return `${label}: ${error.msg.replace(/^Value error, /, "")}`;
}

// The API returns naive UTC timestamps with no "Z"/offset marker (see GEN-16
// and GEN-19). Without one, JavaScript's Date parser treats a date-time
// string as LOCAL time, not UTC, which silently shows the wrong wall-clock
// hour to anyone not in the exact UTC+0 zone. Force UTC interpretation
// explicitly instead of trusting the string alone. If the API ever starts
// sending a real zone marker, this is a no-op - the check below skips it.
function parseApiDate(isoString) {
  const hasZone = /Z$|[+-]\d{2}:\d{2}$/.test(isoString);
  return new Date(hasZone ? isoString : `${isoString}Z`);
}

function formatDate(isoString) {
  const date = parseApiDate(isoString);
  return date.toLocaleDateString(undefined, {
    year: "numeric",
    month: "short",
    day: "numeric",
  });
}

function formatDateTime(isoString) {
  const date = parseApiDate(isoString);
  return date.toLocaleString(undefined, {
    year: "numeric",
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

function makeBadge(value) {
  const badge = document.createElement("span");
  badge.className = `badge badge-${value}`;
  badge.textContent = value.replace("_", " ");
  return badge;
}

// The sidebar shows "Users" as disabled text; admins get a real link.
function enableUsersLink() {
  for (const item of document.querySelectorAll(".sidebar-nav span.nav-item")) {
    const href = { Users: "/users.html", Departments: "/departments.html" }[item.textContent];
    if (!href) continue;
    const link = document.createElement("a");
    link.href = href;
    link.className = window.location.pathname === href ? "nav-item active" : "nav-item";
    link.textContent = item.textContent;
    item.replaceWith(link);
  }
}
