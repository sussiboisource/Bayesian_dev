// Runs inside a rendered wireframe page; measures every visible box, text run, input and icon and writes the
// result as JSON into <script id=figma-dump>. Used by tools/figma/build_figma.py. made by Akshay Agrawal, intern at DRL
(async () => {
  await document.fonts.ready;
  const R = v => Math.round(v * 10) / 10, R3 = v => Math.round(v * 1000) / 1000;
  const col = s => { const m = s && s.match(/rgba?\(([^)]+)\)/); if (!m) return null;
    const p = m[1].split(/[\s,\/]+/).filter(Boolean).map(parseFloat); return [R3(p[0] / 255), R3(p[1] / 255), R3(p[2] / 255), p.length > 3 ? p[3] : 1]; };
  const splitTop = s => { const out = []; let d = 0, cur = ''; for (const ch of s) { if (ch === '(') d++; if (ch === ')') d--; if (ch === ',' && !d) { out.push(cur.trim()); cur = ''; } else cur += ch; } if (cur.trim()) out.push(cur.trim()); return out; };
  const gradient = s => {
    const m = s.match(/linear-gradient\((.*)\)\s*$/); if (!m) return null;
    const parts = splitTop(m[1]); let a = 180;
    const dirs = { 'to right': 90, 'to left': 270, 'to top': 0, 'to bottom': 180 };
    if (/deg$/.test(parts[0])) a = parseFloat(parts.shift()); else if (dirs[parts[0]] !== undefined) a = dirs[parts.shift()];
    const stops = parts.map(p => { const mm = p.match(/(rgba?\([^)]*\))\s*([-\d.]+)%?/); return [mm && mm[2] !== undefined ? parseFloat(mm[2]) / 100 : null, col(mm ? mm[1] : p)]; });
    stops.forEach((st, i) => { if (st[0] === null) st[0] = stops.length === 1 ? 0 : i / (stops.length - 1); });
    return { a, s: stops };
  };
  const shadows = s => (!s || s === 'none') ? [] : splitTop(s).map(p => {
    const c = col(p); const nums = p.replace(/rgba?\([^)]*\)/, '').match(/-?[\d.]+px/g).map(parseFloat);
    return { c, x: nums[0] || 0, y: nums[1] || 0, b: nums[2] || 0, sp: nums[3] || 0, i: /inset/.test(p) };
  }).filter(sh => sh.c && sh.c[3] > 0 && sh.sp < 999);
  const px = v => parseFloat(v) || 0;
  const items = []; let nid = 0; const boxId = new Map();
  const root = document.getElementById('root');
  const parentBox = el => { for (let p = el.parentElement; p && p !== document.body; p = p.parentElement) if (boxId.has(p)) return boxId.get(p); return 0; };
  const isNav = el => !!el.closest('nav.navbar');
  const visible = el => el.getClientRects().length > 0 && getComputedStyle(el).visibility !== 'hidden';
  const hex = c => '#' + c.slice(0, 3).map(v => Math.round(v * 255).toString(16).padStart(2, '0')).join('');

  // ---- boxes (anything that paints a background, gradient, border or shadow), inputs and icons
  for (const el of root.querySelectorAll('*')) {
    if (el.closest('svg') && el.tagName.toLowerCase() !== 'svg') continue;
    if (!visible(el)) continue;
    const cs = getComputedStyle(el), r = el.getBoundingClientRect();
    if (r.width < 0.5 || r.height < 0.5) continue;
    const tag = el.tagName.toLowerCase();
    if (tag === 'svg') {
      const big = r.width > 100, chartTexts = [];
      const clone = el.cloneNode(true);
      clone.setAttribute('width', R(r.width)); clone.setAttribute('height', R(r.height));
      if (!clone.getAttribute('viewBox') && !big) clone.setAttribute('viewBox', `0 0 ${R(r.width)} ${R(r.height)}`);
      clone.removeAttribute('class'); clone.removeAttribute('style');
      if (big) {
        el.querySelectorAll('text').forEach(t => {          // svg text becomes real text layers
          const tr = t.getBoundingClientRect(), anchor = t.getAttribute('text-anchor') || 'start';
          chartTexts.push({ t: 'txt', p: parentBox(el), nav: isNav(el), x: R(tr.left), y: R(tr.top), w: R(tr.width), h: R(tr.height), L: R(tr.height),
            al: anchor === 'middle' ? 'c' : anchor === 'end' ? 'r' : 'l', ml: false,
            runs: [{ s: t.textContent, fs: R(px(t.getAttribute('font-size')) * r.width / el.viewBox.baseVal.width), fw: +(t.getAttribute('font-weight') || 400), c: col(getComputedStyle(t).fill) }] });
        });
        clone.querySelectorAll('text').forEach(t => t.remove());
        clone.querySelectorAll('rect[fill="url(#hatch)"]').forEach(rc => {   // hatch pattern -> explicit stripe polygons
          const x0 = +rc.getAttribute('x'), y0 = +rc.getAttribute('y'), x1 = x0 + +rc.getAttribute('width'), y1 = y0 + +rc.getAttribute('height');
          const g = document.createElementNS('http://www.w3.org/2000/svg', 'g'), S2 = Math.SQRT2;
          const clip = (poly, k, keepGE) => { const out = []; for (let i = 0; i < poly.length; i++) { const A = poly[i], B = poly[(i + 1) % poly.length];
            const fa = A[0] + A[1] - k, fb = B[0] + B[1] - k, ina = keepGE ? fa >= 0 : fa <= 0, inb = keepGE ? fb >= 0 : fb <= 0;
            if (ina) out.push(A); if (ina !== inb) { const t = fa / (fa - fb); out.push([A[0] + t * (B[0] - A[0]), A[1] + t * (B[1] - A[1])]); } } return out; };
          for (let k = Math.floor((x0 + y0) / (8 * S2)) - 1; k * 8 * S2 <= x1 + y1; k++) {
            let poly = [[x0, y0], [x1, y0], [x1, y1], [x0, y1]];
            poly = clip(poly, k * 8 * S2, true); if (poly.length) poly = clip(poly, (k * 8 + 4) * S2, false);
            if (poly.length > 2) { const pg = document.createElementNS('http://www.w3.org/2000/svg', 'polygon');
              pg.setAttribute('points', poly.map(q => q.map(v => R(v)).join(',')).join(' ')); pg.setAttribute('fill', 'rgba(235,71,71,.22)'); g.appendChild(pg); } }
          const outline = rc.cloneNode(); outline.setAttribute('fill', 'none'); g.appendChild(outline); rc.replaceWith(g);
        });
        clone.querySelectorAll('defs').forEach(d => d.remove());
      }
      let s = new XMLSerializer().serializeToString(clone).replace(/currentColor/g, hex(col(cs.color)));
      items.push({ t: 'svg', id: ++nid, p: parentBox(el), nav: isNav(el), x: R(r.left), y: R(r.top), w: R(r.width), h: R(r.height), s, name: big ? 'chart' : 'icon' });
      chartTexts.forEach(ct => items.push({ ...ct, id: ++nid }));   // labels on top of the chart
      continue;
    }
    if (tag === 'img') {
      const src = el.getAttribute('src') || ''; const m = src.match(/^data:image\/svg\+xml;base64,(.*)$/);
      if (m) { let s = atob(m[1]); s = s.replace(/<svg([^>]*)>/, (all, attrs) => '<svg' + attrs.replace(/\s(width|height)="[^"]*"/g, '') + ` width="${R(r.width)}" height="${R(r.height)}">`);
        items.push({ t: 'svg', id: ++nid, p: parentBox(el), nav: isNav(el), x: R(r.left), y: R(r.top), w: R(r.width), h: R(r.height), s, name: 'logo' }); }
      continue;
    }
    const bg = col(cs.backgroundColor), gr = /linear-gradient/.test(cs.backgroundImage) ? gradient(cs.backgroundImage) : null;
    const sides = ['Top', 'Right', 'Bottom', 'Left'].map(sd => cs['border' + sd + 'Style'] !== 'none' ? [px(cs['border' + sd + 'Width']), col(cs['border' + sd + 'Color'])] : [0, null]);
    const cell = tag === 'td' || tag === 'th';
    if (tag === 'tr' && !(bg && bg[3] > 0)) continue;     // collapsed tables: row lines are drawn on the cells instead (below)
    if (cell) {                                             // a row's top/bottom border belongs on top of its cells
      const rs = getComputedStyle(el.parentElement);
      if (rs.borderTopStyle !== 'none' && px(rs.borderTopWidth) > sides[0][0]) sides[0] = [px(rs.borderTopWidth), col(rs.borderTopColor)];
      if (rs.borderBottomStyle !== 'none' && px(rs.borderBottomWidth) > sides[2][0]) sides[2] = [px(rs.borderBottomWidth), col(rs.borderBottomColor)];
    }
    const bw = sides.map(s => (s[1] && s[1][3] > 0) ? s[0] : 0), bc = (sides.find(s => s[0] > 0 && s[1]) || [0, null])[1];
    const sh = shadows(cs.boxShadow);
    const isInput = tag === 'input';
    const visual = (bg && bg[3] > 0) || gr || bw.some(v => v > 0) || sh.length || isInput;
    if (!visual) continue;
    const rad = ['TopLeft', 'TopRight', 'BottomRight', 'BottomLeft'].map(c => { const v = cs['border' + c + 'Radius']; return /%/.test(v) ? R(parseFloat(v) / 100 * Math.min(r.width, r.height)) : R(Math.min(px(v), Math.min(r.width, r.height) / 2)); });
    const label = (tag === 'button' || el.classList.contains('btn')) ? 'btn:' + el.innerText.trim() : tag + (el.classList[0] ? '.' + el.classList[0] : '');
    const id = ++nid; boxId.set(el, id);
    items.push({ t: 'box', id, p: parentBox(el), nav: isNav(el), x: R(r.left), y: R(r.top), w: R(r.width), h: R(r.height), name: label,
      bg: bg && bg[3] > 0 ? bg : null, gr, bw: bw.some(v => v > 0) ? bw : null, bc, cell, rad, sh,
      clip: cs.overflow === 'hidden' || cs.overflowX === 'hidden' || isInput });
    if (el.classList.contains('form-select')) {      // Bootstrap chevron (a CSS background image)
      const um = cs.backgroundImage.match(/url\("data:image\/svg\+xml,(.*?)"\)/);
      if (um) { let s = decodeURIComponent(um[1]).replace("<svg ", '<svg width="16" height="12" ');
        items.push({ t: 'svg', id: ++nid, p: id, nav: false, x: R(r.right - px(cs.borderRightWidth) - 12 - 16), y: R(r.top + (r.height - 12) / 2), w: 16, h: 12, s, name: 'chevron' }); }
    }
    if (isInput) {
      const L = px(cs.lineHeight) || px(cs.fontSize) * 1.5, x0 = r.left + px(cs.borderLeftWidth) + px(cs.paddingLeft), y0 = r.top + px(cs.borderTopWidth) + px(cs.paddingTop);
      const runStyle = { fs: px(cs.fontSize), fw: +cs.fontWeight };
      if (el.type === 'file') {
        const cv = document.createElement('canvas').getContext('2d'); cv.font = `${cs.fontWeight} ${cs.fontSize} "Open Sans"`;
        const bwid = cv.measureText('Choose File').width + 24;
        const bid = ++nid;
        items.push({ t: 'box', id: bid, p: id, nav: false, x: R(r.left + 1), y: R(r.top + 1), w: R(bwid), h: R(r.height - 2), name: 'file-button', bg: col('rgb(248, 249, 250)'),
          gr: null, bw: [0, 1, 0, 0], bc: col('rgb(222, 226, 230)'), cell: false, rad: [0, 0, 0, 0], sh: [], clip: false });
        items.push({ t: 'txt', id: ++nid, p: id, nav: false, x: R(r.left + 13), y: R(y0), w: 0, h: L, L, al: 'l', ml: false, runs: [{ s: 'Choose File', ...runStyle, c: col(cs.color) }] });
        items.push({ t: 'txt', id: ++nid, p: id, nav: false, x: R(r.left + 1 + bwid + 12), y: R(y0), w: 0, h: L, L, al: 'l', ml: false, runs: [{ s: 'No file chosen', ...runStyle, c: col(cs.color) }] });
      } else {
        const val = el.value, s = val || el.placeholder;
        if (s) items.push({ t: 'txt', id: ++nid, p: id, nav: false, x: R(x0), y: R(y0), w: 0, h: L, L, al: 'l', ml: false,
          runs: [{ s, ...runStyle, c: col(val ? cs.color : getComputedStyle(el, '::placeholder').color) }] });
      }
    }
  }

  // ---- text: group text nodes by their nearest non-inline owner so mixed runs (bold + normal, label + red *) stay one layer
  const groups = new Map();
  const tw = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  for (let n; (n = tw.nextNode());) {
    const pe = n.parentElement; if (!pe || pe.closest('svg,style,script,title')) continue;
    if (!visible(pe)) continue;
    let owner = pe; while (owner !== root && getComputedStyle(owner).display === 'inline') owner = owner.parentElement;
    if (!groups.has(owner)) groups.set(owner, []); groups.get(owner).push(n);
  }
  for (const [owner, nodes] of groups) {
    const runs = [], rects = [];
    for (const n of nodes) {
      let s = n.data.replace(/\s+/g, ' ');
      const prev = runs.length ? runs[runs.length - 1].s : '';
      if ((prev.endsWith(' ') || !runs.length) && s.startsWith(' ')) s = s.slice(1);
      if (!s) continue;
      const cs = getComputedStyle(n.parentElement);
      runs.push({ s, fs: px(cs.fontSize), fw: +cs.fontWeight, c: col(cs.color) });
      const rg = document.createRange(); rg.selectNodeContents(n);
      for (const q of rg.getClientRects()) if (q.width > 0.5) rects.push(q);
    }
    while (runs.length && runs[runs.length - 1].s.endsWith(' ')) { runs[runs.length - 1].s = runs[runs.length - 1].s.trimEnd(); if (!runs[runs.length - 1].s) runs.pop(); }
    if (!runs.length || !rects.length) continue;
    const ocs = getComputedStyle(owner), orr = owner.getBoundingClientRect();
    const left = Math.min(...rects.map(q => q.left)), top = Math.min(...rects.map(q => q.top)), right = Math.max(...rects.map(q => q.right));
    const tops = []; rects.forEach(q => { if (!tops.some(t => Math.abs(t - q.top) < 3)) tops.push(q.top); });
    const ml = tops.length > 1, h0 = rects[0].height, L = ocs.lineHeight === 'normal' ? h0 : px(ocs.lineHeight);
    const jc = ocs.justifyContent, ta = ocs.textAlign;
    const al = (/center/.test(jc) && /flex/.test(ocs.display)) || ta === 'center' ? 'c' : (ta === 'right' || ta === 'end') ? 'r' : 'l';
    const cl = orr.left + px(ocs.borderLeftWidth) + px(ocs.paddingLeft), cw = orr.width - px(ocs.borderLeftWidth) - px(ocs.paddingLeft) - px(ocs.borderRightWidth) - px(ocs.paddingRight);
    items.push({ t: 'txt', id: ++nid, p: boxId.has(owner) ? boxId.get(owner) : parentBox(owner), nav: isNav(owner),
      x: R(ml ? cl : left), y: R(top - (L - h0) / 2), w: R(ml ? cw : right - left), h: R(h0), L: R(L), al: ml ? 'l' : al, ml, lines: tops.length, runs });
  }

  // ---- Bootstrap dropdown caret (CSS ::after triangle) on "Help"
  document.querySelectorAll('.dropdown-toggle').forEach(el => {
    const tn = [...el.querySelectorAll('*')].map(e => e).find(e => e.textContent.trim() === 'Help');
    const rg = document.createRange(); rg.selectNodeContents(tn); const q = rg.getBoundingClientRect(); const fs = px(getComputedStyle(el).fontSize);
    const w = 0.6 * fs, h = 0.3 * fs, x = q.right + 0.255 * fs, y = q.top + q.height / 2 - h / 2;
    items.push({ t: 'svg', id: ++nid, p: parentBox(el), nav: true, x: R(x), y: R(y), w: R(w), h: R(h), name: 'caret',
      s: `<svg xmlns="http://www.w3.org/2000/svg" width="${R(w)}" height="${R(h)}" viewBox="0 0 ${R(w)} ${R(h)}"><polygon points="0,0 ${R(w)},0 ${R(w / 2)},${R(h)}" fill="#ffffff"/></svg>` });
  });

  const out = { W: innerWidth, H: innerHeight, bg: col(getComputedStyle(document.body).backgroundColor), items };
  const tag = document.createElement('script'); tag.type = 'application/json'; tag.id = 'figma-dump';
  tag.textContent = JSON.stringify(out).replace(/</g, '\\u003c'); document.body.appendChild(tag);
})();
