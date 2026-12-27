(function () {
  if (!requireLogin()) return;
  initShell();

  const byId = (id) => document.getElementById(id);
  const form = byId("user-form");
  const button = byId("submit-btn");
  const departmentNames = new Map();
  let currentUserId = null;
  let editingId = null; // null means the form adds a new user

  function show(id, message) {
    byId(id).textContent = message;
    byId(id).hidden = false;
  }

  function textCell(text) {
    const cell = document.createElement("td");
    cell.textContent = text || "-";
    return cell;
  }

  function actionLink(label, onClick) {
    const link = document.createElement("a");
    link.href = "#";
    link.className = "row-link";
    link.textContent = label;
    link.style.marginRight = "0.75rem";
    link.addEventListener("click", (event) => {
      event.preventDefault();
      onClick();
    });
    return link;
  }

  // POST a new user, or PATCH an existing one. Throws with the API's reason.
  async function saveUser(path, method, data) {
    const response = await authFetch(path, {
      method,
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
    });
    if (!response.ok) throw new Error(await readError(response, "Could not save the user."));
  }

  function resetForm() {
    editingId = null;
    form.reset();
    byId("form-title").textContent = "Add user";
    byId("password-label").textContent = "Temporary password";
    byId("password").required = true;
    byId("role").disabled = false;
    button.textContent = "Add user";
    byId("cancel-btn").hidden = true;
    byId("submit-error").hidden = true;
  }

  function startEdit(user) {
    resetForm();
    editingId = user.id;
    byId("form-title").textContent = `Edit ${user.email}`;
    byId("full-name").value = user.full_name;
    byId("email").value = user.email;
    byId("role").value = user.role;
    byId("role").disabled = user.id === currentUserId; // keep your own admin role
    byId("department").value = user.department_id || "";
    byId("password-label").textContent = "New password (leave blank to keep the current one)";
    byId("password").required = false;
    button.textContent = "Save changes";
    byId("cancel-btn").hidden = false;
    byId("full-name").focus();
  }

  async function setActive(user, active) {
    const action = active ? "Activate" : "Deactivate";
    if (!window.confirm(`${action} ${user.email}?`)) return;
    byId("load-error").hidden = true;
    try {
      await saveUser(`/users/${user.id}`, "PATCH", { is_active: active });
      await loadUsers();
    } catch (err) {
      show("load-error", err.message);
    }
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
      const actions = document.createElement("td");
      actions.appendChild(actionLink("Edit", () => startEdit(user)));
      if (user.id !== currentUserId) {
        actions.appendChild(actionLink(user.is_active ? "Deactivate" : "Activate",
          () => setActive(user, !user.is_active)));
      }
      row.append(textCell(user.full_name), textCell(user.email),
        textCell(user.role.replace("_", " ")),
        textCell(departmentNames.get(user.department_id)),
        textCell(user.is_active ? "Yes" : "No"), actions);
      return row;
    });
    byId("user-table-body").replaceChildren(...rows);
    byId("user-table").hidden = false;
  }

  byId("cancel-btn").addEventListener("click", resetForm);

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    byId("submit-error").hidden = true;
    button.disabled = true;
    try {
      const department = byId("department").value;
      const data = {
        full_name: byId("full-name").value.trim(),
        email: byId("email").value.trim(),
        role: byId("role").value,
        department_id: department ? Number(department) : null,
      };
      const password = byId("password").value;
      if (password) data.password = password;

      if (editingId === null) {
        await saveUser("/users", "POST", data);
      } else {
        await saveUser(`/users/${editingId}`, "PATCH", data);
      }
      resetForm();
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
    currentUserId = user.id;
    try {
      await loadDepartments();
      await loadUsers();
      form.hidden = false;
    } catch (err) {
      show("load-error", err.message);
    }
  });
})();
