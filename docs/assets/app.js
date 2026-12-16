(function () {
  "use strict";
  var data = window.RESULTS;
  var sites = data.sites;

  var LABEL = {
    CONFIRMED: "Confirmed",
    SUBMITTED_UNCONFIRMED: "Sent, unconfirmed",
    REJECTED: "Rejected",
    BLOCKED: "Blocked",
    NO_FORM: "No form",
    NO_INVENTORY: "No inventory",
    ERROR: "Error"
  };
  var ICON = { CONFIRMED: "✓", SUBMITTED_UNCONFIRMED: "!", REJECTED: "×", BLOCKED: "⊘", NO_FORM: "–", NO_INVENTORY: "–", ERROR: "?" };
  var ORDER = ["CONFIRMED", "SUBMITTED_UNCONFIRMED", "REJECTED", "BLOCKED", "NO_FORM", "ERROR"];
  var GROUPS = ["Initial set", "Holdout 1", "Holdout 2", "Holdout 3"];

  function el(tag, attrs, html) {
    var e = document.createElement(tag);
    for (var k in attrs || {}) e.setAttribute(k, attrs[k]);
    if (html != null) e.innerHTML = html;
    return e;
  }
  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function badge(r) {
    return '<span class="badge b-' + r + '"><i aria-hidden="true">' + ICON[r] + "</i>" + LABEL[r] + "</span>";
  }
  function count(list, fn) { return list.filter(fn).length; }

  // ---------- theme toggle
  var root = document.documentElement;
  var saved = localStorage.getItem("theme");
  if (saved) root.setAttribute("data-theme", saved);
  document.getElementById("theme").addEventListener("click", function () {
    var dark = root.getAttribute("data-theme") === "dark" ||
      (!root.getAttribute("data-theme") && matchMedia("(prefers-color-scheme: dark)").matches);
    var next = dark ? "light" : "dark";
    root.setAttribute("data-theme", next);
    localStorage.setItem("theme", next);
  });

  // ---------- stat tiles
  var unseen = sites.filter(function (s) { return s.group !== "Initial set"; });
  var tiles = [
    [sites.length, "dealer websites tested live"],
    [count(sites, function (s) { return s.final === "CONFIRMED"; }), "inquiries confirmed by the dealer"],
    [count(unseen, function (s) { return s.first === "CONFIRMED"; }) + " of " + unseen.length, "unseen sites confirmed on the first run"],
    ["0", "AI or LLM calls at runtime"]
  ];
  var tilesEl = document.getElementById("tiles");
  tiles.forEach(function (t) {
    tilesEl.appendChild(el("div", { class: "tile" }, '<div class="v">' + esc(t[0]) + '</div><div class="k">' + esc(t[1]) + "</div>"));
  });

  // ---------- chart: confirmed per test set, first run vs final
  var rows = GROUPS.map(function (g) {
    var inG = sites.filter(function (s) { return s.group === g; });
    return {
      group: g, total: inG.length,
      first: count(inG, function (s) { return s.first === "CONFIRMED"; }),
      final: count(inG, function (s) { return s.final === "CONFIRMED"; })
    };
  });
  var chart = document.getElementById("chart");
  var tip = document.getElementById("tip");
  var W = 760, padL = 92, padR = 70, rowH = 46, barH = 14, gap = 3, padT = 8;
  var H = padT + rows.length * rowH + 22;
  var maxV = Math.max.apply(null, rows.map(function (r) { return r.total; }));
  var x = function (v) { return padL + (W - padL - padR) * v / maxV; };
  var svg = ['<svg viewBox="0 0 ' + W + " " + H + '" xmlns="http://www.w3.org/2000/svg">'];
  for (var t = 0; t <= maxV; t += 5) {
    svg.push('<line class="grid" x1="' + x(t) + '" x2="' + x(t) + '" y1="' + padT + '" y2="' + (H - 20) + '"/>');
    svg.push('<text x="' + x(t) + '" y="' + (H - 4) + '" text-anchor="middle">' + t + "</text>");
  }
  function barPath(x0, y, w, h) {
    var r = Math.min(4, w / 2, h / 2);
    if (w <= 0) return "";
    return "M" + x0 + "," + y + "H" + (x0 + w - r) + "Q" + (x0 + w) + "," + y + " " + (x0 + w) + "," + (y + r) +
      "V" + (y + h - r) + "Q" + (x0 + w) + "," + (y + h) + " " + (x0 + w - r) + "," + (y + h) + "H" + x0 + "Z";
  }
  rows.forEach(function (r, i) {
    var y = padT + i * rowH + 6;
    svg.push('<text x="0" y="' + (y + barH + 2) + '" class="lbl">' + esc(r.group) + "</text>");
    [["first", "First run", "var(--series-1)"], ["final", "Final", "var(--series-2)"]].forEach(function (s, j) {
      var by = y + j * (barH + gap);
      var v = r[s[0]];
      svg.push('<path class="bar" data-i="' + i + '" d="' + barPath(x(0), by, x(v) - x(0), barH) + '" fill="' + s[2] + '"/>');
      svg.push('<text x="' + (x(v) + 6) + '" y="' + (by + barH - 3) + '">' + v + " of " + r.total + "</text>");
    });
    svg.push('<rect class="hit" data-i="' + i + '" x="0" y="' + (y - 4) + '" width="' + W + '" height="' + (2 * barH + gap + 8) + '"/>');
  });
  svg.push("</svg>");
  chart.innerHTML = svg.join("");
  chart.querySelectorAll(".hit").forEach(function (h) {
    h.addEventListener("mousemove", function (e) {
      var r = rows[+h.getAttribute("data-i")];
      tip.hidden = false;
      tip.textContent = r.group + ": first run " + r.first + " of " + r.total + ", final " + r.final + " of " + r.total;
      var box = chart.parentNode.getBoundingClientRect();
      tip.style.left = Math.min(e.clientX - box.left + 12, box.width - tip.offsetWidth - 8) + "px";
      tip.style.top = (e.clientY - box.top + 14) + "px";
      chart.querySelectorAll(".bar").forEach(function (b) { b.classList.toggle("dim", b.getAttribute("data-i") !== h.getAttribute("data-i")); });
    });
    h.addEventListener("mouseleave", function () {
      tip.hidden = true;
      chart.querySelectorAll(".bar").forEach(function (b) { b.classList.remove("dim"); });
    });
  });

  // ---------- filters + table
  var state = { result: "", group: "", q: "" };
  var chips = document.getElementById("chips");
  [""].concat(ORDER).forEach(function (r) {
    var n = r ? count(sites, function (s) { return s.final === r; }) : sites.length;
    if (r && !n) return;
    var b = el("button", { type: "button", class: "chip", "aria-pressed": r === "" ? "true" : "false", "data-r": r },
      (r ? badge(r) : "All") + ' <span class="c">' + n + "</span>");
    b.addEventListener("click", function () {
      state.result = r;
      chips.querySelectorAll(".chip").forEach(function (c) { c.setAttribute("aria-pressed", c === b ? "true" : "false"); });
      render();
    });
    chips.appendChild(b);
  });
  document.getElementById("group").addEventListener("change", function (e) { state.group = e.target.value; render(); });
  document.getElementById("q").addEventListener("input", function (e) { state.q = e.target.value.toLowerCase(); render(); });

  var tbody = document.querySelector("#table tbody");
  function render() {
    var list = sites.filter(function (s) {
      return (!state.result || s.final === state.result) &&
        (!state.group || s.group === state.group) &&
        (!state.q || (s.host + " " + s.platform).toLowerCase().indexOf(state.q) >= 0);
    }).sort(function (a, b) {
      return ORDER.indexOf(a.final) - ORDER.indexOf(b.final) || GROUPS.indexOf(a.group) - GROUPS.indexOf(b.group);
    });
    tbody.innerHTML = "";
    if (!list.length) {
      tbody.appendChild(el("tr", {}, '<td colspan="5" class="empty">No dealers match these filters.</td>'));
      return;
    }
    list.forEach(function (s) {
      var last = s.attempts[s.attempts.length - 1];
      var tr = el("tr", { tabindex: "0" },
        '<td class="dealer">' + esc(s.host.replace(/^www\./, "")) + "</td><td>" + esc(s.group) + "</td><td>" + esc(s.platform) +
        "</td><td>" + badge(s.final) + '</td><td class="detail">' + esc(s.summary || last.detail) + "</td>");
      tr.addEventListener("click", function () { open(s); });
      tr.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); open(s); } });
      tbody.appendChild(tr);
    });
  }

  // ---------- detail dialog
  var dlg = document.getElementById("detail");
  function open(s) {
    document.getElementById("d-title").textContent = s.host.replace(/^www\./, "");
    var meta = [s.group, s.platform];
    if (s.zip) meta.push("ZIP " + s.zip);
    var m = document.getElementById("d-meta");
    m.innerHTML = esc(meta.join(" · ")) + (s.vehicle_url ? ' · <a href="' + esc(s.vehicle_url) + '" target="_blank" rel="noopener">vehicle page used</a>' : "");
    var shot = document.getElementById("d-shot");
    shot.innerHTML = s.shot
      ? '<img src="' + esc(s.shot) + '" alt="Page right after the inquiry was submitted on ' + esc(s.host) + '" loading="lazy">'
      : '<div class="none">No confirmation screenshot: this dealer did not confirm the inquiry.</div>';
    var note = document.getElementById("d-note");
    note.textContent = s.note || "";
    note.hidden = !s.note;
    var ol = document.getElementById("d-attempts");
    ol.innerHTML = "";
    s.attempts.forEach(function (a) {
      ol.appendChild(el("li", {}, badge(a.result) + '<span class="run">' + esc(a.run) + "</span>" + esc(a.detail)));
    });
    if (dlg.showModal) dlg.showModal(); else dlg.setAttribute("open", "");
  }
  dlg.addEventListener("click", function (e) { if (e.target === dlg) dlg.close(); });

  render();

  // ---------- diagnose matrix
  var CLIENT = {
    "plain HTTP, python-urllib UA": "Plain HTTP request",
    "plain HTTP, desktop Chrome UA": "HTTP with Chrome user agent",
    "browser: baseline": "Default automated browser",
    "browser: clean": "Clean browser configuration",
    "browser: headed": "Visible browser window"
  };
  var diag = data.diagnose;
  var html = "<thead><tr><th>Client</th>" + diag.map(function (d) { return "<th>" + esc(d.site.replace(".com", "")) + "</th>"; }).join("") + "</tr></thead><tbody>";
  Object.keys(CLIENT).forEach(function (how) {
    html += "<tr><td>" + CLIENT[how] + "</td>";
    diag.forEach(function (d) {
      var r = d.rows.filter(function (x) { return x.how === how; })[0];
      var ok = r && r.status === 200 && r.verdict === "OK";
      var txt = !r ? "–" : r.status == null ? "error" : ok ? "200" : r.status + "";
      var cls = ok ? "CONFIRMED" : "BLOCKED";
      var label = ok ? "loaded" : r && r.status == null ? "" : "blocked";
      html += "<td>" + (r ? '<span class="badge b-' + cls + '"><i aria-hidden="true">' + (ok ? "✓" : "⊘") + "</i>" + txt + " " + label + "</span>" : "–") + "</td>";
    });
    html += "</tr>";
  });
  document.getElementById("diag").innerHTML = html + "</tbody>";
})();
