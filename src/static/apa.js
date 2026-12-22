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

  // 2) Carousel buttons need real names (Owl Carousel ships them as role="presentation").
  function fixOwl() {
    document.querySelectorAll(".owl-carousel").forEach(function (c) {
      var prev = c.querySelector(".owl-prev"), next = c.querySelector(".owl-next");
      [prev, next].forEach(function (b) { if (b) b.removeAttribute("role"); });
      if (prev) prev.setAttribute("aria-label", "Previous");
      if (next) next.setAttribute("aria-label", "Next");
      c.querySelectorAll(".owl-dot").forEach(function (d, i) { d.removeAttribute("role"); d.setAttribute("aria-label", "Go to slide " + (i + 1)); });
    });
  }
  window.addEventListener("load", function () { fixOwl(); setTimeout(fixOwl, 800); });
  // Owl rebuilds its buttons on refresh and resize: name them again each time
  if (window.jQuery) window.jQuery(document).on("initialized.owl.carousel refreshed.owl.carousel resized.owl.carousel", ".owl-carousel", function () { setTimeout(fixOwl, 0); });
  fixOwl();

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
    if (!btn || !header) return;
    btn.addEventListener("click", function () {
      document.documentElement.style.setProperty("--apa-menu-top", Math.round(header.getBoundingClientRect().bottom) + "px");
      // the original jQuery handler toggles .active right after this listener; read it on the next tick
      setTimeout(function () {
        var open = btn.classList.contains("active");
        btn.setAttribute("aria-expanded", open ? "true" : "false");
        btn.setAttribute("aria-label", open ? "Close menu" : "Menu");
        document.documentElement.classList.toggle("apa-menu-open", open);
      }, 0);
    });
  })();

  // 10) Project filter chips: show which one is on
  (function () {
    var group = document.querySelector(".filter-button-group");
    if (!group) return;
    var btns = group.querySelectorAll(".project-type-btn");
    group.setAttribute("aria-label", "Filter projects");
    btns.forEach(function (b, i) { b.setAttribute("type", "button"); b.setAttribute("aria-pressed", i === 0 ? "true" : "false"); });
    group.addEventListener("click", function (e) {
      var b = e.target.closest(".project-type-btn");
      if (!b) return;
      btns.forEach(function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); });
    });
  })();
  // 11) Sliders on touch screens: once a swipe is clearly sideways, stop the page from also
  //     scrolling up/down (iPhone moved the cards up a little while sliding)
  (function () {
    var sx = 0, sy = 0, lock = null;
    document.addEventListener("touchstart", function (e) {
      if (!e.target.closest(".owl-carousel")) { lock = null; return; }
      sx = e.touches[0].clientX; sy = e.touches[0].clientY; lock = undefined;
    }, { passive: true });
    document.addEventListener("touchmove", function (e) {
      if (lock === null) return;
      var dx = Math.abs(e.touches[0].clientX - sx), dy = Math.abs(e.touches[0].clientY - sy);
      if (lock === undefined && (dx > 6 || dy > 6)) lock = dx > dy;
      if (lock === true && e.cancelable) e.preventDefault();
    }, { passive: false });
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
