(function () {
  if (!requireLogin()) return;
  initShell();

  const errorEl = document.getElementById("load-error");
  const emptyEl = document.getElementById("empty-state");
  const table = document.getElementById("asset-table");
  const tbody = document.getElementById("asset-table-body");
  let canEdit = false;

  function textCell(value) {
    const cell = document.createElement("td");
    cell.textContent = value || "-";
    return cell;
  }

  function tagCell(asset) {
    if (!canEdit) return textCell(asset.asset_tag);
    const cell = document.createElement("td");
    const link = document.createElement("a");
    link.className = "row-link";
    link.href = `/new-asset.html?id=${asset.id}`;
    link.textContent = asset.asset_tag;
    cell.appendChild(link);
    return cell;
  }

  async function loadAssets() {
    try {
      const response = await authFetch("/assets");
      if (!response.ok) throw new Error("Could not load assets.");
      const assets = await response.json();
      if (assets.length === 0) {
        emptyEl.hidden = false;
        return;
      }
      for (const a of assets) {
        const row = document.createElement("tr");
        const statusCell = document.createElement("td");
        statusCell.appendChild(makeBadge(a.status));
        row.append(tagCell(a), textCell(a.name), textCell(a.category),
          textCell(a.serial_number), statusCell, textCell(a.warranty_expiry));
        tbody.appendChild(row);
      }
      table.hidden = false;
    } catch (err) {
      errorEl.textContent = err.message;
      errorEl.hidden = false;
    }
  }

  loadShellUser().then((user) => {
    canEdit = Boolean(user) && ["admin", "it_agent"].includes(user.role);
    document.getElementById("new-asset-btn").hidden = !canEdit;
    loadAssets();
  });
})();