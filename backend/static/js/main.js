document.addEventListener("DOMContentLoaded", function () {
  // Mobile nav toggle
  const navToggle = document.getElementById("navToggle");
  const navLinks = document.getElementById("navLinks");
  if (navToggle && navLinks) {
    navToggle.addEventListener("click", () => navLinks.classList.toggle("open"));
  }

  // Auto-hide flash messages
  document.querySelectorAll(".alert").forEach((el) => {
    setTimeout(() => {
      el.style.transition = "opacity 0.5s ease";
      el.style.opacity = "0";
      setTimeout(() => el.remove(), 500);
    }, 4000);
  });

  // Client-side form validation
  document.querySelectorAll(".js-validate").forEach((form) => {
    form.addEventListener("submit", function (e) {
      let valid = true;
      form.querySelectorAll("[required]").forEach((field) => {
        clearFieldError(field);
        if (!field.value.trim()) {
          showFieldError(field, "This field is required.");
          valid = false;
        }
      });

      // Email format check
      const emailField = form.querySelector('input[type="email"]');
      if (emailField && emailField.value) {
        const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        if (!re.test(emailField.value)) {
          showFieldError(emailField, "Enter a valid email address.");
          valid = false;
        }
      }

      // Password match check (register form)
      const pw = form.querySelector("#password");
      const confirmPw = form.querySelector("#confirm_password");
      if (pw && confirmPw && pw.value !== confirmPw.value) {
        showFieldError(confirmPw, "Passwords do not match.");
        valid = false;
      }

      if (!valid) e.preventDefault();
    });
  });

  function showFieldError(field, message) {
    let err = field.parentElement.querySelector(".js-field-error");
    if (!err) {
      err = document.createElement("span");
      err.className = "field-error js-field-error";
      field.parentElement.appendChild(err);
    }
    err.textContent = message;
    field.style.borderColor = "#ef4444";
  }

  function clearFieldError(field) {
    const err = field.parentElement.querySelector(".js-field-error");
    if (err) err.remove();
    field.style.borderColor = "";
  }

  // Live search (debounced) on tasks page
  const searchInput = document.getElementById("searchInput");
  if (searchInput) {
    let debounceTimer;
    searchInput.addEventListener("input", function () {
      clearTimeout(debounceTimer);
      const value = this.value;
      debounceTimer = setTimeout(() => {
        const url = new URL(window.location.href);
        if (value) {
          url.searchParams.set("q", value);
        } else {
          url.searchParams.delete("q");
        }
        window.location.href = url.toString();
      }, 600);
    });
  }
});
