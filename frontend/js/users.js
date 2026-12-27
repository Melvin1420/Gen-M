(function () {
  if (!requireLogin()) return;
  initShell();

  const byId = (id) => document.getElementById(id);
  const form = byId("new-user-form");
  const button = byId("submit-btn");
  const departmentNames = new Map();

  function show(id, message) {
    byId(id).textContent = message;
    byId(id).hidden = false;
  }

  function textCell(text) {
    const cell = document.createElement("td");
    cell.textContent = text || "-";
    return cell;
  }

  async function loadDepartments() {
    const response = await authFetch("/departments");
    if (!response.ok) throw new Error("Could not load departments.");
    for (const department of await response.json()) {
      departmentNames.set(department.id, department.name);
      byId("department").add(new Option(department.name, department.id));
    }
  }

  async function loadUsers() {
    const response = await authFetch("/users");
    if (!response.ok) throw new Error(await readError(response, "Could not load users."));
    const rows = (await response.json()).map((user) => {
      const row = document.createElement("tr");
      row.append(textCell(user.full_name), textCell(user.email),
        textCell(user.role.replace("_", " ")),
        textCell(departmentNames.get(user.department_id)),
        textCell(user.is_active ? "Yes" : "No"));
      return row;
    });
    byId("user-table-body").replaceChildren(...rows);
    byId("user-table").hidden = false;
  }

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    byId("submit-error").hidden = true;
    button.disabled = true;
    try {
      const department = byId("department").value;
      const response = await authFetch("/users", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          full_name: byId("full-name").value.trim(),
          email: byId("email").value.trim(),
          password: byId("password").value,
          role: byId("role").value,
          department_id: department ? Number(department) : null,
        }),
      });
      if (!response.ok) throw new Error(await readError(response, "Could not add the user."));
      form.reset();
      await loadUsers();
    } catch (err) {
      show("submit-error", err.message);
    } finally {
      button.disabled = false;
    }
  });

  loadShellUser().then(async (user) => {
    if (!user) return;
    if (user.role !== "admin") {
      show("load-error", "Only admins can manage users.");
      return;
    }
    try {
      await loadDepartments();
      await loadUsers();
      form.hidden = false;
    } catch (err) {
      show("load-error", err.message);
    }
  });
})();
