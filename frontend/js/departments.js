(function () {
  if (!requireLogin()) return;
  initShell();

  const byId = (id) => document.getElementById(id);
  const form = byId("new-department-form");
  const button = byId("submit-btn");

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
    if (!response.ok) throw new Error(await readError(response, "Could not load departments."));
    const departments = await response.json();
    byId("department-table-body").replaceChildren(...departments.map((department) => {
      const row = document.createElement("tr");
      row.append(textCell(department.name), textCell(department.description));
      return row;
    }));
    byId("empty-state").hidden = departments.length > 0;
    byId("department-table").hidden = departments.length === 0;
  }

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
      const response = await authFetch("/departments", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name, description: byId("description").value.trim() || null }),
      });
      if (!response.ok) throw new Error(await readError(response, "Could not add the department."));
      form.reset();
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
