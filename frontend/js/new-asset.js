(function () {
  if (!requireLogin()) return;
  initShell();

  const form = document.getElementById("new-asset-form");
  const errorEl = document.getElementById("submit-error");
  const button = document.getElementById("submit-btn");
  const value = (field) => document.getElementById(field).value.trim();

  // With ?id= in the address we are editing, otherwise adding
  const id = new URLSearchParams(window.location.search).get("id");
  const url = id ? `/assets/${encodeURIComponent(id)}` : "/assets";

  function showError(message) {
    errorEl.textContent = message;
    errorEl.hidden = false;
  }

  async function loadAsset() {
    button.disabled = true;
    const response = await authFetch(url);
    if (!response.ok) {
      showError(await readError(response, "Could not load the asset."));
      return;
    }
    const asset = await response.json();
    const fields = { "asset-tag": asset.asset_tag, name: asset.name, category: asset.category,
      serial: asset.serial_number, status: asset.status, warranty: asset.warranty_expiry };
    for (const [field, text] of Object.entries(fields)) {
      document.getElementById(field).value = text || "";
    }
    button.disabled = false;
  }

  if (id) {
    document.querySelector(".topbar-title").textContent = "Edit asset";
    button.textContent = "Save changes";
    loadAsset();
  }

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    errorEl.hidden = true;
    button.disabled = true;
    try {
      const response = await authFetch(url, {
        method: id ? "PATCH" : "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          asset_tag: value("asset-tag"),
          name: value("name"),
          category: value("category"),
          serial_number: value("serial") || null,
          status: value("status"),
          warranty_expiry: value("warranty") || null,
        }),
      });
      if (!response.ok) {
        throw new Error(await readError(response, "Could not save the asset."));
      }
      window.location.href = "/assets.html";
    } catch (err) {
      showError(err.message);
      button.disabled = false;
    }
  });

  loadShellUser();
})();