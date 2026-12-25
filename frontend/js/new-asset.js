(function () {
  if (!requireLogin()) return;
  initShell();

  const form = document.getElementById("new-asset-form");
  const errorEl = document.getElementById("submit-error");
  const button = document.getElementById("submit-btn");
  const value = (id) => document.getElementById(id).value.trim();

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    errorEl.hidden = true;
    button.disabled = true;
    try {
      const response = await authFetch("/assets", {
        method: "POST",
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
        throw new Error(await readError(response, "Could not add the asset."));
      }
      window.location.href = "/assets.html";
    } catch (err) {
      errorEl.textContent = err.message;
      errorEl.hidden = false;
      button.disabled = false;
    }
  });

  loadShellUser();
})();