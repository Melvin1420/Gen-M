(function () {
  if (!requireLogin()) return;
  initShell();
  loadShellUser();

  const byId = (id) => document.getElementById(id);
  const form = byId("password-form");
  const button = byId("submit-btn");

  function showError(message) {
    byId("submit-error").textContent = message;
    byId("submit-error").hidden = false;
  }

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    byId("submit-error").hidden = true;
    byId("success-message").hidden = true;

    const newPassword = byId("new-password").value;
    if (newPassword !== byId("confirm-password").value) {
      showError("The new passwords do not match.");
      return;
    }

    button.disabled = true;
    try {
      const response = await authFetch("/auth/password", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          current_password: byId("current-password").value,
          new_password: newPassword,
        }),
      });
      if (!response.ok) {
        throw new Error(await readError(response, "Could not change the password."));
      }
      setToken((await response.json()).access_token);
      form.reset();
      byId("success-message").hidden = false;
    } catch (err) {
      showError(err.message);
    } finally {
      button.disabled = false;
    }
  });
})();
