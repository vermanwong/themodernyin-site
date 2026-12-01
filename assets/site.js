(function () {
  var SUBSTACK = "https://themodernyin.substack.com";

  // 1. Latest essays, from assets/essays.json (refreshed daily by a GitHub Action)
  var list = document.getElementById("essay-list");
  if (list) {
    fetch("assets/essays.json", { cache: "no-cache" })
      .then(function (r) { return r.ok ? r.json() : []; })
      .then(function (items) {
        if (!items || !items.length) return;
        list.innerHTML = "";
        items.slice(0, 3).forEach(function (it) {
          var a = document.createElement("a");
          a.className = "essay";
          a.href = it.link;
          var d = document.createElement("div");
          d.className = "k";
          d.textContent = it.date;
          var h = document.createElement("h3");
          h.textContent = it.title;
          var p = document.createElement("p");
          p.textContent = it.summary || "";
          a.appendChild(d); a.appendChild(h); a.appendChild(p);
          list.appendChild(a);
        });
      })
      .catch(function () {});
  }

  // 2. Exit-intent subscribe prompt: desktop only, at most once every 30 days
  var KEY = "tmy_sub_prompt";
  var DAYS = 30;
  function seenRecently() {
    try {
      var t = Number(localStorage.getItem(KEY) || 0);
      return Date.now() - t < DAYS * 864e5;
    } catch (e) { return false; }
  }
  function markSeen() {
    try { localStorage.setItem(KEY, String(Date.now())); } catch (e) {}
  }
  var desktop = window.matchMedia && window.matchMedia("(hover: hover) and (pointer: fine) and (min-width: 821px)").matches;
  if (!desktop || seenRecently()) return;

  var armed = false, shown = false;
  setTimeout(function () { armed = true; }, 8000); // don't fire on a quick bounce

  function show() {
    if (shown) return;
    shown = true; markSeen();
    var wrap = document.createElement("div");
    wrap.className = "modal";
    wrap.setAttribute("role", "dialog");
    wrap.setAttribute("aria-modal", "true");
    wrap.setAttribute("aria-labelledby", "modal-title");
    wrap.innerHTML =
      '<div class="modal-box">' +
      '<button class="modal-x" aria-label="Close">&times;</button>' +
      '<div class="k">The essays</div>' +
      '<h2 id="modal-title">Before you go<span class="dot">.</span></h2>' +
      '<p>One essay every two weeks on perimenopause and menopause, Western science and TCM side by side. Free, on Substack.</p>' +
      '<iframe src="' + SUBSTACK + '/embed" title="Subscribe to The Modern Yin" frameborder="0" scrolling="no"></iframe>' +
      '<p class="small" style="margin-top:8px">Or <a href="' + SUBSTACK + '/subscribe">subscribe on Substack</a>.</p>' +
      '</div>';
    document.body.appendChild(wrap);
    function close() { wrap.remove(); document.removeEventListener("keydown", onKey); }
    function onKey(e) { if (e.key === "Escape") close(); }
    wrap.querySelector(".modal-x").addEventListener("click", close);
    wrap.addEventListener("click", function (e) { if (e.target === wrap) close(); });
    document.addEventListener("keydown", onKey);
    wrap.querySelector(".modal-x").focus();
  }

  document.addEventListener("mouseout", function (e) {
    if (!armed || e.relatedTarget || e.clientY > 10) return;
    show();
  });
  // Anyone who already clicked a Subscribe link isn't prompted again
  document.querySelectorAll("[data-subscribe]").forEach(function (a) {
    a.addEventListener("click", markSeen);
  });
})();
