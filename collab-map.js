/* QoLRC collaboration map.
   Reads its data from <script type="application/json" class="collab-data"> inside each .collab element,
   which src/build.py writes from MAP_COUNTRIES, STUDIES and MAP_EXTRA in src/content.py.
   Needs d3-array and d3-geo (assets/js/vendor) and the map shapes in assets/data/world.json. */
(function () {
  'use strict';
  var esc = function (s) {
    return String(s).replace(/[&<>"']/g, function (m) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[m];
    });
  };
  var shapes = null;
  function loadShapes(url) {
    if (!shapes) shapes = fetch(url).then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); });
    return shapes;
  }
  // Countries that open the hover list upward, and to the left of the cursor
  var UP = ['NO', 'SE', 'FI'], LEFT = ['NO', 'SE', 'LT'];
  var EXT = { type: 'MultiPoint', coordinates: [[-8.5, 47], [31, 47], [-8.5, 71.3], [31, 71.3], [11, 46.5]] };

  function init(root) {
    var cfg = JSON.parse(root.querySelector('.collab-data').textContent);
    var C = cfg.countries, P = cfg.studies, T = cfg.text, compact = root.classList.contains('collab-compact');
    var fig = root.querySelector('.collab-map'), svgEl = fig.querySelector('svg'), tip = fig.querySelector('.collab-tip');
    var panel = root.querySelector('.collab-panel'), chips = root.querySelector('.collab-chips'), loading = fig.querySelector('.collab-loading');
    var byId = {}; Object.keys(C).forEach(function (k) { byId[C[k].id] = k; });
    var feats = [], country = null, proj = null, pt = null;
    var NS = 'http://www.w3.org/2000/svg';

    function active() {
      var s = new Set();
      if (proj !== null) { P[proj].c.forEach(function (x) { s.add(x); }); return s; }
      if (country) { s.add(country); P.forEach(function (p) { if (p.c.indexOf(country) > -1) p.c.forEach(function (x) { s.add(x); }); }); }
      return s;
    }
    function count(k) { return P.filter(function (p) { return p.c.indexOf(k) > -1; }).length; }
    function grad(id, stops, x1, y1, x2, y2) {
      return '<linearGradient id="' + id + '" gradientUnits="userSpaceOnUse" x1="' + x1 + '" y1="' + y1 + '" x2="' + x2 + '" y2="' + y2 + '">' +
        stops.map(function (s, i) { return '<stop offset="' + i + '" stop-color="' + s + '"/>'; }).join('') + '</linearGradient>';
    }
    var uid = Math.random().toString(36).slice(2, 7);

    function draw() {
      if (!feats.length) return;
      var W = fig.clientWidth, H = fig.clientHeight, small = W < 560, pad = small ? 10 : 18;
      var pm = d3.geoConicConformal().parallels([52, 66]).rotate([-13, 0]).fitExtent([[pad, pad], [W - pad, H - pad]], EXT).clipExtent([[0, 0], [W, H]]);
      var gm = d3.geoPath(pm);
      // Australia box: as large as fits below or to the right of Lithuania
      var lt = feats.find(function (f) { return f.id === C.LT.id; }), lb = gm.bounds(lt), la = pm([C.LT.ll[1], C.LT.ll[0]]);
      var ltB = Math.max(lb[1][1], la[1] + 22), ltR = Math.max(lb[1][0], la[0] + 40);
      var cap = Math.min(260, W * (small ? 0.42 : 0.34)), below = (H - pad - ltB - 14) / 0.82, right = W - pad - ltR - 14;
      var iw = Math.round(Math.max(110, Math.min(cap, Math.max(below, right)))), ih = Math.round(iw * 0.82), ix = W - iw - pad, iy = H - ih - pad;
      var au = feats.find(function (f) { return f.id === C.AU.id; });
      var pa = d3.geoMercator().fitExtent([[ix + 14, iy + 26], [ix + iw - 14, iy + ih - 12]], au), ga = d3.geoPath(pa);
      pt = function (k) { return k === 'AU' ? pa([C.AU.ll[1], C.AU.ll[0]]) : pm([C[k].ll[1], C[k].ll[0]]); };
      var base = ['#c6ddef', '#2a6a9c'], part = ['#7fb0d6', '#0d4c7a'], on = ['#3f86bd', '#073657'];
      var g = function (n) { return n + uid; };
      var land = feats.map(function (f) {
        if (f.id === C.AU.id) return '';
        var k = byId[f.id], d = gm(f);
        if (!d) return '';
        return '<path d="' + d + '" class="c' + (k ? ' part' : '') + '"' + (k ? ' data-k="' + k + '" tabindex="0" role="button" aria-label="' + esc(C[k].n) + '"' : '') + '/>';
      }).join('');
      svgEl.setAttribute('viewBox', '0 0 ' + W + ' ' + H);
      svgEl.innerHTML = '<defs>' + grad(g('gb'), base, 0, H, W, 0) + grad(g('gp'), part, 0, H, W, 0) + grad(g('go'), on, 0, H, W, 0) +
        grad(g('ab'), base, ix, iy + ih, ix + iw, iy) + grad(g('ap'), part, ix, iy + ih, ix + iw, iy) + grad(g('ao'), on, ix, iy + ih, ix + iw, iy) + '</defs>' +
        '<rect class="sea" width="' + W + '" height="' + H + '"/>' +
        '<g class="land" style="--gb:url(#' + g('gb') + ');--gp:url(#' + g('gp') + ');--go:url(#' + g('go') + ')">' + land + '</g>' +
        '<g class="inset" style="--gb:url(#' + g('ab') + ');--gp:url(#' + g('ap') + ');--go:url(#' + g('ao') + ')"><rect x="' + ix + '" y="' + iy + '" width="' + iw + '" height="' + ih + '" rx="8"/>' +
        '<text x="' + (ix + 12) + '" y="' + (iy + 18) + '" class="itl">' + esc(C.AU.n) + '</text>' +
        '<path d="' + ga(au) + '" class="c part" data-k="AU" tabindex="0" role="button" aria-label="' + esc(C.AU.n) + '"/></g>' +
        '<g class="arcs"></g><g class="marks"></g>';
      update();
    }

    function sn(p) { return p.s; }
    function update() {
      if (!pt) return;
      var on = active();
      svgEl.querySelectorAll('path.part').forEach(function (el) {
        var k = el.getAttribute('data-k');
        el.classList.toggle('on', on.has(k));
        el.classList.toggle('dim', on.size > 0 && !on.has(k));
      });
      var ps = proj !== null ? [P[proj]] : country ? P.filter(function (p) { return p.c.indexOf(country) > -1; }) : [];
      var from = country || 'DK', seen = {}, arcs = [];
      ps.forEach(function (p) {
        var o = p.c.indexOf(from) > -1 ? from : p.c[0];
        p.c.forEach(function (x) { var key = [o, x].sort().join(); if (x !== o && !seen[key]) { seen[key] = 1; arcs.push([o, x]); } });
      });
      svgEl.querySelector('.arcs').innerHTML = arcs.map(function (a) {
        var A = pt(a[0]), B = pt(a[1]), len = Math.hypot(B[0] - A[0], B[1] - A[1]) || 1, off = Math.min(len * 0.22, 90);
        var nx = -(B[1] - A[1]) / len, ny = (B[0] - A[0]) / len;
        if (ny > 0) { nx = -nx; ny = -ny; }
        var cx = (A[0] + B[0]) / 2 + nx * off, cy = (A[1] + B[1]) / 2 + ny * off;
        return '<path class="arc" d="M' + A[0] + ',' + A[1] + 'Q' + cx + ',' + cy + ' ' + B[0] + ',' + B[1] + '"/>';
      }).join('');
      svgEl.querySelector('.marks').innerHTML = Object.keys(C).filter(function (k) { return !on.size || on.has(k); }).map(function (k) {
        var p = pt(k), x = p[0], y = p[1], dx = k === 'NO' ? -6 : k === 'SE' ? 6 : 0, ty = (k === 'EE' || k === 'LT') ? y + 17 : y - 9;
        return (k === 'DK' ? '<circle class="pulse" cx="' + x + '" cy="' + y + '" r="5"/>' : '') +
          '<circle class="dot' + (k === 'DK' ? ' home' : '') + '" cx="' + x + '" cy="' + y + '" r="' + (k === 'DK' ? 5 : 3.5) + '"/>' +
          (k === 'AU' ? '' : '<text class="lbl" x="' + (x + dx) + '" y="' + ty + '" text-anchor="middle">' + esc(k === 'DK' ? 'QoLRC' : C[k].n) + '</text>');
      }).join('');
      showPanel();
      if (chips) chips.querySelectorAll('button').forEach(function (b) {
        b.setAttribute('aria-pressed', b.getAttribute('data-i') === (proj === null ? '' : String(proj)) ? 'true' : 'false');
      });
    }

    function studyHTML(p, i) {
      return '<div class="collab-study' + (i === proj ? ' on' : '') + '"><button type="button" data-i="' + i + '">' + esc(p.t) + '</button>' +
        (p.r ? '<p>' + esc(p.r) + '</p>' : '') +
        '<p class="tags">' + p.c.map(function (x) { return '<span class="tag">' + esc(C[x].n) + '</span>'; }).join(' ') + '</p>' +
        (p.l ? '<p><a href="' + esc(p.l) + '">' + esc(p.ll) + '</a></p>' : '') + '</div>';
    }
    function showPanel() {
      if (!panel) return;
      if (proj !== null) {
        panel.innerHTML = '<p class="collab-kicker">' + esc(T.kicker_study) + '</p><h3>' + esc(P[proj].t) + '</h3>' + studyHTML(P[proj], proj);
      } else if (country) {
        var ps = [];
        P.forEach(function (p, i) { if (p.c.indexOf(country) > -1 && (country === 'DK' || p.c.length > 1)) ps.push([p, i]); });
        var n = count(country);
        panel.innerHTML = '<p class="collab-kicker">' + n + ' ' + esc(n === 1 ? T.study : T.studies) + (country === 'DK' ? ', ' + esc(T.home_base) : '') + '</p>' +
          '<h3>' + esc(C[country].n) + '</h3>' + ps.map(function (x) { return studyHTML(x[0], x[1]); }).join('');
      } else {
        var keys = Object.keys(C).filter(function (k) { return k !== 'DK' && count(k); });
        var intl = P.filter(function (p) { return p.c.length > 1; }).length;
        panel.innerHTML = '<p class="collab-kicker">QoLRC, Odense</p><h3>' + esc(T.summary.replace('{n}', keys.length).replace('{s}', intl)) + '</h3>' +
          '<p>' + esc(T.summary_text) + '</p><ul>' + keys.map(function (k) {
            var c = count(k); return '<li>' + esc(C[k].n) + ': ' + c + ' ' + esc(c === 1 ? T.study : T.studies) + '</li>';
          }).join('') + '</ul>';
      }
    }

    function showTip(k, e) {
      var ps = P.filter(function (p) { return p.c.indexOf(k) > -1; });
      tip.innerHTML = '<b>' + esc(C[k].n) + '</b><ul>' + ps.map(function (p) { return '<li>' + esc(sn(p)) + '</li>'; }).join('') + '</ul>';
      tip.classList.toggle('two', ps.length > 5);
      tip.querySelector('ul').style.gridTemplateRows = ps.length > 5 ? 'repeat(' + Math.ceil(ps.length / 2) + ',auto)' : '';
      tip.hidden = false;
      var r = fig.getBoundingClientRect(), cx = e.clientX - r.left, cy = e.clientY - r.top, tw = tip.offsetWidth, th = tip.offsetHeight;
      var up = UP.indexOf(k) > -1, left = LEFT.indexOf(k) > -1;
      var x = left ? cx - tw - 14 : cx + 14;
      if (x < 6) x = cx + 14;
      if (x + tw > r.width - 6) x = k === 'DK' ? Math.max(6, r.width - tw - 6) : cx - tw - 14;
      var y = up ? cy - th - 14 : cy + 14;
      if (up && y < 6) y = cy + 14;
      if (y + th > r.height - 6) y = (k === 'DK' || k === 'LT') ? Math.max(cy - 20, r.height - th - 6) : cy - th - 14;
      tip.style.transform = 'translate(' + Math.max(6, x) + 'px,' + Math.max(6, y) + 'px)';
    }

    if (panel) panel.addEventListener('click', function (e) {
      var b = e.target.closest('button[data-i]'); if (!b) return;
      var i = +b.getAttribute('data-i'); proj = proj === i ? null : i; update();
    });
    if (chips) {
      chips.innerHTML = '<button type="button" data-i="">' + esc(T.all) + '</button>' + P.map(function (p, i) {
        return p.c.length > 1 ? '<button type="button" data-i="' + i + '">' + esc(p.s) + '</button>' : '';
      }).join('');
      chips.addEventListener('click', function (e) {
        var b = e.target.closest('button'); if (!b) return;
        var v = b.getAttribute('data-i'); proj = v === '' ? null : +v; if (proj === null) country = null; update();
      });
    }
    svgEl.addEventListener('pointerover', function (e) {
      var t = e.target.closest('path.part');
      if (t && e.pointerType === 'mouse' && proj === null && country !== t.getAttribute('data-k')) { country = t.getAttribute('data-k'); update(); }
    });
    svgEl.addEventListener('pointermove', function (e) {
      if (e.pointerType !== 'mouse') return;
      var t = e.target.closest('path.part');
      if (t) showTip(t.getAttribute('data-k'), e); else tip.hidden = true;
    });
    svgEl.addEventListener('pointerleave', function () { tip.hidden = true; });
    svgEl.addEventListener('pointerup', function (e) {
      if (e.pointerType === 'mouse') return;
      var t = e.target.closest('path.part');
      if (t) showTip(t.getAttribute('data-k'), e); else tip.hidden = true;
    });
    svgEl.addEventListener('click', function (e) {
      var t = e.target.closest('path.part'); proj = null; country = t ? t.getAttribute('data-k') : null; update();
    });
    svgEl.addEventListener('focusin', function (e) {
      var t = e.target.closest('path.part'); if (t) { proj = null; country = t.getAttribute('data-k'); update(); }
    });
    svgEl.addEventListener('focusout', function () { tip.hidden = true; });
    svgEl.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') { proj = null; country = null; update(); }
      if (e.key === 'Enter' || e.key === ' ') { var t = e.target.closest('path.part'); if (t) { e.preventDefault(); proj = null; country = t.getAttribute('data-k'); update(); } }
    });
    showPanel();
    loadShapes(root.getAttribute('data-shapes')).then(function (geo) {
      feats = topojson.feature(geo, geo.objects.countries).features;
      if (loading) loading.remove();
      new ResizeObserver(function () { draw(); }).observe(fig);
      draw();
    }).catch(function () { if (loading) loading.textContent = T.failed; });
  }
  document.querySelectorAll('.collab').forEach(init);
})();
