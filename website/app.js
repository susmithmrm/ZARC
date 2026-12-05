/* ZARC portal interactions. No third-party code or network access. */

(function () {
  "use strict";

  var root = document.documentElement;
  var media = window.matchMedia ? window.matchMedia("(prefers-color-scheme: dark)") : null;

  function storedTheme() {
    try {
      var value = window.localStorage.getItem("zarc-theme");
      return value === "light" || value === "dark" ? value : "";
    } catch (error) {
      return "";
    }
  }

  function effectiveTheme() {
    return root.dataset.theme || (media && media.matches ? "dark" : "light");
  }

  function syncThemeButtons() {
    var dark = effectiveTheme() === "dark";
    document.querySelectorAll("[data-theme-toggle]").forEach(function (button) {
      button.setAttribute("aria-pressed", dark ? "true" : "false");
      button.title = dark ? "Switch to light theme" : "Switch to dark theme";
    });
  }

  var saved = storedTheme();
  if (saved) {
    root.dataset.theme = saved;
  }
  syncThemeButtons();

  document.querySelectorAll("[data-theme-toggle]").forEach(function (button) {
    button.addEventListener("click", function () {
      var next = effectiveTheme() === "dark" ? "light" : "dark";
      root.dataset.theme = next;
      try {
        window.localStorage.setItem("zarc-theme", next);
      } catch (error) {
        /* Storage can be unavailable; the theme still applies for this page. */
      }
      syncThemeButtons();
    });
  });

  var navToggle = document.querySelector("[data-nav-toggle]");
  if (navToggle) {
    navToggle.addEventListener("click", function () {
      var open = document.body.classList.toggle("nav-open");
      navToggle.setAttribute("aria-expanded", open ? "true" : "false");
    });
    document.querySelectorAll("#site-nav a").forEach(function (link) {
      link.addEventListener("click", function () {
        document.body.classList.remove("nav-open");
        navToggle.setAttribute("aria-expanded", "false");
      });
    });
    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape" && document.body.classList.contains("nav-open")) {
        document.body.classList.remove("nav-open");
        navToggle.setAttribute("aria-expanded", "false");
        navToggle.focus();
      }
    });
  }

  function pluralise(label, count) {
    if (count === 1 && label.slice(-1) === "s") {
      return label.slice(0, -1);
    }
    return label;
  }

  function initFilter(form) {
    var list = document.querySelector("[data-filter-list]");
    if (!list) {
      return;
    }
    var items = Array.prototype.slice.call(list.querySelectorAll("[data-filter-item]"));
    var count = document.querySelector("#count");
    var label = form.getAttribute("data-count-label") || "results";
    var empty = null;

    function rawValue(name) {
      var field = form.elements.namedItem(name);
      return field ? String(field.value || "").trim() : "";
    }

    function value(name) {
      return rawValue(name).toLowerCase();
    }

    function apply(push) {
      var query = value("q");
      var scope = value("scope");
      var profile = value("profile");
      var family = value("family");
      var need = value("need");
      var shown = 0;

      items.forEach(function (item) {
        var matches = true;
        if (query && (item.getAttribute("data-search") || "").indexOf(query) === -1) {
          matches = false;
        }
        if (scope && (item.getAttribute("data-scope") || "").toLowerCase() !== scope) {
          matches = false;
        }
        if (profile && (item.getAttribute("data-profile") || "").toLowerCase() !== profile) {
          matches = false;
        }
        if (family && (item.getAttribute("data-family") || "").toLowerCase() !== family) {
          matches = false;
        }
        if (need && (item.getAttribute("data-needs") || "").toLowerCase().indexOf(need) === -1) {
          matches = false;
        }
        item.hidden = !matches;
        if (matches) {
          shown += 1;
        }
      });

      if (count) {
        count.textContent = shown + " " + pluralise(label, shown);
      }
      if (shown === 0) {
        if (!empty) {
          empty = document.createElement("p");
          empty.className = "card";
          empty.textContent = "No record matches these filters. Reset the filters or search a different term.";
          list.parentNode.insertBefore(empty, list.nextSibling);
        }
        empty.hidden = false;
      } else if (empty) {
        empty.hidden = true;
      }
      if (push) {
        syncUrl();
      }
    }

    function syncUrl() {
      var params = new URLSearchParams(window.location.search);
      ["q", "scope", "profile", "family", "need"].forEach(function (name) {
        var current = rawValue(name);
        if (current) {
          params.set(name, current);
        } else {
          params.delete(name);
        }
      });
      var next = window.location.pathname + (params.toString() ? "?" + params.toString() : "");
      window.history.replaceState(null, "", next);
    }

    function loadUrl() {
      var params = new URLSearchParams(window.location.search);
      ["q", "scope", "profile", "family", "need"].forEach(function (name) {
        var field = form.elements.namedItem(name);
        var fromUrl = params.get(name);
        if (field && fromUrl) {
          field.value = fromUrl;
        }
      });
    }

    loadUrl();
    form.addEventListener("submit", function (event) {
      event.preventDefault();
      apply(true);
    });
    form.addEventListener("input", function () {
      apply(true);
    });
    form.addEventListener("change", function () {
      apply(true);
    });
    form.addEventListener("reset", function () {
      window.setTimeout(function () {
        apply(true);
      }, 0);
    });
    apply(false);
  }

  document.querySelectorAll("[data-filter]").forEach(initFilter);

  document.querySelectorAll("[data-table-filter]").forEach(function (form) {
    var field = form.querySelector('input[type="search"]');
    var list = document.querySelector("[data-table-filter-list]");
    if (!field || !list) {
      return;
    }
    var rows = Array.prototype.slice.call(list.querySelectorAll("tbody tr"));
    var count = document.querySelector("#count");
    var label = count ? count.textContent.replace(/^\s*\d+\s*/, "") || "terms" : "terms";

    function apply() {
      var query = field.value.trim().toLowerCase();
      var shown = 0;
      rows.forEach(function (row) {
        var matches = !query || row.textContent.toLowerCase().indexOf(query) !== -1;
        row.hidden = !matches;
        if (matches) {
          shown += 1;
        }
      });
      if (count) {
        count.textContent = shown + " " + pluralise(label, shown);
      }
      var params = new URLSearchParams(window.location.search);
      if (query) {
        params.set("q", query);
      } else {
        params.delete("q");
      }
      var next = window.location.pathname + (params.toString() ? "?" + params.toString() : "");
      window.history.replaceState(null, "", next);
    }

    var params = new URLSearchParams(window.location.search);
    if (params.get("q")) {
      field.value = params.get("q");
    }
    field.addEventListener("input", apply);
    form.addEventListener("submit", function (event) {
      event.preventDefault();
      apply();
    });
    form.addEventListener("reset", function () {
      window.setTimeout(apply, 0);
    });
    apply();
  });

  var demo = document.querySelector("[data-demo]");
  if (demo) {
    var steps = Array.prototype.slice.call(demo.querySelectorAll("[data-demo-step]"));
    var status = demo.querySelector("[data-demo-status]");
    var previous = demo.querySelector("[data-demo-prev]");
    var next = demo.querySelector("[data-demo-next]");
    var current = -1;

    function show(index) {
      if (!steps.length) {
        return;
      }
      current = (index + steps.length) % steps.length;
      steps.forEach(function (step, position) {
        step.classList.toggle("is-active", position === current);
      });
      if (status) {
        var heading = steps[current].querySelector("h3");
        status.textContent =
          "Step " + (current + 1) + " of " + steps.length + " · " + (heading ? heading.textContent : "");
      }
    }

    if (next) {
      next.addEventListener("click", function () {
        show(current + 1);
      });
    }
    if (previous) {
      previous.addEventListener("click", function () {
        show(current < 0 ? steps.length - 1 : current - 1);
      });
    }
    steps.forEach(function (step, position) {
      step.addEventListener("click", function () {
        show(position);
      });
    });
  }

  var zoom = document.createElement("dialog");
  zoom.className = "zoom-dialog";
  zoom.setAttribute("aria-label", "Enlarged diagram");
  var close = document.createElement("button");
  close.type = "button";
  close.className = "zoom-close";
  close.textContent = "Close";
  var zoomImage = document.createElement("img");
  zoomImage.alt = "";
  zoom.appendChild(close);
  zoom.appendChild(zoomImage);
  document.body.appendChild(zoom);

  close.addEventListener("click", function () {
    zoom.close();
  });
  zoom.addEventListener("click", function (event) {
    if (event.target === zoom) {
      zoom.close();
    }
  });

  document.addEventListener("click", function (event) {
    var image = event.target.closest ? event.target.closest("img[data-zoom]") : null;
    if (!image) {
      return;
    }
    event.preventDefault();
    event.stopPropagation();
    zoomImage.src = image.currentSrc || image.src;
    zoomImage.alt = image.alt || "Architecture diagram";
    if (typeof zoom.showModal === "function") {
      zoom.showModal();
    }
  });
})();

/* Architecture register search: records are rendered in HTML and work without JS. */
(function () {
  "use strict";
  var field = document.querySelector("[data-arc-search]");
  var count = document.querySelector("[data-arc-count]");
  if (!field || !count) return;
  var records = Array.prototype.slice.call(document.querySelectorAll("[data-arc-record]"));
  var label = count.textContent.trim().replace(/^\d+\s+/, "");
  field.addEventListener("input", function () {
    var query = field.value.trim().toLowerCase();
    var shown = 0;
    records.forEach(function (record) {
      record.hidden = !!query && record.textContent.toLowerCase().indexOf(query) === -1;
      if (!record.hidden) shown += 1;
    });
    count.textContent = shown + " / " + records.length + " " + label;
  });
}());
