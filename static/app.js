(function () {
  "use strict";

  // Theme toggle (persisted in localStorage)
  var themeToggle = document.querySelector("[data-theme-toggle]");
  if (themeToggle) {
    var updateLabel = function () {
      var isDark = document.documentElement.getAttribute("data-theme") === "dark";
      themeToggle.setAttribute("aria-label", isDark ? "Switch to light mode" : "Switch to dark mode");
      themeToggle.setAttribute("title", isDark ? "Light mode" : "Dark mode");
    };
    updateLabel();
    themeToggle.addEventListener("click", function () {
      var next = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
      document.documentElement.setAttribute("data-theme", next);
      try {
        localStorage.setItem("todo-theme", next);
      } catch (e) {}
      updateLabel();
    });
  }

  // Subtle topbar shadow on scroll
  var topbar = document.querySelector(".topbar");
  if (topbar) {
    var onScroll = function () {
      topbar.classList.toggle("scrolled", window.scrollY > 6);
    };
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
  }

  // Dismissible flash alerts (+ gentle auto-dismiss for non-error messages)
  document.querySelectorAll("[data-flash]").forEach(function (flash) {
    var closeBtn = flash.querySelector("[data-flash-close]");
    var dismiss = function () {
      if (flash.classList.contains("is-dismissing")) return;
      flash.classList.add("is-dismissing");
      window.setTimeout(function () {
        flash.remove();
      }, 260);
    };
    if (closeBtn) {
      closeBtn.addEventListener("click", dismiss);
    }
    if (!flash.classList.contains("error")) {
      window.setTimeout(dismiss, 4500);
    }
  });

  // Password show/hide toggle on auth forms
  document.querySelectorAll("[data-password-toggle]").forEach(function (btn) {
    var input = btn.parentElement && btn.parentElement.querySelector("input");
    if (!input) return;
    btn.addEventListener("click", function () {
      var show = input.type === "password";
      input.type = show ? "text" : "password";
      btn.textContent = show ? "Hide" : "Show";
      btn.setAttribute("aria-label", show ? "Hide password" : "Show password");
      input.focus();
    });
  });

  // Live search filter on lists page
  var listSearch = document.querySelector("[data-list-search]");
  if (listSearch) {
    var cards = Array.from(document.querySelectorAll("[data-list-card]"));
    var noMatches = document.querySelector("[data-list-no-matches]");
    listSearch.addEventListener("input", function () {
      var query = listSearch.value.trim().toLowerCase();
      var visible = 0;
      cards.forEach(function (card) {
        var name = (card.getAttribute("data-list-name") || "").toLowerCase();
        var match = !query || name.indexOf(query) !== -1;
        card.classList.toggle("is-hidden", !match);
        if (match) visible += 1;
      });
      if (noMatches) {
        noMatches.classList.toggle("is-hidden", visible > 0);
      }
    });
  }

  // Task filter tabs (All / Open / Done) on list detail page
  var filterTabs = Array.from(document.querySelectorAll("[data-task-filter]"));
  if (filterTabs.length) {
    var tasks = Array.from(document.querySelectorAll("[data-task-item]"));
    var emptyFilter = document.querySelector("[data-filter-empty]");
    filterTabs.forEach(function (tab) {
      tab.addEventListener("click", function () {
        var mode = tab.getAttribute("data-task-filter");
        filterTabs.forEach(function (t) {
          var active = t === tab;
          t.classList.toggle("is-active", active);
          t.setAttribute("aria-pressed", active ? "true" : "false");
        });
        var visible = 0;
        tasks.forEach(function (task) {
          var isDone = task.getAttribute("data-done") === "true";
          var show = mode === "all" || (mode === "open" && !isDone) || (mode === "done" && isDone);
          task.classList.toggle("is-hidden", !show);
          if (show) visible += 1;
        });
        if (emptyFilter) {
          emptyFilter.classList.toggle("is-hidden", tasks.length === 0 || visible > 0);
        }
      });
    });
  }

  // Highlight Save / Rename buttons only when an input value changes
  document.querySelectorAll("[data-dirty-form]").forEach(function (form) {
    var input = form.querySelector("[data-dirty-input]");
    var submit = form.querySelector("button[type='submit']");
    if (!input || !submit) return;
    var initial = input.value;
    var row = form.closest("[data-task-item]") || form;
    var sync = function () {
      var changed = input.value !== initial;
      row.classList.toggle("has-changes", changed);
      submit.classList.toggle("is-dirty", changed);
    };
    input.addEventListener("input", sync);
    sync();
  });
})();
