// APA Construction static site helpers. The site still works without this file.
(function () {
  // 1) Hero photo strips: CSS pauses them on hover and keyboard focus; on touch screens a tap toggles pause.
  document.querySelectorAll(".apa-strips").forEach(function (wrap) {
    wrap.addEventListener("pointerup", function (e) {
      if (e.pointerType === "touch" || e.pointerType === "pen") wrap.classList.toggle("is-paused");
    });
  });

  // 1a) Header: shrink and float once the page has scrolled a little.
  var header = document.getElementById("_header-14-10");
  if (header) {
    var onScroll = function () { header.classList.toggle("apa-scrolled", window.scrollY > 24); };
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
  }

  // 1b) Article "On this page": mark the section the reader is in.
  var toc = document.querySelector(".apa-toc");
  if (toc && "IntersectionObserver" in window) {
    var links = {};
    toc.querySelectorAll('a[href^="#"]').forEach(function (a) { links[decodeURIComponent(a.getAttribute("href").slice(1))] = a; });
    var heads = [].filter.call(document.querySelectorAll(".apa-article h2[id]"), function (h) { return links[h.id]; });
    var setCurrent = function (id) {
      Object.keys(links).forEach(function (k) {
        var on = k === id;
        links[k].classList.toggle("is-current", on);
        if (on) links[k].setAttribute("aria-current", "location"); else links[k].removeAttribute("aria-current");
      });
    };
    var pick = function () {
      var current = null;
      heads.forEach(function (h) { if (h.getBoundingClientRect().top < 130) current = h.id; });
      setCurrent(current || (heads[0] && heads[0].id));
    };
    var io = new IntersectionObserver(pick, { rootMargin: "-110px 0px -55% 0px", threshold: [0, 1] });
    heads.forEach(function (h) { io.observe(h); });
    window.addEventListener("scroll", function () { window.requestAnimationFrame(pick); }, { passive: true });
    pick();
  }

  // 1c) Review lists that turn into a swipe slider on phones: make them reachable by keyboard and say how to use them.
  document.querySelectorAll('.apa-svc-quotes, .bx-dynamic-list').forEach(function (list) {
    if (!list.querySelector('[data-id="div_block-16-213"], [data-id="div_block-88-17"], .apa-svc-quote')) return;
    list.setAttribute("tabindex", "0");
    list.setAttribute("role", "region");
    list.setAttribute("aria-label", "Client reviews");
    var hint = document.createElement("p");
    hint.className = "apa-swipe-hint";
    hint.textContent = "Swipe for more reviews";
    list.parentNode.insertBefore(hint, list.nextSibling);
  });

  // 2) Sliders (home services, reviews): native sideways scrolling that snaps to each card, with
  //    arrows and dots. Cards per view, arrows and dots per screen width come from data attributes,
  //    e.g. data-n="1 768:2 992:3 1120:4" (1 card, 2 from 768px wide, ...). Class names match the
  //    old Owl Carousel markup, so the existing styles still apply.
  function byWidth(spec) {
    var v = null;
    String(spec || "").trim().split(/\s+/).forEach(function (part) {
      var kv = part.split(":");
      if (kv.length === 1) v = +kv[0]; else if (window.innerWidth >= +kv[0]) v = +kv[1];
    });
    return v;
  }
  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  document.querySelectorAll(".owl-carousel[data-n]").forEach(function (c) {
    var items = [].slice.call(c.children);
    var outer = document.createElement("div"), stage = document.createElement("div");
    outer.className = "owl-stage-outer";
    stage.className = "owl-stage";
    items.forEach(function (it) {
      var cell = document.createElement("div");
      cell.className = "owl-item";
      cell.appendChild(it);
      stage.appendChild(cell);
    });
    outer.appendChild(stage);
    var nav = document.createElement("div"), dots = document.createElement("div");
    nav.className = "owl-nav";
    nav.innerHTML = '<button type="button" class="owl-prev" aria-label="Previous"><span aria-hidden="true">&#8249;</span></button>'
      + '<button type="button" class="owl-next" aria-label="Next"><span aria-hidden="true">&#8250;</span></button>';
    dots.className = "owl-dots";
    c.appendChild(outer);
    c.appendChild(nav);
    c.appendChild(dots);
    c.classList.add("owl-loaded");
    var cells = stage.children, prev = nav.firstChild, next = nav.lastChild, perView = 1;

    function step() { return cells.length > 1 ? cells[1].offsetLeft - cells[0].offsetLeft : outer.clientWidth; }
    function current() { return Math.round(outer.scrollLeft / (step() || 1)); }
    function go(i) { outer.scrollTo({ left: i * step(), behavior: reduceMotion ? "auto" : "smooth" }); }
    function update() {
      var i = current(), pages = Math.max(1, cells.length - perView + 1);
      [].forEach.call(cells, function (cell, k) { cell.classList.toggle("active", k >= i && k < i + perView); });
      [].forEach.call(dots.children, function (d, k) {
        d.classList.toggle("active", k === i);
        if (k === i) d.setAttribute("aria-current", "true"); else d.removeAttribute("aria-current");
      });
      prev.classList.toggle("disabled", i <= 0);
      next.classList.toggle("disabled", i >= pages - 1);
    }
    function layout() {
      perView = byWidth(c.getAttribute("data-n")) || 1;
      c.style.setProperty("--n", perView);
      var pages = Math.max(1, cells.length - perView + 1);
      nav.classList.toggle("disabled", !byWidth(c.getAttribute("data-nav") || "1") || pages < 2);
      dots.classList.toggle("disabled", !byWidth(c.getAttribute("data-dots") || "1") || pages < 2);
      if (dots.children.length !== pages) {
        dots.innerHTML = "";
        for (var k = 0; k < pages; k++) {
          var d = document.createElement("button");
          d.type = "button";
          d.className = "owl-dot";
          d.setAttribute("aria-label", "Go to slide " + (k + 1));
          d.appendChild(document.createElement("span"));
          dots.appendChild(d);
        }
      }
      update();
    }
    prev.addEventListener("click", function () { go(current() - 1); });
    next.addEventListener("click", function () { go(current() + 1); });
    dots.addEventListener("click", function (e) {
      var d = e.target.closest(".owl-dot");
      if (d) go([].indexOf.call(dots.children, d));
    });
    var ticking = false;
    outer.addEventListener("scroll", function () {
      if (ticking) return;
      ticking = true;
      window.requestAnimationFrame(function () { ticking = false; update(); });
    }, { passive: true });
    window.addEventListener("resize", layout);
    layout();
  });

  // 2a) Home hero: type the words in "Build Your Dream ...", one after another; the last one stays.
  document.querySelectorAll(".typed-me").forEach(function (el) {
    var words = [], k = 0, d = el.dataset;
    while (d["string" + k] !== undefined) words.push(d["string" + k++]);
    if (!words.length) return;
    var cursor = document.createElement("span");
    cursor.className = "typed-cursor";
    cursor.setAttribute("aria-hidden", "true");
    cursor.textContent = "|";
    el.parentNode.insertBefore(cursor, el.nextSibling);
    if (reduceMotion) { el.textContent = words[words.length - 1]; return; }
    var typeMs = +d.typeSpeed || 50, backMs = +d.backSpeed || 50, holdMs = +d.backDelay || 2000;
    var w = 0, n = 0, deleting = false;
    (function tick() {
      var word = words[w];
      if (!deleting) {
        el.textContent = word.slice(0, ++n);
        if (n < word.length) return setTimeout(tick, typeMs);
        if (w === words.length - 1) return;           // the last word stays
        deleting = true;
        return setTimeout(tick, holdMs);
      }
      el.textContent = word.slice(0, --n);
      if (n > 0) return setTimeout(tick, backMs);
      deleting = false;
      w++;
      setTimeout(tick, typeMs);
    })();
  });

  // 2b) Header "Services" menu: opens on hover (CSS) or click/tap, closes on a click outside or Escape.
  document.querySelectorAll(".nav-item.dropdown > .dropdown-toggle").forEach(function (toggle) {
    var menu = toggle.nextElementSibling;
    if (!menu) return;
    function set(open) {
      menu.classList.toggle("show", open);
      menu.classList.toggle("active", open);
      toggle.classList.toggle("show", open);
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
      if (open) menu.setAttribute("data-bs-popper", "none");
    }
    toggle.addEventListener("click", function (e) {
      e.preventDefault();
      set(!menu.classList.contains("show"));
    });
    document.addEventListener("click", function (e) {
      if (menu.classList.contains("show") && !toggle.parentNode.contains(e.target)) set(false);
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && menu.classList.contains("show")) { set(false); toggle.focus(); }
    });
  });

  // 2c) Testimonials page: cards in columns that fill the shortest column first (no gaps under short cards).
  (function () {
    var grid = document.getElementById("testimonials-loop");
    if (!grid) return;
    var cards = grid.querySelectorAll(".testimonials-loop-item");
    function place() {
      grid.style.position = "relative";
      if (window.innerWidth < 768) {
        grid.style.height = "";
        cards.forEach(function (c) { c.style.position = c.style.left = c.style.top = ""; });
        return;
      }
      var first = getComputedStyle(cards[0]);
      var colW = cards[0].offsetWidth + parseFloat(first.marginLeft) + parseFloat(first.marginRight) || 1;
      var cols = Math.max(1, Math.round(grid.clientWidth / colW));
      var heights = [];
      for (var i = 0; i < cols; i++) heights.push(0);
      cards.forEach(function (c) {
        var col = heights.indexOf(Math.min.apply(null, heights));
        var cs = getComputedStyle(c);
        c.style.position = "absolute";
        c.style.left = col * colW + "px";
        c.style.top = heights[col] + "px";
        heights[col] += c.offsetHeight + parseFloat(cs.marginTop) + parseFloat(cs.marginBottom);
      });
      grid.style.height = Math.max.apply(null, heights) + "px";
    }
    place();
    window.addEventListener("resize", place);
    window.addEventListener("load", place);
  })();

  // 3) "Next steps" WhatsApp form: builds a message and opens WhatsApp. No server, no popup.
  var WA = "601118767708";
  var waForm = document.getElementById("apa-contact");
  if (waForm) {
    var status = waForm.querySelector(".apa-wa-status");
    var say = function (text, isErr) { status.textContent = text; status.classList.toggle("is-error", !!isErr); };
    waForm.addEventListener("submit", function (e) {
      e.preventDefault();
      var v = function (n) { return waForm.elements[n].value.trim(); };
      var name = v("name"), phone = v("phone"), address = v("address"), msg = v("message");
      ["name", "phone"].forEach(function (n) { waForm.elements[n].setAttribute("aria-invalid", v(n) ? "false" : "true"); });
      if (!name || !phone) {
        say("Please add your " + (!name && !phone ? "name and phone number" : !name ? "name" : "phone number") + ".", true);
        waForm.elements[!name ? "name" : "phone"].focus();
        return;
      }
      var lines = ["Hi APA Construction, I'd like to request a site survey.", "Name: " + name, "Phone: " + phone];
      if (address) lines.push("Site address: " + address);
      if (msg) lines.push("Message: " + msg);
      var url = "https://wa.me/" + WA + "?text=" + encodeURIComponent(lines.join("\n"));
      var w = window.open(url, "_blank");
      if (w) { w.opener = null; say("WhatsApp is opening with your message. Press send there and we'll reply soon."); }
      else { window.location.href = url; }
    });
  }

  // 3a) Every "Request a site survey" / "Site survey" button goes to that form (it used to open a popup).
  document.addEventListener("click", function (e) {
    var b = e.target.closest(".btn-cta, [data-apa-go='contact']");
    if (!b) return;
    e.preventDefault();
    if (waForm) {
      var menuBtn = document.querySelector(".mobile-menu-toggle.active");
      if (menuBtn) menuBtn.click();
      var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      waForm.scrollIntoView({ behavior: reduce ? "auto" : "smooth", block: "center" });
      setTimeout(function () { waForm.elements.name.focus({ preventScroll: true }); }, reduce ? 0 : 450);
    } else {
      var home = document.querySelector("#link-95-10");
      window.location.href = (home ? home.href.replace(/[^/]*$/, "") : "/") + "contact-us/#apa-contact";
    }
  }, true);

  // 3b) Copyright year follows the calendar
  document.querySelectorAll(".apa-year").forEach(function (y) { y.textContent = new Date().getFullYear(); });

  // 9) Phone menu: open as a sheet under the header, lock page scroll, keep aria-expanded true to the state
  (function () {
    var btn = document.querySelector(".mobile-menu-toggle");
    var header = document.querySelector("[id^='_header']");
    var menu = document.querySelector(".mobile-menu");
    var bg = document.querySelector(".mobile-menu-background");
    if (!btn || !header || !menu) return;
    btn.addEventListener("click", function () {
      var open = !btn.classList.contains("active");
      document.documentElement.style.setProperty("--apa-menu-top", Math.round(header.getBoundingClientRect().bottom) + "px");
      btn.classList.toggle("active", open);
      if (bg) bg.classList.toggle("active", open);
      menu.style.display = open ? "block" : "";
      btn.setAttribute("aria-expanded", open ? "true" : "false");
      btn.setAttribute("aria-label", open ? "Close menu" : "Menu");
      document.documentElement.classList.toggle("apa-menu-open", open);
    });
  })();

  // 11b) Projects page filter: show only the projects for the chosen service
  var chips = document.querySelectorAll(".apa-proj-chip");
  if (chips.length) {
    var cards = document.querySelectorAll("#apa-proj-grid .apa-proj-card");
    var empty = document.querySelector(".apa-proj-empty");
    chips.forEach(function (chip) {
      chip.addEventListener("click", function () {
        var f = chip.getAttribute("data-filter"), shown = 0;
        chips.forEach(function (c) { c.setAttribute("aria-pressed", c === chip ? "true" : "false"); });
        cards.forEach(function (card) {
          var on = f === "*" || (" " + card.getAttribute("data-services") + " ").indexOf(" " + f + " ") >= 0;
          card.hidden = !on; if (on) shown++;
        });
        if (empty) empty.hidden = shown > 0;
      });
    });
  }

  // 11c) Project photos: "Show all N photos" reveals the rest of the gallery
  var more = document.querySelector(".apa-proj-more");
  if (more) more.addEventListener("click", function () {
    var g = document.getElementById("apa-proj-gallery");
    g.classList.add("is-open"); more.setAttribute("aria-expanded", "true"); more.parentNode.hidden = true;
    var first = g.querySelector(".apa-proj-photo-extra"); if (first) first.focus();
  });

  // 11d) Lightbox: every photo (and video) in the page's galleries, one after another.
  //      Arrow keys / Home / End move, Escape closes, swipe on phones, focus stays inside while open.
  (function () {
    var SEL = ".apa-proj-photo, .apa-svc-photo, .apa-gallery-cell a, .bx-gallery-item";
    var links = Array.prototype.slice.call(document.querySelectorAll(SEL));
    var vids = Array.prototype.slice.call(document.querySelectorAll(".apa-proj-video"));
    if (!links.length) return;
    var items = links.map(function (a) {
      var img = a.querySelector("img");
      if (a.getAttribute("data-video")) {
        return { type: "video", src: a.href, poster: a.getAttribute("data-poster"), thumb: a.getAttribute("data-poster"),
                 alt: a.getAttribute("data-caption") || "Video", w: +a.getAttribute("data-w"), h: +a.getAttribute("data-h") };
      }
      return { type: "img", src: a.href, thumb: img ? (img.currentSrc || img.src) : a.href,
               alt: (img && img.alt) || (a.getAttribute("aria-label") || "").replace(/^Open (full-size )?photo:?\s*/i, "") };
    });
    vids.forEach(function (fig) {
      var v = fig.querySelector("video"), src = fig.querySelector("source"), cap = fig.querySelector("figcaption");
      if (v && src) items.push({ type: "video", src: src.src, poster: v.poster, thumb: v.poster, alt: cap ? cap.textContent : "Video", w: v.width, h: v.height });
    });

    var CHEV = '<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path d="M15 5l-7 7 7 7" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>';
    var lb = document.createElement("div");
    lb.className = "apa-lb"; lb.hidden = true;
    lb.setAttribute("role", "dialog"); lb.setAttribute("aria-modal", "true"); lb.setAttribute("aria-label", "Photo viewer");
    lb.innerHTML =
      '<div class="apa-lb-top"><p class="apa-lb-count" aria-live="polite"></p>' +
      '<button type="button" class="apa-lb-btn apa-lb-close" aria-label="Close photo viewer"><svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg></button></div>' +
      '<div class="apa-lb-stage"><button type="button" class="apa-lb-btn apa-lb-prev" aria-label="Previous photo">' + CHEV + '</button>' +
      '<figure class="apa-lb-figure"><div class="apa-lb-media"></div><figcaption class="apa-lb-cap"></figcaption></figure>' +
      '<button type="button" class="apa-lb-btn apa-lb-next" aria-label="Next photo">' + CHEV + '</button></div>' +
      '<div class="apa-lb-thumbs" role="group" aria-label="All photos"></div>';
    document.body.appendChild(lb);
    var media = lb.querySelector(".apa-lb-media"), cap = lb.querySelector(".apa-lb-cap"), count = lb.querySelector(".apa-lb-count");
    var thumbs = lb.querySelector(".apa-lb-thumbs"), btnPrev = lb.querySelector(".apa-lb-prev"), btnNext = lb.querySelector(".apa-lb-next");
    items.forEach(function (it, i) {
      var b = document.createElement("button");
      b.type = "button"; b.className = "apa-lb-thumb" + (it.type === "video" ? " is-video" : "");
      b.setAttribute("aria-label", (it.type === "video" ? "Video " : "Photo ") + (i + 1) + ": " + it.alt);
      b.innerHTML = '<img src="' + it.thumb + '" alt="" loading="lazy" decoding="async">';
      b.addEventListener("click", function () { show(i); });
      thumbs.appendChild(b);
    });
    var cur = -1, opener = null;

    function preload(i) { var it = items[i]; if (it && it.type === "img") { var im = new Image(); im.src = it.src; } }
    function show(i, autoplay) {
      i = (i + items.length) % items.length;
      var old = media.querySelector("video"); if (old) old.pause();
      cur = i; var it = items[i];
      media.innerHTML = "";
      if (it.type === "video") {
        var v = document.createElement("video");
        v.controls = true; v.playsInline = true; v.preload = "metadata"; v.poster = it.poster; v.src = it.src;
        if (it.w && it.h) { v.width = it.w; v.height = it.h; }
        media.appendChild(v);
        if (autoplay) { var pr = v.play(); if (pr && pr.catch) pr.catch(function () {}); }
      } else {
        var im = document.createElement("img");
        im.alt = it.alt; im.decoding = "async"; im.className = "is-loading";
        im.onload = function () { im.classList.remove("is-loading"); };
        im.src = it.src;
        media.appendChild(im);
      }
      cap.textContent = it.alt;
      count.textContent = (i + 1) + " / " + items.length;
      var many = items.length > 1;
      btnPrev.hidden = btnNext.hidden = !many; thumbs.hidden = !many;
      Array.prototype.forEach.call(thumbs.children, function (t, k) {
        if (k === i) { t.setAttribute("aria-current", "true"); t.scrollIntoView({ block: "nearest", inline: "center" }); }
        else t.removeAttribute("aria-current");
      });
      preload(i + 1); preload(i - 1);
    }
    function open(i, from) {
      opener = from || document.activeElement;
      lb.hidden = false; document.documentElement.classList.add("apa-lb-open");
      show(i, items[i].type === "video"); lb.querySelector(".apa-lb-close").focus();
    }
    function close() {
      var v = media.querySelector("video"); if (v) v.pause();
      lb.hidden = true; document.documentElement.classList.remove("apa-lb-open"); media.innerHTML = "";
      if (opener && opener.focus) opener.focus();
    }
    links.forEach(function (a, i) {
      a.addEventListener("click", function (e) {
        if (e.metaKey || e.ctrlKey || e.shiftKey || e.button > 0) return;   // let "open in new tab" work
        e.preventDefault(); open(i, a);
      });
    });
    btnPrev.addEventListener("click", function () { show(cur - 1); });
    btnNext.addEventListener("click", function () { show(cur + 1); });
    lb.querySelector(".apa-lb-close").addEventListener("click", close);
    lb.addEventListener("click", function (e) { if (e.target === lb || e.target.classList.contains("apa-lb-stage")) close(); });
    document.addEventListener("keydown", function (e) {
      if (lb.hidden) return;
      var inVideo = e.target && e.target.tagName === "VIDEO";
      if (e.key === "Escape") { e.preventDefault(); close(); }
      else if (e.key === "ArrowRight" && !inVideo) { e.preventDefault(); show(cur + 1); }
      else if (e.key === "ArrowLeft" && !inVideo) { e.preventDefault(); show(cur - 1); }
      else if (e.key === "Home") { e.preventDefault(); show(0); }
      else if (e.key === "End") { e.preventDefault(); show(items.length - 1); }
      else if (e.key === "Tab") {                       // keep focus inside the viewer
        var f = Array.prototype.filter.call(lb.querySelectorAll("button, video"), function (x) { return !x.hidden && x.offsetParent !== null; });
        if (!f.length) return;
        var first = f[0], last = f[f.length - 1];
        if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
        else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
      }
    });
    var x0 = null, y0 = null;
    media.addEventListener("touchstart", function (e) { if (e.touches.length === 1) { x0 = e.touches[0].clientX; y0 = e.touches[0].clientY; } }, { passive: true });
    media.addEventListener("touchend", function (e) {
      if (x0 === null) return;
      var dx = e.changedTouches[0].clientX - x0, dy = e.changedTouches[0].clientY - y0; x0 = null;
      if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy) * 1.5) show(cur + (dx < 0 ? 1 : -1));
      else if (dy > 90 && Math.abs(dy) > Math.abs(dx) * 1.5) close();   // swipe down to close
    }, { passive: true });
  })();

  // 12) Back to top: appears after scrolling down; smooth unless the visitor prefers less motion
  (function () {
    var b = document.createElement("button");
    b.type = "button"; b.className = "apa-top"; b.setAttribute("aria-label", "Back to top");
    b.innerHTML = '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 19V5M5 12l7-7 7 7"/></svg>';
    document.body.appendChild(b);
    var toggle = function () { b.classList.toggle("is-shown", window.scrollY > 700); };
    window.addEventListener("scroll", toggle, { passive: true }); toggle();
    b.addEventListener("click", function () {
      var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      window.scrollTo({ top: 0, behavior: reduce ? "auto" : "smooth" });
      var home = document.querySelector("#link-95-10");
      if (home) home.focus({ preventScroll: true });
    });
  })();
})();
