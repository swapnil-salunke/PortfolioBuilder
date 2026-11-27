(function () {
  var root = document.documentElement, btn = document.getElementById("theme");
  function cur() { var t = root.getAttribute("data-theme"); return t || (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light"); }
  btn.addEventListener("click", function () { root.setAttribute("data-theme", cur() === "dark" ? "light" : "dark"); });
})();
(function () {
  var root = document.documentElement;
  var still = matchMedia("(prefers-reduced-motion: reduce)").matches || root.dataset.motion === "none";
  var $ = function (q, el) { return Array.prototype.slice.call((el || document).querySelectorAll(q)); };
  var clamp = function (v) { return Math.max(0, Math.min(1, v)); };
  var animate = !still && "IntersectionObserver" in window;
  if (animate) root.classList.add("js");

  function once(el, fn, threshold) {
    var io = new IntersectionObserver(function (es) {
      if (es[0].isIntersecting) { io.disconnect(); fn(el); }
    }, { threshold: threshold || 0.15 });
    io.observe(el);
  }

  if (animate) {
    /* headline: one word at a time */
    var n = 0;
    (function split(node) {
      Array.prototype.slice.call(node.childNodes).forEach(function (c) {
        if (c.nodeType !== 3) return split(c);
        var f = document.createDocumentFragment();
        c.textContent.split(/(\s+)/).forEach(function (part) {
          if (!part) return;
          if (/^\s+$/.test(part)) return f.appendChild(document.createTextNode(part));
          var w = document.createElement("span");
          w.className = "w"; w.textContent = part; w.style.setProperty("--i", n++);
          f.appendChild(w);
        });
        node.replaceChild(f, c);
      });
    })(document.querySelector("h1"));

    /* sections fade up as they arrive */
    $(".half, .sec > div > .eyebrow, .sec > div > h2, .sec > div > .sub, .principle, .pillar, .level, .workcard, .workrow, .quote, .shot, .prose, .job, .ai, footer > div").forEach(function (el) {
      el.classList.add("rv");
      el.style.setProperty("--d", (Array.prototype.indexOf.call(el.parentNode.children, el) % 3) * 90 + "ms");
      once(el, function () { el.classList.add("in"); }, 0.1);
    });

    /* numbers count up, ending on the exact original text */
    $(".num b").forEach(function (el) {
      var final = el.textContent;
      once(el, function () {
        var t0 = null;
        requestAnimationFrame(function step(t) {
          t0 = t0 === null ? t : t0;
          var k = clamp((t - t0) / 1100), e = 1 - Math.pow(1 - k, 3);
          el.textContent = k === 1 ? final : final.replace(/\d+(\.\d+)?/g, function (m, d) { return (m * e).toFixed(d ? 1 : 0); });
          if (k < 1) requestAnimationFrame(step);
        });
      }, 0.6);
    });

    $(".steps").forEach(function (el) {
      once(el, function () { $("li", el).forEach(function (li, i) { setTimeout(function () { li.classList.add("lit"); }, i * 420); }); }, 0.4);
    });
  }

  /* rotating "now learning", stem build-up and cursor glow */
  if (animate) {
    var rot = document.getElementById("rot"), topics = rot ? JSON.parse(rot.dataset.topics) : [], at = 0;
    if (topics.length > 1) setInterval(function () { rot.classList.add("out"); setTimeout(function () { at = (at + 1) % topics.length; rot.textContent = topics[at]; rot.classList.remove("out"); }, 260); }, 2200);
    $(".stem").forEach(function (stem) {
      once(stem, function (el) { $("li", el).forEach(function (li, i) { li.style.transitionDelay = i * 70 + "ms"; }); el.classList.add("go"); }, 0.15);
    });
    $(".area, .sources li").forEach(function (el, i) { el.classList.add("rv"); el.style.setProperty("--d", (i % 5) * 90 + "ms"); once(el, function () { el.classList.add("in"); }, 0.1); });
  }
  $(".glow, .half").forEach(function (el) {
    el.addEventListener("pointermove", function (e) { var r = el.getBoundingClientRect(); el.style.setProperty("--x", e.clientX - r.left + "px"); el.style.setProperty("--y", e.clientY - r.top + "px"); });
  });

  /* sideways project showcase (optional; slides only with two or more projects) */
  var show = document.querySelector(".showcase"), pin, track, count, fill, panels = [], dots = [], last = 0, step = 0;
  function pad(v) { return (v < 10 ? "0" : "") + v; }
  var wide = matchMedia("(min-width: 961px) and (min-height: 640px)");
  function top() { return show.getBoundingClientRect().top + scrollY - (parseFloat(getComputedStyle(pin).top) || 0); }
  function go(i) { scrollTo({ top: top() + i * step, behavior: still ? "auto" : "smooth" }); }
  if (show) {
    pin = show.querySelector(".pin"); track = show.querySelector(".track");
    var ui = show.querySelector(".rail-ui");
    count = ui.querySelector(".count"); fill = ui.querySelector(".line i");
    panels = $(".panel", show); last = panels.length - 1;
    dots = panels.map(function (p, i) {
      var b = document.createElement("button");
      b.type = "button"; b.textContent = pad(i + 1);
      b.setAttribute("aria-label", "Show " + p.querySelector("h3").textContent);
      b.addEventListener("click", function () { go(i); });
      ui.appendChild(b); return b;
    });
    /* keyboard users: bring the focused panel into view */
    track.addEventListener("focusin", function (e) {
      if (!show.classList.contains("pinned") || !e.target.matches(":focus-visible")) return;
      pin.scrollLeft = 0; show.querySelector(".viewport").scrollLeft = 0;
      go(panels.indexOf(e.target.closest(".panel")));
    });
  }
  function layout() {
    if (show) {
      var on = !still && wide.matches && last > 0;
      show.classList.toggle("pinned", on);
      show.style.height = ""; track.style.transform = "";
      if (on) {
        /* fall back to the stacked list if a panel cannot fit on screen */
        if (Math.max.apply(null, panels.map(function (p) { return p.scrollHeight; })) + 56 > pin.clientHeight) show.classList.remove("pinned");
        else { step = Math.round(innerHeight * 0.75); show.style.height = pin.offsetHeight + step * last + "px"; }
      }
    }
    onScroll();
  }

  var bar = document.querySelector(".progress"), timelines = $(".timeline");
  var links = $("nav a"), targets = links.map(function (a) { return document.querySelector(a.getAttribute("href")); });
  function onScroll() {
    var max = root.scrollHeight - innerHeight;
    bar.style.transform = "scaleX(" + clamp(max > 0 ? scrollY / max : 0) + ")";
    var cur = -1;
    targets.forEach(function (t, i) { if (t.getBoundingClientRect().top < innerHeight * 0.4) cur = i; });
    if (max > 0 && scrollY >= max - 2) cur = links.length - 1;
    links.forEach(function (a, i) { a.classList.toggle("on", i === cur); });
    if (animate) timelines.forEach(function (t) { t.style.setProperty("--drawn", clamp((innerHeight * 0.9 - t.getBoundingClientRect().top) / (innerHeight * 0.55))); });
    if (show && show.classList.contains("pinned")) {
      var k = clamp((scrollY - top()) / (step * last));
      track.style.transform = "translate3d(" + (-k * last * (track.clientWidth + 20)) + "px,0,0)";
      fill.style.transform = "scaleX(" + k + ")";
      var at = Math.round(k * last);
      count.textContent = pad(at + 1) + " / " + pad(last + 1);
      dots.forEach(function (d, i) { d.setAttribute("aria-current", i === at); });
    }
  }
  addEventListener("scroll", onScroll, { passive: true });
  addEventListener("resize", layout);
  layout();
  if (document.fonts) document.fonts.ready.then(layout);

  /* hero art: one of several motifs, drawn in the person's two colours */
  var cv = document.getElementById("art");
  if (!cv) return;
  var ctx = cv.getContext("2d"), kind = cv.dataset.art, pace = root.dataset.motion === "calm" ? 0.4 : 1;
  var seen = true, tx = 0, ty = 0, mx = 0, my = 0, raf = 0, colors, W = 0, H = 0, TAU = 6.2832;
  var N = 90, pts = [], edges = [], dust = [];
  for (var i = 0; i < N; i++) {
    var y = 1 - 2 * (i + 0.5) / N, r = Math.sqrt(1 - y * y), a = i * 2.39996;
    pts.push([Math.cos(a) * r, y, Math.sin(a) * r]);
    dust.push([(i * 0.61803) % 1, (i * 0.41421) % 1, a]);
  }
  for (var u = 0; u < N; u++) for (var v = u + 1; v < N; v++) {
    var dx = pts[u][0] - pts[v][0], dy = pts[u][1] - pts[v][1], dz = pts[u][2] - pts[v][2];
    if (dx * dx + dy * dy + dz * dz < 0.2) edges.push([u, v]);
  }
  function paint() {
    var cs = getComputedStyle(root);
    colors = ["--product", "--c3", "--c4", "--c5", "--team"].map(function (v) { return cs.getPropertyValue(v).trim(); });
  }
  function dot(x, y, r, color, alpha) { ctx.globalAlpha = alpha; ctx.fillStyle = color; ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.fill(); }
  function line(a, b, color, alpha) { ctx.globalAlpha = alpha; ctx.strokeStyle = color; ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.stroke(); }
  function ellipse(x, y, rx, ry, tilt, color, alpha) { ctx.globalAlpha = alpha; ctx.strokeStyle = color; ctx.beginPath(); ctx.ellipse(x, y, rx, ry, tilt, 0, TAU); ctx.stroke(); }
  function onEllipse(x, y, rx, ry, tilt, angle) {
    var ex = Math.cos(angle) * rx, ey = Math.sin(angle) * ry;
    return [x + ex * Math.cos(tilt) - ey * Math.sin(tilt), y + ex * Math.sin(tilt) + ey * Math.cos(tilt)];
  }
  var art = {
    globe: function (t) {
      var size = Math.min(W, H), cx = W / 2, cy = H / 2, R = size * 0.455;
      var ay = t * 0.00022 + mx * 0.9, ax = 0.35 + my * 0.4;
      var q = pts.map(function (p) {
        var x = p[0] * Math.cos(ay) + p[2] * Math.sin(ay), z = p[2] * Math.cos(ay) - p[0] * Math.sin(ay);
        var y2 = p[1] * Math.cos(ax) - z * Math.sin(ax), z2 = p[1] * Math.sin(ax) + z * Math.cos(ax), s = 1 + z2 * 0.18;
        return [cx + x * R * s, cy + y2 * R * s, (z2 + 1) / 2];
      });
      edges.forEach(function (e) { line(q[e[0]], q[e[1]], colors[Math.floor(e[0] * 5 / N)], 0.1 + 0.34 * (q[e[0]][2] + q[e[1]][2]) / 2); });
      q.forEach(function (P, i) { dot(P[0], P[1], (i % 11 ? 1.4 : 4) * (0.6 + P[2] * 0.6), colors[Math.floor(i * 5 / N)], 0.2 + 0.55 * P[2]); });
    },
    orbit: function (t) {  /* the globe plus glowing spheres on two tilted paths */
      art.globe(t);
      var size = Math.min(W, H);
      [[0.2, 0.455, 0.13, -0.13, 0.00042, 4], [0.27, 0.37, 0.09, 0.12, -0.00058, 3]].forEach(function (o, k) {
        var x = W / 2, y = H / 2 + size * o[0], rx = size * o[1], ry = size * o[2];
        ellipse(x, y, rx, ry, o[3], colors[k ? 4 : 0], 0.55);
        for (var i = 0; i < o[5]; i++) {
          var angle = t * o[4] + i * TAU / o[5] + k, p = onEllipse(x, y, rx, ry, o[3], angle), color = colors[(i + k) % 2 ? 4 : 0];
          ctx.shadowColor = color; ctx.shadowBlur = 18;
          dot(p[0], p[1], size * (0.017 + 0.007 * Math.sin(angle)), color, 0.9); ctx.shadowBlur = 0;
        }
      });
    },
    rings: function (t) {
      var size = Math.min(W, H);
      for (var k = 0; k < 6; k++) {
        var rx = size * (0.27 + k * 0.042), ry = rx * (0.72 + 0.2 * Math.sin(t * 0.0003 + k)), tilt = t * 0.00006 * (k % 2 ? 1 : -1) + k * 0.5 + mx, color = colors[k % 5];
        ellipse(W / 2, H / 2, rx, ry, tilt, color, 0.4);
        var p = onEllipse(W / 2, H / 2, rx, ry, tilt, t * 0.0004 * (1 + k % 3) + k);
        dot(p[0], p[1], 3.5, color, 0.95);
      }
    },
    waves: function (t) {
      for (var k = 0; k < 7; k++) {
        ctx.globalAlpha = 0.22 + 0.07 * k; ctx.strokeStyle = colors[k % 5]; ctx.beginPath();
        for (var x = 0; x <= W; x += 6) {
          var fade = Math.sin(Math.PI * x / W);
          var y = H / 2 + Math.sin(x * 0.012 + t * 0.0009 + k * 0.55) * H * 0.22 * fade + Math.sin(x * 0.027 - t * 0.0006 + k) * H * 0.08 * fade + (k - 3) * 6 + my * 14;
          if (x) ctx.lineTo(x, y); else ctx.moveTo(x, y);
        }
        ctx.stroke();
      }
    },
    particles: function (t) {
      var q = dust.slice(0, 54).map(function (d) {
        return [(d[0] * W + Math.sin(t * 0.0002 + d[2]) * 26 + mx * 20 + W) % W, (d[1] * H + Math.cos(t * 0.00025 + d[2]) * 26 + my * 20 + H) % H];
      });
      q.forEach(function (A, i) {
        for (var j = i + 1; j < q.length; j++) { var d = Math.hypot(A[0] - q[j][0], A[1] - q[j][1]); if (d < 80) line(A, q[j], colors[i % 5], 0.45 * (1 - d / 80)); }
        dot(A[0], A[1], i % 9 ? 2 : 4.5, colors[i % 5], 0.75);
      });
    }
  };
  function draw(t) {
    var dpr = Math.min(devicePixelRatio || 1, 2);
    W = cv.clientWidth; H = cv.clientHeight;
    if (cv.width !== Math.round(W * dpr) || cv.height !== Math.round(H * dpr)) { cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr); }
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, W, H); ctx.lineWidth = 1.1;
    mx += (tx - mx) * 0.05; my += (ty - my) * 0.05;
    art[kind](t * pace);
    ctx.globalAlpha = 1;
  }
  function loop(t) { draw(t); raf = seen ? requestAnimationFrame(loop) : 0; }
  function redraw() { paint(); if (still) draw(0); }
  redraw();
  if (!still) {
    addEventListener("pointermove", function (e) { tx = e.clientX / innerWidth - 0.5; ty = e.clientY / innerHeight - 0.5; }, { passive: true });
    if ("IntersectionObserver" in window) new IntersectionObserver(function (es) {
      seen = es[0].isIntersecting; if (seen && !raf) raf = requestAnimationFrame(loop);
    }).observe(cv);
    else raf = requestAnimationFrame(loop);
  } else addEventListener("resize", redraw);
  new MutationObserver(redraw).observe(root, { attributes: true, attributeFilter: ["data-theme"] });
  matchMedia("(prefers-color-scheme: dark)").addEventListener("change", redraw);
})();
