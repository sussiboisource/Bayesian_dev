// Dry-run the generated use_figma scripts against a strict fake `figma` object (no Figma calls spent).
// usage: node tools/figma/mock_test.js tools/figma/out/call_*.js
const fs = require('fs');
let nid = 0, errors = [];
const loaded = new Set();
const chk = (cond, msg) => { if (!cond) errors.push(msg); };
const chkPaints = (arr, where) => { chk(Array.isArray(arr), where + ': paints not array'); for (const p of arr) {
  if (p.type === 'SOLID') { chk(!('a' in p.color), where + ': solid has a'); for (const k of 'rgb') chk(p.color[k] >= 0 && p.color[k] <= 1, where + ': colour out of range'); chk(p.opacity === undefined || (p.opacity >= 0 && p.opacity <= 1), where + ': opacity'); }
  else if (p.type === 'GRADIENT_LINEAR') { chk(p.gradientStops.length >= 2, where + ': <2 stops'); let last = -1;
    for (const s of p.gradientStops) { chk(s.position >= 0 && s.position <= 1 && s.position >= last, where + ': stop pos ' + s.position); last = s.position; for (const k of 'rgba') chk(s.color[k] >= 0 && s.color[k] <= 1.0001, where + ': stop colour'); }
    chk(p.gradientTransform.flat().every(Number.isFinite), where + ': transform NaN'); }
  else errors.push(where + ': paint type ' + p.type); } };
function node(type) {
  const n = { id: '1:' + (++nid), type, children: [], x: 0, y: 0, width: 100, height: 100, name: '', _chars: null,
    appendChild(c) { chk(c && c.id, 'appendChild bad child'); this.children.push(c); c.parent = this; },
    resize(w, h) { chk(Number.isFinite(w) && Number.isFinite(h) && w > 0 && h > 0, `${type} resize ${w}x${h}`); this.width = w; this.height = h; },
    resizeWithoutConstraints(w, h) { this.resize(w, h); },
    createInstance() { return node('INSTANCE'); } };
  return new Proxy(n, { set(t, k, v) {
    if (k === 'fills' || k === 'strokes') chkPaints(v, type + '.' + k);
    if (['x', 'y'].includes(k)) chk(Number.isFinite(v), `${type}.${k} = ${v}`);
    if (/Weight$|Radius$/.test(k)) chk(Number.isFinite(v) && v >= 0, `${type}.${k} = ${v}`);
    if (k === 'characters') { chk(t.type === 'TEXT', 'characters on ' + t.type); chk(loaded.has(JSON.stringify(t.fontName)), 'font not loaded'); t._chars = v; t.width = v.length * 7; t.height = 20; }
    if (k === 'fontName') chk(loaded.has(JSON.stringify(v)), 'fontName not loaded ' + JSON.stringify(v));
    if (k === 'lineHeight') chk(v.unit === 'PIXELS' && v.value > 0, 'lineHeight ' + JSON.stringify(v));
    if (k === 'textAutoResize') chk(['HEIGHT', 'WIDTH_AND_HEIGHT', 'NONE', 'TRUNCATE'].includes(v), 'autoresize ' + v);
    if (k === 'strokeAlign') chk(['INSIDE', 'OUTSIDE', 'CENTER'].includes(v), 'strokeAlign ' + v);
    if (k === 'effects') for (const e of v) chk(['DROP_SHADOW', 'INNER_SHADOW'].includes(e.type) && e.radius >= 0 && e.color.a >= 0 && e.color.a <= 1, 'effect ' + JSON.stringify(e));
    t[k] = v; return true; },
    get(t, k) {
      if (k === 'characters') return t._chars;
      if (k.startsWith && k.startsWith('setRange')) return (i, j, v) => { chk(t._chars !== null && i >= 0 && j <= t._chars.length && i < j, `${k}(${i},${j}) len ${t._chars && t._chars.length}`);
        if (k === 'setRangeFontName') chk(loaded.has(JSON.stringify(v)), 'range font not loaded'); if (k === 'setRangeFills') chkPaints(v, 'range fills'); if (k === 'setRangeFontSize') chk(v > 0, 'font size ' + v); };
      return t[k]; } });
}
const svgCheck = s => { chk(/^<svg[\s>]/.test(s), 'svg start: ' + s.slice(0, 40)); chk(/width="[\d.]+"/.test(s) && /height="[\d.]+"/.test(s), 'svg w/h: ' + s.slice(0, 80));
  chk(!/__H__/.test(s), 'heat placeholder left'); chk(!/url\(#/.test(s), 'svg references a pattern/defs'); chk(!/currentColor/.test(s), 'currentColor left');
  const opens = (s.match(/<(?!\/)(?!\?)[a-zA-Z][^>]*[^\/]>/g) || []).length, closes = (s.match(/<\/[a-zA-Z]+>/g) || []).length; chk(opens === closes, `svg tag balance ${opens}/${closes}: ` + s.slice(0, 60)); };
const figma = {
  loadFontAsync: async f => { loaded.add(JSON.stringify(f)); },
  listAvailableFontsAsync: async () => ['Regular', 'Bold', 'SemiBold'].map(style => ({ fontName: { family: 'Open Sans', style } })),
  createFrame: () => node('FRAME'), createText: () => node('TEXT'), createComponent: () => node('COMPONENT'), createSection: () => node('SECTION'),
  createNodeFromSvg: s => { svgCheck(s); return node('FRAME'); },
  getNodeByIdAsync: async id => node('FRAME'),
};
(async () => {
  for (const f of process.argv.slice(2)) {
    errors = []; nid = 0; loaded.clear();
    let code = fs.readFileSync(f, 'utf8').replace(/__FRAME__|__NAV__/g, '1:1').replace(/__NAVX__|__NAVY__/g, '0');
    try { const fn = new (Object.getPrototypeOf(async function () {}).constructor)('figma', code); const r = await fn(figma);
      console.log(f.split(/[\\/]/).pop(), errors.length ? 'ERRORS ' + errors.length : 'ok', JSON.stringify(r).slice(0, 120)); }
    catch (e) { console.log(f.split(/[\\/]/).pop(), 'THREW', e.message); }
    [...new Set(errors)].slice(0, 8).forEach(e => console.log('   ', e));
  }
})();
