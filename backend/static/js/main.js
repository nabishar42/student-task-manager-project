document.addEventListener("DOMContentLoaded", function () {
  // ---------------------------------------------------------------------
  // Mobile nav toggle
  // ---------------------------------------------------------------------
  const navToggle = document.getElementById("navToggle");
  const navLinks = document.getElementById("navLinks");
  if (navToggle && navLinks) {
    navToggle.addEventListener("click", () => {
      const isOpen = navLinks.classList.toggle("open");
      navToggle.setAttribute("aria-expanded", isOpen ? "true" : "false");
    });
  }

  // ---------------------------------------------------------------------
  // Auto-hide flash messages
  // ---------------------------------------------------------------------
  document.querySelectorAll(".alert").forEach((el) => {
    setTimeout(() => {
      el.style.transition = "opacity 0.5s ease";
      el.style.opacity = "0";
      setTimeout(() => el.remove(), 500);
    }, 4000);
  });

  // ---------------------------------------------------------------------
  // Client-side form validation (first line of defense only -- the server
  // always re-validates everything; this just gives faster feedback).
  // ---------------------------------------------------------------------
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

      const emailField = form.querySelector('input[type="email"]');
      if (emailField && emailField.value) {
        const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        if (!re.test(emailField.value)) {
          showFieldError(emailField, "Enter a valid email address.");
          valid = false;
        }
      }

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

  // ---------------------------------------------------------------------
  // Live task filtering (search + category + status), genuinely AJAX now.
  //
  // Previously this only redirected the whole page via
  // window.location.href after a debounce, which was a full reload
  // dressed up as "live search" -- it also silently discarded the
  // category/status filters' AJAX potential and left a dead, unused
  // backend endpoint. This version actually fetches the filtered results
  // and swaps them in, while keeping the plain GET form as a working
  // no-JS fallback and syncing the URL via history.pushState so filtered
  // views stay bookmarkable/shareable.
  // ---------------------------------------------------------------------
  const filterForm = document.getElementById("filterForm");
  const taskResults = document.getElementById("taskResults");

  if (filterForm && taskResults) {
    const ajaxUrl = filterForm.dataset.ajaxUrl;
    let currentRequestId = 0;

    async function loadTasks(params, pushUrl) {
      const requestId = ++currentRequestId;
      taskResults.setAttribute("aria-busy", "true");
      try {
        const res = await fetch(`${ajaxUrl}?${params.toString()}`, {
          headers: { "X-Requested-With": "XMLHttpRequest" },
        });
        if (!res.ok) throw new Error(`Request failed: ${res.status}`);
        const html = await res.text();

        // If the user kept typing/changing filters while this request was
        // in flight, a newer request has already started -- discard this
        // now-stale response instead of letting it overwrite fresher
        // results (classic out-of-order-response race).
        if (requestId !== currentRequestId) return;

        taskResults.innerHTML = html;
        if (pushUrl) {
          const url = new URL(window.location.href);
          url.search = params.toString();
          history.pushState({}, "", url);
        }
      } catch (err) {
        console.error("Task filter request failed:", err);
      } finally {
        if (requestId === currentRequestId) {
          taskResults.removeAttribute("aria-busy");
        }
      }
    }

    function paramsFromForm() {
      const params = new URLSearchParams();
      const q = filterForm.querySelector('[name="q"]').value.trim();
      const category = filterForm.querySelector('[name="category"]').value;
      const status = filterForm.querySelector('[name="status"]').value;
      if (q) params.set("q", q);
      if (category && category !== "0") params.set("category", category);
      if (status) params.set("status", status);
      return params;
    }

    // Plain "Filter" button / Enter key -> AJAX instead of full submit.
    filterForm.addEventListener("submit", function (e) {
      e.preventDefault();
      loadTasks(paramsFromForm(), true);
    });

    // Debounced live search as the user types.
    const searchInput = document.getElementById("searchInput");
    if (searchInput) {
      let debounceTimer;
      searchInput.addEventListener("input", function () {
        clearTimeout(debounceTimer);
        debounceTimer = setTimeout(() => loadTasks(paramsFromForm(), true), 400);
      });
    }

    // Category/status selects update immediately on change, no debounce.
    filterForm.querySelectorAll("select").forEach((select) => {
      select.addEventListener("change", () => loadTasks(paramsFromForm(), true));
    });

    // ---------------------------------------------------------------------
    // Toggle / delete actions inside the task grid, handled via event
    // delegation on #taskResults so it keeps working after every AJAX
    // re-render (the grid's inner HTML is replaced wholesale each time,
    // so listeners bound to individual cards would be lost otherwise).
    // CSRF is satisfied by submitting the form's own csrf_token field via
    // FormData -- no separate token plumbing needed.
    // ---------------------------------------------------------------------
    taskResults.addEventListener("submit", async function (e) {
      const form = e.target;
      if (!form.classList.contains("js-ajax-form")) return;
      e.preventDefault();

      if (form.classList.contains("js-confirm-delete")) {
        const message = form.dataset.confirm || "Are you sure?";
        if (!window.confirm(message)) return;
      }

      try {
        const res = await fetch(form.action, {
          method: "POST",
          headers: { "X-Requested-With": "XMLHttpRequest" },
          body: new FormData(form),
        });
        if (!res.ok) throw new Error(`Request failed: ${res.status}`);
        // Refresh the grid with whatever filters are currently active
        // rather than hand-patching the DOM, so it can never drift out of
        // sync with the server's filtered/sorted view.
        loadTasks(paramsFromForm(), false);
      } catch (err) {
        console.error("Task action failed:", err);
        alert("Something went wrong. Please try again.");
      }
    });
  }

  // ---------------------------------------------------------------------
  // Same confirm-before-delete pattern for pages without the AJAX grid
  // (e.g. Categories page), where forms submit normally.
  // ---------------------------------------------------------------------
  document.querySelectorAll(".js-confirm-delete:not(.js-ajax-form)").forEach((form) => {
    form.addEventListener("submit", function (e) {
      const message = form.dataset.confirm || "Are you sure?";
      if (!window.confirm(message)) {
        e.preventDefault();
      }
    });
  });
});
