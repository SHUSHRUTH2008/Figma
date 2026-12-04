// Phone: digits only, max 10
const phone = document.getElementById("phone");
if (phone) phone.addEventListener("input", () => { phone.value = phone.value.replace(/\D/g, "").slice(0, 10); });

// Team name is needed only when the team has more than one member
const size = document.getElementById("team_size");
const teamField = document.getElementById("team-name-field");
if (size && teamField) {
  const sync = () => { teamField.hidden = Number(size.value) <= 1; };
  size.addEventListener("input", sync); sync();
}

// Disable submit once to avoid double registrations
const form = document.getElementById("register-form");
if (form) form.addEventListener("submit", () => {
  const b = form.querySelector("button[type=submit]");
  if (b) { b.disabled = true; b.textContent = "Registering..."; }
});
