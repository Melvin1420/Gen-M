(function () {
  if (!requireLogin()) return;
  initShell();

  const byId = (id) => document.getElementById(id);
  const form = byId("department-form");
  const button = byId("submit-btn");
  let editingId = null; // null means the form adds a new department

  function show(id, message) {
    byId(id).textContent = message;
    byId(id).hidden = false;
  }

  function textCell(text) {
    const cell = document.createElement("td");
    cell.textContent = text || "-";
    return cell;
  }

  function resetForm() {
    editingId = null;
    form.reset();
    byId("form-title").textContent = "Add department";
    button.textContent = "Add department";
    byId("cancel-btn").hidden = true;
    byId("submit-error").hidden = true;
  }

  function startEdit(department) {
    resetForm();
    editingId = department.id;
    byId("form-title").textContent = `Edit ${department.name}`;
    byId("name").value = department.name;
    byId("description").value = department.description || "";
    button.textContent = "Save changes";
    byId("cancel-btn").hidden = false;
    byId("name").focus();
  }

  function editCell(department) {
    const cell = document.createElement("td");
    const link = document.createElement("a");
    link.href = "#";
    link.className = "row-link";
    link.textContent = "Edit";
    link.addEventListener("click", (event) => {
      event.preventDefault();
      startEdit(department);
    });
    cell.appendChild(link);
    return cell;
  }

  async function loadDepartments() {
    const response = await authFetch("/departments");
    if (!response.ok) throw new Error(await readError(response, "Could not load departments."));
    const departments = await response.json();
    byId("department-table-body").replaceChildren(...departments.map((department) => {
      const row = document.createElement("tr");
      row.append(textCell(department.name), textCell(department.description), editCell(department));
      return row;
    }));
    byId("empty-state").hidden = departments.length > 0;
    byId("department-table").hidden = departments.length === 0;
  }

  byId("cancel-btn").addEventListener("click", resetForm);

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    byId("submit-error").hidden = true;
    const name = byId("name").value.trim();
    if (!name) {
      show("submit-error", "Enter a department name.");
      return;
    }
    button.disabled = true;
    try {
      const path = editingId === null ? "/departments" : `/departments/${editingId}`;
      const response = await authFetch(path, {
        method: editingId === null ? "POST" : "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name, description: byId("description").value.trim() || null }),
      });
      if (!response.ok) throw new Error(await readError(response, "Could not save the department."));
      resetForm();
      await loadDepartments();
    } catch (err) {
      show("submit-error", err.message);
    } finally {
      button.disabled = false;
    }
  });

  loadShellUser().then(async (user) => {
    if (!user) return;
    if (user.role !== "admin") {
      show("load-error", "Only admins can manage departments.");
      return;
    }
    try {
      await loadDepartments();
      form.hidden = false;
    } catch (err) {
      show("load-error", err.message);
    }
  });
})();
