'use strict';

/* ---------- utilities ---------- */
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
const esc = v => String(v == null ? '' : v).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const svgEl = (tag, attrs, parent) => {
  const e = document.createElementNS('http://www.w3.org/2000/svg', tag);
  for (const k in attrs || {}) e.setAttribute(k, attrs[k]);
  if (parent) parent.appendChild(e);
  return e;
};
const natKey = id => id.split('.').map(p => (/^\d+$/.test(p) ? p.padStart(4, '0') : p)).join('.');
const byNat = (a, b) => (natKey(a) < natKey(b) ? -1 : natKey(a) > natKey(b) ? 1 : 0);
const short = (s, n) => { s = String(s || ''); return s.length > n ? s.slice(0, n - 1).trimEnd() + '…' : s; };
function wrap(text, max) {
  const words = String(text || '').split(/\s+/), lines = [];
  let cur = '';
  for (const w of words) {
    if (cur && (cur + ' ' + w).length > max) { lines.push(cur); cur = w; } else cur = cur ? cur + ' ' + w : w;
  }
  if (cur) lines.push(cur);
  if (lines.length > 3) { lines.length = 3; lines[2] = short(lines[2] + ' …', max); }
  return lines;
}
function seeded(str) {
  let h = 2166136261;
  for (let i = 0; i < str.length; i++) { h ^= str.charCodeAt(i); h = Math.imul(h, 16777619); }
  return () => { h ^= h << 13; h ^= h >>> 17; h ^= h << 5; return ((h >>> 0) % 10000) / 10000; };
}
function mdLite(src) {
  const inline = s => esc(s).replace(/`([^`]+)`/g, '<code>$1</code>');
  let html = '', list = false, para = [];
  const flush = () => { if (para.length) { html += '<p>' + inline(para.join(' ')) + '</p>'; para = []; } };
  for (const ln of String(src || '').split('\n')) {
    if (/^- /.test(ln)) { flush(); if (!list) { html += '<ul>'; list = true; } html += '<li>' + inline(ln.slice(2)) + '</li>'; }
    else if (!ln.trim()) { flush(); if (list) { html += '</ul>'; list = false; } }
    else para.push(ln.trim());
  }
  flush(); if (list) html += '</ul>';
  return html;
}
function sectionsOf(body) {
  const out = {}; let cur = '_'; out[cur] = [];
  for (const ln of String(body || '').split('\n')) {
    const m = ln.match(/^## (.+)/);
    if (m) { cur = m[1].trim(); out[cur] = []; } else out[cur].push(ln);
  }
  for (const k in out) out[k] = out[k].join('\n').trim();
  return out;
}

/* ---------- vocabulary shown to humans ---------- */
const PAL = {
  kind: { heuristic: '#4f86f0', procedure: '#25a79a', 'empirical-claim': '#e58a2b', invariant: '#8a63e6', definition: '#8a95a5', value: '#d4568c' },
  evidence: { none: '#d65048', 'asserted-observation': '#e58a2b', anecdote: '#d8b032', analogy: '#5aa2d8', data: '#3aa76a' },
  falsifier: { stated: '#3aa76a', missing: '#d65048', 'not needed': '#8a95a5' },
  status: { proposed: '#d8b032', accepted: '#3aa76a', superseded: '#8a95a5' },
  layer: { foundation: '#2f61d5', tenet: '#d4568c', rule: '#8a95a5' },
};
const LABEL = {
  kind: { heuristic: 'rule of thumb', procedure: 'procedure', 'empirical-claim': 'claim about the world', invariant: 'always-true principle', definition: 'definition', value: 'value' },
  evidence: { none: 'no evidence cited', 'asserted-observation': 'asserted from experience', anecdote: 'one anecdote', analogy: 'argued by analogy', data: 'backed by data' },
  falsifier: { stated: 'says what would prove it wrong', missing: 'nothing could prove it wrong as written', 'not needed': 'does not need a falsifier' },
  status: { proposed: 'proposed', accepted: 'accepted', superseded: 'superseded' },
  layer: { foundation: 'my foundation', tenet: "a school's tenet", rule: "a school's rule" },
};
const lab = (cat, key) => (LABEL[cat] && LABEL[cat][key]) || key;
const CLASS_LABEL = {
  incomplete: 'Incomplete: something needed is missing',
  'unrouted-tension': 'Two rules pull apart, no tie-breaker', unfalsifiable: 'Cannot be proven wrong', circular: 'Reasoning goes in a circle',
  contradiction: 'Direct contradiction', 'scope-mismatch': 'Rule does not fit this setting', 'unverified-claim': 'Claim needs checking',
  routed: 'Tension already resolved by the text',
};
const VOICE = {
  author: { label: "Author's words", tip: 'A quotation from the source, with where it is.' },
  summary: { label: 'A summary of the author (secondary source)', tip: 'The words are a reference work\'s account of the author, not the author\'s own.' },
  reading: { label: 'My reading of the school', tip: 'My distillation of what explains the rules. The author did not state it this way.' },
  mine: { label: 'My own principle', tip: 'Part of my own foundation, not from any school.' },
};
const voicePill = g => { const v = VOICE[g.voice] || VOICE.author; return `<span class="pill voice-${esc(g.voice)}" title="${esc(v.tip)}">${esc(v.label)}</span>`; };
const NEEDS_FALS = new Set(['invariant', 'heuristic', 'empirical-claim']);
const LINK = { part_of: { dist: 55, k: 0.09 }, uses: { dist: 105, k: 0.18 }, because: { dist: 90, k: 0.22 }, placed: { dist: 120, k: 0.05 }, opposes: { dist: 160, k: 0 }, weighs: { dist: 160, k: 0 } };
const REP = 900, LX = 230, SLOT_DY = 84;
const TIER_Y = { foundation: -330, tenet: -60, rule: 230 };

/* ---------- state ---------- */
const S = {
  data: null, nodes: [], byId: new Map(), links: [], nb: new Map(), fwd: new Map(), rev: new Map(), findingsByGem: new Map(), clashesOf: new Map(), pairs: [],
  sel: null, finding: null, pair: null, fSchool: '', tiers: false, ctx: 'me', full: null, fullById: new Map(), fullRev: new Map(), lens: null, lensRow: null, lensH: 100, trace: 'neighbors', colorBy: 'kind',
  edgeOn: { part_of: true, uses: true, because: true, placed: true, opposes: true, weighs: true }, view: 'graph', q: '', fKind: '', fNoFals: false, fHasFinding: false,
  tx: 0, ty: 0, k: 1, w: 800, h: 600, alpha: 0, alphaTarget: 0, running: false, userMoved: false, frames: 0, labelsOn: true, titlesOn: false,
  collapsed: null, first: true,
};

const falsClass = g => (g.falsifier ? 'stated' : (NEEDS_FALS.has(g.kind) || (g.claims && g.claims.length)) ? 'missing' : 'not needed');
function closure(id, map) {
  const seen = new Set(), stack = [id];
  while (stack.length) { const c = stack.pop(); for (const x of map.get(c) || []) if (!seen.has(x)) { seen.add(x); stack.push(x); } }
  seen.delete(id);
  return seen;
}
const claimOf = f => sectionsOf(f.body).Claim || f.routing_rule;
const fnum = f => String(f.id).split('.').pop();

/* ---------- data ---------- */
async function load(flash) {
  const res = await fetch('/api/data', { cache: 'no-store' });
  const data = await res.json();
  await loadExtras();
  setFull(data);
  setLive(true, flash ? 'updated' : '');
}

const WORLD_COLORS = ['#d4568c', '#e58a2b', '#25a79a', '#8a63e6', '#c99a00', '#5aa2d8'];
const worldColor = id => {
  if (id === 'me' || id === 'foundation') return '#2f61d5';
  const i = (S.full ? S.full.schools.filter(s => s.id !== 'foundation') : []).findIndex(s => s.id === id);
  return WORLD_COLORS[(i < 0 ? 0 : i) % WORLD_COLORS.length];
};
const schoolName = id => { const s = S.full && S.full.schools.find(s => s.id === id); return s ? s.name : id; };
const schoolList = () => (S.full ? S.full.schools.filter(s => s.id !== 'foundation') : []);

const PSEUDO = ['me', 'add', 'search', 'about', 'review', 'decisions'];

function scopeData(full, ctx) {
  const gems = full.gems;
  let keep;
  if (PSEUDO.includes(ctx)) keep = new Set(gems.filter(g => g.layer === 'foundation' || g.layer === 'tenet').map(g => g.id));
  else {
    keep = new Set(gems.filter(g => g.school === ctx).map(g => g.id));
    for (const g of gems) if (g.school === ctx) for (const b of [...g.because, ...g.uses]) { const x = full.gems.find(y => y.id === b); if (x && x.layer === 'foundation') keep.add(b); }
  }
  const school = PSEUDO.includes(ctx) ? null : ctx;
  const scoped = Object.assign({}, full);
  scoped.gems = gems.filter(g => keep.has(g.id));
  scoped.edges = full.edges.filter(e => keep.has(e.source) && (keep.has(e.target) || !full.gems.some(g => g.id === e.target)));
  scoped.axes = school ? full.axes.filter(a => a.school === school) : [];
  scoped.pairs = school ? full.pairs.filter(p => p.school === school) : [];
  scoped.findings = school ? full.findings.filter(f => f.school === school) : [];
  scoped.outline = school && full.outline[school] ? { [school]: full.outline[school] } : {};
  scoped.warnings_all = full.problems.warnings;
  scoped.problems = { errors: full.problems.errors, warnings: full.problems.warnings.filter(w => keep.has(w.split(': ')[0])) };
  return scoped;
}

function setFull(full) {
  S.full = full;
  S.fullById = new Map(full.gems.map(g => [g.id, g]));
  S.fullRev = new Map();
  for (const e of full.edges) if (e.type !== 'part_of') { if (!S.fullRev.has(e.target)) S.fullRev.set(e.target, new Set()); S.fullRev.get(e.target).add(e.source); }
  if (!S.fullById.size) { applyData(scopeData(full, S.ctx)); return; }
  if (!PSEUDO.includes(S.ctx) && !schoolList().some(s => s.id === S.ctx)) S.ctx = 'me';
  applyData(scopeData(full, S.ctx));
  renderChrome();
}

const closureFull = id => closure(id, S.fullRev);

function applyData(data) {
  const prev = S.byId;
  S.data = data;
  const gemById = new Map(data.gems.map(g => [g.id, g]));
  const ghostIds = new Set();
  for (const e of data.edges) if (!gemById.has(e.target)) ghostIds.add(e.target);

  const parentOf = id => (gemById.get(id) || {}).part_of || null;
  const rootOf = id => { let c = id, n = 0; while (parentOf(c) && gemById.has(parentOf(c)) && n++ < 50) c = parentOf(c); return c; };
  const groups = [...new Set(data.gems.map(g => rootOf(g.id)))].sort(byNat);
  const R = 120 + 9 * Math.sqrt(data.gems.length);

  const prefixes = new Set(data.gems.map(g => g.id.split('.').slice(0, 2).join('.')));
  const nodes = [], byId = new Map();
  const make = (id, g, ghost) => {
    const old = prev.get(id), rnd = seeded(id);
    const gi = Math.max(0, groups.indexOf(g ? rootOf(id) : id));
    const ang = (gi / Math.max(groups.length, 1)) * Math.PI * 2;
    const n = {
      id, g, ghost, vx: 0, vy: 0,
      x: old ? old.x : Math.cos(ang) * R + (rnd() - .5) * 90, y: old ? old.y : Math.sin(ang) * R + (rnd() - .5) * 90,
      fx: old ? old.fx : null, fy: old ? old.fy : null, findings: [], nDep: 0, r: 7, slot: null, labelKey: '',
      label: ghost ? id.split('.').slice(2).join('.') || id : g.name && g.layer !== 'rule' ? g.name : (prefixes.size === 1 ? (g.ref || id).replace(/^\S+\s/, '') : (g.ref || id)),
      search: ghost ? id.toLowerCase() : [id, g.title, g.quote, g.applies_when, g.prescribes, (g.claims || []).join(' '), (g.axes || []).join(' ')].join(' ').toLowerCase(),
    };
    nodes.push(n); byId.set(id, n);
  };
  for (const g of data.gems) make(g.id, g, false);
  for (const id of ghostIds) make(id, null, true);

  S.links = []; S.nb = new Map(); S.fwd = new Map(); S.rev = new Map(); S.clashesOf = new Map();
  for (const n of nodes) { S.nb.set(n.id, new Set()); S.fwd.set(n.id, new Set()); S.rev.set(n.id, new Set()); S.clashesOf.set(n.id, []); }
  for (const e of data.edges) {
    const s = byId.get(e.source), t = byId.get(e.target);
    if (!s || !t) continue;
    S.links.push({ s, t, type: e.type });
    S.nb.get(s.id).add(t.id); S.nb.get(t.id).add(s.id);
    if (e.type !== 'part_of') { S.fwd.get(s.id).add(t.id); S.rev.get(t.id).add(s.id); }
  }
  S.pairs = data.pairs || [];
  S.pairs.forEach((p, i) => {
    const s = byId.get(p.a), t = byId.get(p.b);
    if (!s || !t) return;
    S.links.push({ s, t, type: p.kind === 'tension' ? 'weighs' : 'opposes', pair: i });
    S.nb.get(s.id).add(t.id); S.nb.get(t.id).add(s.id);
    S.clashesOf.get(s.id).push(i); S.clashesOf.get(t.id).push(i);
  });
  S.findingsByGem = new Map();
  for (const f of data.findings) for (const id of f.gems) {
    if (!S.findingsByGem.has(id)) S.findingsByGem.set(id, []);
    S.findingsByGem.get(id).push(f);
  }
  for (const n of nodes) {
    n.nDep = closure(n.id, S.rev).size;
    n.findings = S.findingsByGem.get(n.id) || [];
    const lvl = n.g ? n.g.level : '';
    n.r = n.ghost ? 7 : 6 + 3 * Math.sqrt(n.nDep) + (lvl === 'top' ? 4 : lvl === 'mid' ? 2 : 0);
  }
  S.nodes = nodes; S.byId = byId;
  S.tiers = new Set(data.gems.map(g => g.layer)).size > 1;
  if (S.sel && !byId.has(S.sel)) S.sel = null;
  if (S.finding && !data.findings.some(f => f.id === S.finding)) S.finding = null;
  if (S.pair != null && !S.pairs[S.pair]) S.pair = null;
  if (S.lens && !data.axes.some(a => a.name === S.lens)) setLensState(null); else setLensState(S.lens);
  if (!S.collapsed) {
    S.collapsed = new Set();
    if (data.gems.length > 80) for (const g of data.gems) if (g.level !== 'top') S.collapsed.add(g.part_of);
  }

  fillSelects();
  buildGraph();
  renderStats();
  renderView();
  renderDetail();
  hideEmptyControls();
  refreshStyles();
  S.frames = 0;
  kick(S.first ? 1 : 0.35);
}

/* ---------- graph ---------- */
function buildGraph() {
  const edges = $('#edges'), nodes = $('#nodes');
  edges.textContent = ''; nodes.textContent = '';
  for (const l of S.links) {
    l.el = svgEl('line', { class: 'edge ' + l.type }, edges);
    if (l.type === 'uses' || l.type === 'because' || l.type === 'placed') l.el.setAttribute('marker-end', 'url(#arrow)');
    if (l.type === 'opposes' || l.type === 'weighs') l.hit = svgEl('line', { class: 'edge-hit', 'data-pair': l.pair }, edges);
  }
  for (const n of S.nodes) {
    n.el = svgEl('g', { class: 'node' + (n.ghost ? ' ghost' : ''), 'data-id': n.id }, nodes);
    n.circle = svgEl('circle', { class: 'body', r: n.r }, n.el);
    n.ring = svgEl('circle', { class: 'ring', r: n.r + 5 }, n.el);
    n.ring.style.display = 'none';
    n.text = svgEl('text', { class: 'lbl' }, n.el);
    n.labelKey = '';
    if (n.findings.length) {
      const b = svgEl('g', { class: 'badge', transform: `translate(${(n.r * 0.8).toFixed(1)},${(-n.r * 0.8).toFixed(1)})` }, n.el);
      svgEl('circle', { r: 7 }, b);
      svgEl('text', {}, b).textContent = n.findings.length;
    }
  }
  paint();
}

function lensTag(n) {
  const row = S.lensRow;
  if (!row || n.ghost) return null;
  const tags = n.g.axes || [];
  const a = tags.includes(row.name + ':' + row.poles[0]), b = tags.includes(row.name + ':' + row.poles[1]);
  if (a && b) return 'both';
  if (a) return 'a';
  if (b) return 'b';
  return row.routers.includes(n.id) ? 'router' : null;
}
function computeSlots() {
  for (const n of S.nodes) n.slot = null;
  if (!S.lensRow) return;
  const A = [], B = [], C = [];
  for (const n of S.nodes) { const t = lensTag(n); if (t) (t === 'a' ? A : t === 'b' ? B : C).push(n); }
  const place = (arr, x, side) => { arr.sort((p, q) => byNat(p.id, q.id)); arr.forEach((n, i) => { n.slot = { x, y: (i - (arr.length - 1) / 2) * SLOT_DY, side }; }); };
  place(A, -LX, 'a'); place(B, LX, 'b'); place(C, 0, 'c');
  S.lensH = Math.max(A.length, B.length, C.length, 1) * SLOT_DY / 2;
}

function step() {
  const ns = S.nodes;
  if (S.lensRow) {
    for (const n of ns) if (n.slot) { n.x += (n.slot.x - n.x) * 0.16; n.y += (n.slot.y - n.y) * 0.16; }
    return;
  }
  const a = S.alpha, len = ns.length;
  for (let i = 0; i < len; i++) {
    const p = ns[i];
    for (let j = i + 1; j < len; j++) {
      const q = ns[j];
      let dx = q.x - p.x, dy = q.y - p.y, d2 = dx * dx + dy * dy;
      if (d2 > 90000) continue;
      if (d2 < 1) { dx = Math.random() - .5; dy = Math.random() - .5; d2 = 1; }
      const w = REP * a / d2;
      p.vx -= dx * w; p.vy -= dy * w; q.vx += dx * w; q.vy += dy * w;
    }
  }
  for (const l of S.links) {
    const s = l.s, t = l.t, P = LINK[l.type];
    if (!P.k) continue;
    let dx = t.x + t.vx - s.x - s.vx, dy = t.y + t.vy - s.y - s.vy;
    const d = Math.sqrt(dx * dx + dy * dy) || 1, k = (d - P.dist) / d * P.k * a;
    dx *= k; dy *= k;
    t.vx -= dx * .5; t.vy -= dy * .5; s.vx += dx * .5; s.vy += dy * .5;
  }
  for (const p of ns) {
    p.vx -= p.x * 0.015 * a;
    const ty = p.g && TIER_Y[p.g.layer];
    if (ty != null && S.tiers) p.vy += (ty - p.y) * 0.06 * a; else p.vy -= p.y * 0.015 * a;
    p.vx *= 0.62; p.vy *= 0.62;
    if (p.fx != null) { p.x = p.fx; p.vx = 0; } else p.x += p.vx;
    if (p.fy != null) { p.y = p.fy; p.vy = 0; } else p.y += p.vy;
  }
}

function kick(a) {
  S.alpha = Math.max(S.alpha, a);
  if (!S.running) { S.running = true; requestAnimationFrame(loop); }
}
function loop() {
  const iters = S.nodes.length > 250 ? 1 : 2;
  for (let i = 0; i < iters; i++) step();
  S.alpha += (S.alphaTarget - S.alpha) * 0.015;
  S.frames++;
  if (!S.userMoved && S.frames % 12 === 0) fit();
  paint();
  if (S.alpha > 0.004 || S.alphaTarget > 0) requestAnimationFrame(loop);
  else { S.running = false; if (!S.userMoved) fit(); S.first = false; }
}

function paint() {
  for (const n of S.nodes) n.el.setAttribute('transform', 'translate(' + n.x.toFixed(1) + ',' + n.y.toFixed(1) + ')');
  for (const l of S.links) {
    const s = l.s, t = l.t, dx = t.x - s.x, dy = t.y - s.y, d = Math.hypot(dx, dy) || 1;
    const arrow = l.type === 'uses' || l.type === 'because' || l.type === 'placed', ux = dx / d, uy = dy / d;
    const x1 = (s.x + ux * s.r).toFixed(1), y1 = (s.y + uy * s.r).toFixed(1);
    const x2 = (t.x - ux * (t.r + (arrow ? 3 : 0))).toFixed(1), y2 = (t.y - uy * (t.r + (arrow ? 3 : 0))).toFixed(1);
    for (const e of l.hit ? [l.el, l.hit] : [l.el]) { e.setAttribute('x1', x1); e.setAttribute('y1', y1); e.setAttribute('x2', x2); e.setAttribute('y2', y2); }
  }
  applyView();
}
function applyView() {
  $('#world').setAttribute('transform', `translate(${(S.w / 2 + S.tx).toFixed(1)},${(S.h / 2 + S.ty).toFixed(1)}) scale(${S.k.toFixed(3)})`);
  const on = S.k > 0.6, titles = S.k > 1.6;
  if (on !== S.labelsOn || titles !== S.titlesOn) { S.labelsOn = on; S.titlesOn = titles; refreshLabels(); }
}
function measure() {
  const svg = $('#svg');
  S.w = svg.clientWidth || 800; S.h = svg.clientHeight || 600;
}
function fit() {
  if (!S.nodes.length) return;
  measure();
  let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
  const onAxis = S.lensRow ? S.nodes.filter(n => n.slot) : [];
  for (const n of onAxis.length ? onAxis : S.nodes) {
    x0 = Math.min(x0, n.x - n.r); x1 = Math.max(x1, n.x + n.r); y0 = Math.min(y0, n.y - n.r); y1 = Math.max(y1, n.y + n.r + 14);
  }
  if (onAxis.length) { x0 -= 195; x1 += 195; y0 = -S.lensH - 70; y1 += 20; }
  const pad = onAxis.length ? 60 : 110;
  const bw = Math.max(x1 - x0, 60) + pad, bh = Math.max(y1 - y0, 60) + pad;
  S.k = Math.min(S.w / bw, S.h / bh, 1.4);
  S.tx = -((x0 + x1) / 2) * S.k; S.ty = -((y0 + y1) / 2) * S.k;
  applyView();
}
function toWorld(e) {
  const r = $('#svg').getBoundingClientRect();
  return { x: (e.clientX - r.left - S.w / 2 - S.tx) / S.k, y: (e.clientY - r.top - S.h / 2 - S.ty) / S.k };
}

function emphasis() {
  if (S.finding) { const f = S.data.findings.find(f => f.id === S.finding); return new Set(f ? f.gems : []); }
  if (S.pair != null && S.pairs[S.pair]) return new Set([S.pairs[S.pair].a, S.pairs[S.pair].b]);
  if (S.lensRow) return new Set(S.nodes.filter(n => n.slot).map(n => n.id));
  if (S.sel && S.byId.has(S.sel)) {
    const set = new Set([S.sel]);
    if (S.trace === 'neighbors') for (const x of S.nb.get(S.sel) || []) set.add(x);
    else for (const x of closure(S.sel, S.trace === 'dependents' ? S.rev : S.fwd)) set.add(x);
    return set;
  }
  return null;
}
function passes(n) {
  if (S.q && !n.search.includes(S.q)) return false;
  if (n.ghost) return !(S.fKind || S.fNoFals || S.fHasFinding || S.fSchool);
  if (S.fKind && n.g.kind !== S.fKind) return false;
  if (S.fSchool && n.g.school !== S.fSchool) return false;
  if (S.fNoFals && falsClass(n.g) !== 'missing') return false;
  if (S.fHasFinding && !n.findings.length) return false;
  return true;
}
const g_schoolColor = id => worldColor(id);
function nodeColor(n) {
  if (S.lensRow) {
    const t = lensTag(n);
    return t === 'a' ? 'var(--poleA)' : t === 'b' ? 'var(--poleB)' : 'var(--poleBoth)';
  }
  if (S.colorBy === 'school') return g_schoolColor(n.g.school);
  const g = n.g, key = S.colorBy === 'falsifier' ? falsClass(g) : g[S.colorBy];
  return PAL[S.colorBy][key] || '#8a95a5';
}

function setLabel(n, mode, side) {
  const key = mode + '|' + side;
  if (n.labelKey === key) return;
  n.labelKey = key;
  const t = n.text;
  t.textContent = '';
  t.style.textAnchor = side === 'a' ? 'end' : side === 'b' ? 'start' : 'middle';
  const x = side === 'a' ? -(n.r + 9) : side === 'b' ? n.r + 9 : 0;
  const lines = mode === 'title' && n.g ? wrap(n.g.title, S.lensRow ? 28 : 26) : [];
  const y0 = side === 'c' ? n.r + 13 : -(lines.length * 6.5) + 4;
  svgEl('tspan', { x, y: y0, class: 'lblid' }, t).textContent = n.label;
  for (const l of lines) svgEl('tspan', { x, dy: 13, class: 'lbltitle' }, t).textContent = l;
}
function refreshLabels() {
  const em = emphasis();
  for (const n of S.nodes) {
    const few = em && em.size <= 12;
    const emph = !!S.lensRow || n.id === S.sel || (few && em.has(n.id));
    const big = n.g && n.g.layer !== 'rule';
    n.text.style.display = (S.labelsOn || n.r > 11 || emph) ? '' : 'none';
    setLabel(n, (emph || S.titlesOn || (big && S.k > 0.5)) ? 'title' : 'id', S.lensRow && n.slot ? n.slot.side : 'c');
  }
}
function edgeVisible(l) {
  if (S.lensRow) return (l.type === 'opposes' || l.type === 'weighs') && S.pairs[l.pair].axes.some(a => a.name === S.lens);
  return S.edgeOn[l.type];
}
function refreshStyles() {
  const em = emphasis(), ring = S.lensRow ? new Set(S.lensRow.routers) : null;
  const dimmed = new Set();
  for (const n of S.nodes) {
    const hidden = !!S.lensRow && !n.slot;
    const dim = (em && !em.has(n.id)) || !passes(n);
    if (dim) dimmed.add(n.id);
    n.el.style.display = hidden ? 'none' : '';
    n.el.classList.toggle('dim', dim);
    n.el.classList.toggle('sel', n.id === S.sel);
    n.el.classList.toggle('pinned', n.fx != null);
    if (!n.ghost) n.circle.style.fill = nodeColor(n);
    n.ring.style.display = ring && ring.has(n.id) ? '' : 'none';
  }
  for (const l of S.links) {
    const vis = edgeVisible(l);
    l.el.classList.toggle('off', !vis);
    if (l.hit) l.hit.classList.toggle('off', !vis);
    if (l.type === 'opposes' || l.type === 'weighs') {
      const chosen = S.pair === l.pair, outside = em && !(em.has(l.s.id) && em.has(l.t.id)) && !S.lensRow;
      const touchesSel = S.sel && (l.s.id === S.sel || l.t.id === S.sel);
      l.el.classList.toggle('hi', chosen || !!touchesSel || !!S.lensRow);
      l.el.classList.toggle('dim', (S.pair != null && !chosen) || !!outside || (!S.lensRow && (dimmed.has(l.s.id) || dimmed.has(l.t.id))));
      continue;
    }
    const hi = em && em.has(l.s.id) && em.has(l.t.id) && (l.type !== 'part_of' || S.trace === 'neighbors' || S.finding);
    l.el.classList.toggle('hi', !!hi);
    l.el.classList.toggle('dim', !hi && (!!em || dimmed.has(l.s.id) || dimmed.has(l.t.id)));
  }
  $('#svg').classList.toggle('lens', !!S.lensRow);
  refreshLabels();
  renderGuides();
  renderLegend();
  renderBanner();
  syncControls();
}

function renderGuides() {
  const g = $('#guides');
  g.textContent = '';
  const r = S.lensRow;
  if (!r) return;
  const H = S.lensH + 40;
  svgEl('line', { x1: 0, y1: -H, x2: 0, y2: H, class: 'guide' }, g);
  svgEl('text', { x: -LX, y: -H - 20, class: 'guidehead a' }, g).textContent = r.poles[0];
  svgEl('text', { x: LX, y: -H - 20, class: 'guidehead b' }, g).textContent = r.poles[1];
}
function renderLegend() {
  const ul = $('#legend');
  if (S.lensRow) {
    const r = S.lensRow;
    ul.innerHTML = `<li><i class="dot" style="background:var(--poleA)"></i>leans ${esc(r.poles[0])}</li><li><i class="dot" style="background:var(--poleB)"></i>leans ${esc(r.poles[1])}</li>` +
      `<li><i class="dot" style="background:var(--poleBoth)"></i>holds both sides</li><li><i class="dot" style="border:3px solid var(--gold)"></i>states a rule for choosing</li><li><i class="sw opposes"></i>clash</li><li><i class="sw weighs"></i>tension to weigh</li>`;
    return;
  }
  ul.innerHTML = Object.entries(PAL[S.colorBy]).map(([k, c]) => `<li><i class="dot" style="background:${c}"></i>${esc(lab(S.colorBy, k))}</li>`).join('');
}
function renderBanner() {
  const b = $('#banner');
  if (S.finding) {
    const f = S.data.findings.find(f => f.id === S.finding);
    b.hidden = false;
    b.innerHTML = `<span>Finding <b>${esc(f ? fnum(f) : S.finding)}</b>: ${esc(f ? short(claimOf(f), 110) : '')}</span><button class="x" data-clear="finding" aria-label="Clear">×</button>`;
  } else if (S.pair != null && S.pairs[S.pair]) {
    const p = S.pairs[S.pair], a = S.byId.get(p.a), c = S.byId.get(p.b);
    b.hidden = false;
    b.innerHTML = `<span>${isTension(p) ? 'Tension to weigh' : 'Clash'}: <b>${esc(a.label)}</b> ${esc(short(a.g.title, 40))} <b>vs</b> <b>${esc(c.label)}</b> ${esc(short(c.g.title, 40))}</span><button class="x" data-clear="pair" aria-label="Clear">×</button>`;
  } else if (S.lensRow) {
    const r = S.lensRow;
    b.hidden = false;
    b.innerHTML = `<b class="a">← ${esc(r.poles[0])}</b><span class="q">${esc(r.question || r.name)}</span><b class="b">${esc(r.poles[1])} →</b><button class="x" data-clear="lens" aria-label="Leave focus mode">×</button>`;
  } else b.hidden = true;
}
function hideEmptyControls() {
  const has = { opposes: S.pairs.some(p => !isTension(p)), weighs: S.pairs.some(isTension), part_of: S.links.some(l => l.type === 'part_of') };
  $$('[data-edge]').forEach(c => { const k = c.dataset.edge; if (k in has) c.closest('label').hidden = !has[k]; });
  $('#lens').closest('section').hidden = !S.pairs.length;
  const hint = document.querySelector('.controls section .hint');
  if (hint) hint.textContent = 'Bigger dot: more gems rely on it.' + (S.data.findings.length ? ' Red badge: findings about this gem.' : '') + ' Dashed ring: referenced but not written yet.';
}
function syncControls() {
  $('#colorBy').value = S.colorBy;
  $('#lens').value = S.lens || '';
  $$('input[name=trace]').forEach(r => { r.checked = r.value === S.trace; });
  $$('[data-edge]').forEach(c => { c.checked = S.edgeOn[c.dataset.edge]; });
  $('#fKind').value = S.fKind;
  $('#fSchool').value = S.fSchool;
}

/* ---------- selection ---------- */
function select(id, opt) {
  opt = opt || {};
  if (!S.byId.has(id)) return;
  S.sel = id; S.finding = null; S.pair = null;
  if (opt.center && !S.lensRow) { const n = S.byId.get(id); S.userMoved = true; measure(); S.tx = -n.x * S.k; S.ty = -n.y * S.k; applyView(); }
  refreshStyles(); renderDetail(); markLists(); writeHash();
}
function go(id) {
  const g = S.fullById.get(id);
  if (!g) return;
  if (!S.byId.has(id)) setCtx(g.layer === 'foundation' ? 'me' : g.school, undefined, true);
  select(id, { center: S.view === 'graph' });
}
function clearSelection() { S.sel = null; S.finding = null; S.pair = null; refreshStyles(); renderDetail(); markLists(); writeHash(); }
function openFinding(id) { S.finding = id; S.sel = null; S.pair = null; refreshStyles(); renderDetail(); markLists(); writeHash(); }
function openPair(i) { S.pair = i; S.sel = null; S.finding = null; refreshStyles(); renderDetail(); markLists(); writeHash(); }
function setLensState(name) {
  S.lens = name || null;
  S.lensRow = name ? (S.data.axes.find(a => a.name === name) || null) : null;
  if (!S.lensRow) S.lens = null;
  computeSlots();
}
function setLens(name) {
  setLensState(name);
  S.pair = null;
  S.userMoved = false; S.frames = 0;
  refreshStyles(); renderDetail(); writeHash();
  kick(0.9);
}
function markLists() {
  $$('[data-gem]', $('#stage')).forEach(b => b.classList.toggle('sel', b.dataset.gem === S.sel));
  $$('.fcard').forEach(c => c.classList.toggle('sel', c.dataset.fid === S.finding));
}

/* ---------- shared fragments ---------- */
const pill = (text, cls) => `<span class="pill ${cls || ''}">${esc(text)}</span>`;
const doubtPill = d => d ? `<span class="pill warn doubt-pill" title="${esc('Why I am unsure: ' + d.reason)}">unsure ${d.confidence.toFixed(2)}</span>` : '';
const doubtLine = d => d ? `<p class="doubt"><b>I am unsure (${Math.round(d.confidence * 100)}%).</b> Why I am unsure: ${esc(d.reason)}</p>` : '';
const gemRow = id => {
  const n = S.byId.get(id), g = n && n.g;
  return `<li><button data-gem="${esc(id)}" title="${esc(g ? (g.quote || g.prescribes) : 'not written yet')}">${g ? lt(n ? n.label : id, g) + (g.doubt ? ' ' + doubtPill(g.doubt) : '') : `<b>${esc(n ? n.label : id)}</b> not written yet`}</button></li>`;
};
const gemList = ids => ids.length ? `<ul class="list">${ids.map(gemRow).join('')}</ul>` : '';
const axisName = r => r.name.replace(/-vs-/, ' vs ');

function plainStatus(row) {
  const ids = new Set([...row.poles.flatMap(p => row.by_pole[p]), ...row.routers]);
  const fs = S.data.findings.filter(f => f.status === 'open' && f.class === 'unrouted-tension' && f.gems.some(g => ids.has(g)));
  if (row.status === 'one-sided') return { text: 'Only one side appears so far', cls: '', fs };
  if (row.status === 'NO ROUTER') return { text: 'No gem here is marked as stating a rule for choosing between the sides', cls: 'warn', fs };
  if (fs.length) return { text: 'The text gives a rule, but open findings say it does not fully decide', cls: 'warn', fs };
  return { text: 'The text gives a rule; not yet tested', cls: '', fs };
}
function sideCard(n, cls) {
  const g = n.g;
  return `<button class="side ${cls}" data-gem="${esc(n.id)}">${lt(n.label, g)}${g.doubt ? ' ' + doubtPill(g.doubt) : ''}${g.quote ? `<span class="q">“${esc(g.quote)}”</span>` : ''}<small>${esc(g.ref)}${g.page ? ' · pdf p.' + g.page : g.where ? ' · ' + esc(g.where) : ''}</small></button>`;
}
const isTension = p => p.kind === 'tension';
const pairPills = id => {
  const idx = S.clashesOf.get(id) || [], c = idx.filter(i => !isTension(S.pairs[i])).length, t = idx.length - c;
  return (c ? pill(c + ' clash' + (c > 1 ? 'es' : ''), 'bad') : '') + (t ? pill(t + ' to weigh', 'warn') : '');
};
function pairCardHtml(pi, axName) {
  const p = S.pairs[pi], ax = p.axes.find(a => a.name === axName) || p.axes[0], tension = isTension(p);
  const L = S.byId.get(ax.left), R = S.byId.get(ax.right);
  return `<div class="clash ${tension ? 'tension' : ''}"><div class="kindrow">${pill(tension ? 'Tension to weigh' : 'Clash', tension ? 'warn' : 'bad')}</div><div class="vs">${sideCard(L, 'a')}<button class="bolt" data-pair="${pi}" title="Open this ${tension ? 'tension' : 'clash'}">vs</button>${sideCard(R, 'b')}</div>` +
    `<p class="why"><b>${tension ? 'What has to be weighed (my reading).' : 'Why they cannot both hold (my reading).'}</b> ${esc(p.reason)}</p></div>`;
}
function pairBlock(id) {
  const idx = S.clashesOf.get(id) || [];
  const cards = (list, title) => list.length ? `<h4>${title}</h4>` + list.map(i => { const p = S.pairs[i], o = S.byId.get(p.a === id ? p.b : p.a);
    return `<button class="card" data-pair="${i}"><b>${esc(o.label)}</b> ${esc(nm(o.g))}<small>${esc(p.reason)}</small></button>`; }).join('') : '';
  return cards(idx.filter(i => !isTension(S.pairs[i])), 'Clashes with') + cards(idx.filter(i => isTension(S.pairs[i])), 'Tensions to weigh with');
}
function routerCard(id) {
  const n = S.byId.get(id), g = n.g;
  return `<button class="card" data-gem="${esc(id)}">${lt(n.label, g)}${g.doubt ? ' ' + doubtPill(g.doubt) : ''}${g.quote ? `<span class="q">“${esc(g.quote)}”</span>` : ''}<small>${esc(g.prescribes)}</small></button>`;
}
function findingLine(f) {
  return `<li><button data-finding="${esc(f.id)}"><b>${esc(fnum(f))}</b> ${esc(short(claimOf(f), 120))} <small>${esc(CLASS_LABEL[f.class] || f.class)}</small></button></li>`;
}
function axisBlock(row, opts) {
  opts = opts || {};
  const st = plainStatus(row);
  const ids = new Set([...row.poles.flatMap(p => row.by_pole[p]), ...row.routers]);
  const pairsHere = S.pairs.map((p, i) => [p, i]).filter(([p]) => p.axes.some(a => a.name === row.name));
  const allTension = pairsHere.length > 0 && pairsHere.every(([p]) => isTension(p)), anyTension = pairsHere.some(([p]) => isTension(p));
  const pairHead = allTension ? 'What has to be weighed between the two sides' : anyTension ? 'Where the two sides meet' : 'Where the two sides collide';
  const fs = S.data.findings.filter(f => f.gems.some(g => ids.has(g)));
  const q = S.q;
  const hit = !q || [...ids].some(i => S.byId.get(i).search.includes(q));
  const holdsBoth = row.routers.filter(i => row.poles.every(p => row.by_pole[p].includes(i)));
  const sides = row.poles.map((p, k) => `<b class="${k ? 'b' : 'a'}">${esc(p)}</b>`).join(' <span class="sub">vs</span> ');
  return `<section class="axisrow ${hit ? '' : 'dim'}">
    <div class="axishead"><h3>${esc(row.question || axisName(row))}</h3>${opts.noLens ? '' : `<button class="chip" data-lens="${esc(row.name)}">Focus on this in the map</button>`}</div>
    <p class="sub">${sides} · ${pill(st.text, st.cls)}</p>
    <h4>${pairHead}</h4>
    ${pairsHere.length ? pairsHere.map(([, i]) => pairCardHtml(i, row.name)).join('') : '<p class="sub">No clash or tension to weigh has been recorded for this question yet.</p>'}
    <h4>What the text offers to decide between them</h4>
    ${row.routers.length ? row.routers.map(routerCard).join('') : '<p class="sub">No gem here is marked as stating a rule for choosing. That records what has been checked, not that the text has none.</p>'}
    ${holdsBoth.length ? `<p class="sub">${holdsBoth.map(i => esc(S.byId.get(i).label)).join(', ')} carr${holdsBoth.length > 1 ? 'y' : 'ies'} both sides in one claim.</p>` : ''}
    ${fs.length ? `<h4>What the audit found</h4><ul class="list">${fs.map(findingLine).join('')}</ul>` : ''}
    ${opts.compact ? '' : `<details><summary class="sub">All ${ids.size} gems on this tension</summary>${row.poles.map((p, k) => `<p class="sub"><b class="${k ? 'b' : 'a'}">${esc(p)}</b></p>${gemList(row.by_pole[p])}`).join('')}</details>`}
  </section>`;
}

/* ---------- views ---------- */
const VIEWS_FOR = ctx => ctx === 'me' ? [['me', 'My principles'], ['graph', 'Map']]
  : PSEUDO.includes(ctx) ? []
  : [['tenets', 'Tenets'], ['outline', 'Rules'], ...(S.data && S.data.axes.length ? [['tensions', 'Situations']] : []), ...(S.data && S.data.findings.length ? [['findings', 'Findings']] : []), ['graph', 'Map']];
const ALL_VIEWS = ['graph', 'me', 'tenets', 'tensions', 'outline', 'findings', 'add', 'search', 'about', 'review', 'decisions'];
const defaultView = ctx => ctx === 'review' ? 'review' : ctx === 'decisions' ? 'decisions' : ctx === 'about' ? 'about' : ctx === 'me' ? 'me' : ctx === 'add' ? 'add' : ctx === 'search' ? 'search' : 'tenets';

function setCtx(ctx, view, keepSel) {
  if (!PSEUDO.includes(ctx) && !schoolList().some(s => s.id === ctx)) ctx = 'me';
  const changed = ctx !== S.ctx;
  S.ctx = ctx;
  S.view = view || (changed || !VIEWS_FOR(ctx).some(v => v[0] === S.view) ? defaultView(ctx) : S.view);
  if (changed) { S.lens = null; S.lensRow = null; S.fSchool = ''; S.userMoved = false; if (!keepSel) { S.sel = null; S.finding = null; S.pair = null; } }
  applyData(scopeData(S.full, ctx));
  renderChrome();
  setView(S.view);
}

function renderChrome() {
  if (!S.full) return;
  const schools = schoolList();
  $('#worlds').innerHTML = `<button class="world about ${S.ctx === 'about' ? 'on' : ''}" data-ctx="about"><b>How it works</b></button>` +
    `<button class="world ${S.ctx === 'me' ? 'on' : ''}" data-ctx="me" style="--wc:${worldColor('me')}"><i class="wdot"></i><b>Me</b><small>my foundation</small></button>` +
    schools.map(s => `<button class="world ${S.ctx === s.id ? 'on' : ''}" data-ctx="${esc(s.id)}" style="--wc:${worldColor(s.id)}"><i class="wdot"></i><b>${esc(s.name.split(',')[0].split(' (')[0])}</b><small>school · ${s.n_gems} gems</small></button>`).join('') +
    `<button class="world rev ${S.ctx === 'review' ? 'on' : ''}" data-ctx="review"><b>Review${S.review ? ' (' + S.review.items.filter(i => !i.sent_back).length + ')' : ''}</b></button>` +
    `<button class="world rev ${S.ctx === 'decisions' ? 'on' : ''}" data-ctx="decisions"><b>Decisions</b></button>` +
    `<button class="world srch ${S.ctx === 'search' ? 'on' : ''}" data-ctx="search"><b>Search texts</b></button>` +
    `<button class="world add ${S.ctx === 'add' ? 'on' : ''}" data-ctx="add"><b>+ Add a school</b></button>`;
  const bar = $('#ctxbar'), wc = worldColor(S.ctx);
  bar.style.setProperty('--wc', wc);
  if (S.ctx === 'me') {
    const nF = S.full.gems.filter(g => g.layer === 'foundation').length, nT = S.full.gems.filter(g => g.layer === 'tenet' && g.grounding !== 'native').length;
    bar.innerHTML = `<div class="ctxmain"><b>You are in: your own foundation.</b> <span class="sub">${nF} principles that hold for any reasoner. ${nT} school tenets from ${schools.length} school${schools.length === 1 ? '' : 's'} rest on them.</span></div>`;
  } else if (S.ctx === 'about') {
    bar.innerHTML = `<div class="ctxmain"><b>How the Mind Palace works.</b> <span class="sub">Why it exists, how the three layers fit together, and what each word means. The numbers are live.</span></div>`;
  } else if (S.ctx === 'review') {
    bar.innerHTML = `<div class="ctxmain"><b>Review my drafts.</b> <span class="sub">Read each against the evidence, then say it holds or send it back. Your check is logged; it never accepts a gem on its own.</span></div>`;
  } else if (S.ctx === 'decisions') {
    bar.innerHTML = `<div class="ctxmain"><b>My decisions.</b> <span class="sub">Predictions written before the outcome, resolved once, scored honestly.</span></div>`;
  } else if (S.ctx === 'search') {
    bar.innerHTML = `<div class="ctxmain"><b>Search every text and principle.</b> <span class="sub">Ranked passages from the source texts and the gems, or exact quotes of up to 25 words you can copy into a rule.</span></div>`;
  } else if (S.ctx === 'add') {
    bar.innerHTML = `<div class="ctxmain"><b>Add a school.</b> <span class="sub">A school is one mind or one book, with its own tenets and rules, resting on your foundation.</span></div>`;
  } else {
    const s = schools.find(x => x.id === S.ctx) || {};
    const used = S.data.gems.filter(g => g.layer === 'foundation').length;
    bar.innerHTML = `<div class="ctxmain"><b>You are in: ${esc(s.name || S.ctx)}.</b> <span class="sub">${esc(s.about || '')}</span></div>
      <div class="path" aria-label="How the layers connect">
        <button class="step" data-ctx="me"><i>1</i> My principles <small>${used} used here</small></button><span class="arr">›</span>
        <button class="step ${S.view === 'tenets' ? 'on' : ''}" data-view="tenets"><i>2</i> ${esc(s.name.split(',')[0].split(' (')[0])} tenets</button><span class="arr">›</span>
        <button class="step ${S.view === 'outline' ? 'on' : ''}" data-view="outline"><i>3</i> ${esc(s.name.split(',')[0].split(' (')[0])} rules</button>
      </div>`;
  }
  $('#subtabs').innerHTML = VIEWS_FOR(S.ctx).map(([v, label]) => `<button role="tab" data-view="${v}" aria-selected="${S.view === v}">${label}</button>`).join('');
  $('#subtabs').hidden = !VIEWS_FOR(S.ctx).length;
}

function setView(v) {
  S.view = v;
  $$('#subtabs button').forEach(b => b.setAttribute('aria-selected', String(b.dataset.view === v)));
  $$('.step[data-view]').forEach(b => b.classList.toggle('on', b.dataset.view === v));
  for (const name of ALL_VIEWS) $('#view-' + name).hidden = name !== v;
  $('#layout').classList.toggle('nocontrols', v !== 'graph');
  renderView();
  if (v === 'graph') { measure(); applyView(); if (!S.userMoved) fit(); }
  writeHash();
}
function renderView() {
  if (!S.data) return;
  if (S.view === 'about') renderAbout();
  else if (S.view === 'review') renderReview();
  else if (S.view === 'decisions') renderDecisions();
  else if (S.view === 'me') renderMe();
  else if (S.view === 'tenets') renderTenets();
  else if (S.view === 'add') renderAdd();
  else if (S.view === 'search') renderSearch();
  else if (S.view === 'tensions') renderTensions();
  else if (S.view === 'outline') renderOutline();
  else if (S.view === 'findings') renderFindings();
}

function renderStats() {
  const d = S.data, ghosts = S.nodes.filter(n => n.ghost).length;
  const parts = [`<span class="stat"><b>${d.gems.length}</b> gems here</span>`, ...(S.ctx === 'me' ? [] : [`<span class="stat"><b>${S.pairs.filter(p => !isTension(p)).length}</b> ${S.pairs.filter(p => !isTension(p)).length === 1 ? 'clash' : 'clashes'}</span>`, `<span class="stat"><b>${S.pairs.filter(isTension).length}</b> to weigh</span>`, `<span class="stat"><b>${d.findings.length}</b> findings</span>`]),
    `<span class="stat ${d.problems.errors.length ? 'bad' : ''}" title="Structural errors such as a missing reference or a quote not found in the source"><b>${d.problems.errors.length}</b> errors</span>`];
  if (ghosts) parts.push(`<span class="stat"><b>${ghosts}</b> pending refs</span>`);
  const sc = schoolList().find(x => x.id === S.ctx);
  if (sc) parts.push(`<span class="stat">${sc.verified ? 'quotes checked against source' : 'source not found: quotes unchecked'}</span>`);
  $('#stats').innerHTML = parts.join('');
}

function evidenceItems(g, ruleNodes) {
  const items = [];
  if (g.quote) items.push({ voice: g.voice === 'summary' ? 'summary' : 'author', text: `“${g.quote}”`, src: schoolName(g.school) + (g.page ? ', p.' + g.page : g.where ? ', ' + g.where : '') });
  for (const r of ruleNodes || []) if (r.g.quote) items.push({ voice: r.g.voice === 'summary' ? 'summary' : 'author', text: `“${r.g.quote}”`, src: r.g.ref + (r.g.page ? ', p.' + r.g.page : '') });
  for (const s of g.support || []) { const [claim, ...src] = s.split(' :: '); items.push({ voice: 'fact', text: claim, src: src.join(' :: ') }); }
  return items;
}
function evidenceHtml(g, ruleNodes) {
  const items = evidenceItems(g, ruleNodes);
  if (!items.length) return '';
  return `<details class="evid"><summary class="sub">Facts and quotes behind it (${items.length})</summary><ul class="evlist">${items.map(i =>
    `<li><span class="evtag ${i.voice}">${i.voice === 'author' ? "author's words" : i.voice === 'summary' ? 'summary of author' : 'fact'}</span> ${esc(i.text)} <span class="sub">${i.src ? '— ' + esc(i.src) : ''}</span></li>`).join('')}</ul></details>`;
}
function credenceHtml(g) {
  const log = (g.credence_log || []).map(x => x.split('|').map(s => s.trim()));
  if (!log.length) return g.layer === 'rule' ? '' : '<h4>Confidence</h4><p class="sub">No credence logged yet. It changes only by a dated entry with a stated basis (tools/annotate.py credence).</p>';
  const [day, p, basis] = log[log.length - 1];
  return `<h4>Confidence</h4><p><b>${esc(p)}</b> as of ${esc(day)} <span class="sub">— ${esc(basis)}</span></p>${log.length > 1 ? `<details class="evid"><summary class="sub">History (${log.length})</summary><ul class="evlist">${log.map(([d, q, b]) => `<li>${esc(d)}: <b>${esc(q)}</b> <span class="sub">${esc(b)}</span></li>`).join('')}</ul></details>` : ''}`;
}
function revisionHtml(g) {
  const out = (g.revises || []).map(x => x.split('::').map(s => s.trim()));
  const by = g.revised_by || [];
  if (!out.length && !by.length) return '';
  return '<h4>Revisions</h4>' + out.map(([id, kind, why]) => `<p>Revises <button class="chip" data-go="${esc(id)}">${esc(id.split('.').slice(-1)[0])}</button> — revised the <b>${esc(kind)}</b>: ${esc(why)}</p>`).join('') +
    by.map(id => `<p>Revised by <button class="chip" data-go="${esc(id)}">${esc(id.split('.').slice(-1)[0])}</button></p>`).join('');
}
const reviewPill = g => {
  if (g.layer === 'rule') return '';
  const who = (g.checked_by || []).map(x => x.split('::')[0].trim()).filter(n => n && n !== 'claude');
  return who.length ? pill('checked by ' + who.join(', '), 'good') : pill('unchecked draft', 'warn');
};
const nm = g => g.name || g.title;
const lt = (label, g) => label === nm(g) ? `<b>${esc(label)}</b>` : `<b>${esc(label)}</b> ${esc(nm(g))}`;
const plainLine = g => g.plain ? `<span class="plainline">${esc(g.plain)}</span>` : '';

const countsLine = (n, noun) => n + ' ' + noun + (n === 1 ? '' : 's');

function renderMe() {
  const root = $('#view-me'), f = S.full;
  const foundation = f.gems.filter(g => g.layer === 'foundation').sort((a, b) => closureFull(b.id).size - closureFull(a.id).size || byNat(a.id, b.id));
  if (!foundation.length) { root.innerHTML = '<div class="empty">No foundation principles yet. Add gems under gems/foundation/.</div>'; return; }
  const tenets = f.gems.filter(g => g.layer === 'tenet');
  const schools = schoolList();
  const native = tenets.filter(g => g.grounding === 'native');
  const q = S.q;
  const rowFor = g => `<li><button data-go="${esc(g.id)}"><b>${esc(nm(g))}</b> <small>${g.grounding === 'native' ? 'native' : 'derived'}</small>${g.doubt ? ' ' + doubtPill(g.doubt) : ''}</button></li>`;
  const block = p => {
    const kids = tenets.filter(g => g.because.includes(p.id));
    const by = schools.map(s => [s, kids.filter(k => k.school === s.id)]).filter(([, k]) => k.length);
    const direct = f.gems.filter(g => g.layer === 'rule' && g.because.includes(p.id));
    const directBy = schools.map(s => [s, direct.filter(r => r.school === s.id)]).filter(([, r]) => r.length);
    const total = closureFull(p.id).size;
    const hit = !q || ((p.name || '') + ' ' + p.title + ' ' + p.prescribes).toLowerCase().includes(q);
    const chips = by.map(([s, k]) => `<span class="schip" style="--wc:${worldColor(s.id)}">${esc(s.name.split(',')[0].split(' (')[0])} · ${countsLine(k.length, 'tenet')}</span>`).join('') +
      directBy.map(([s, r]) => `<span class="schip" style="--wc:${worldColor(s.id)}">${esc(s.name.split(',')[0].split(' (')[0])} · ${countsLine(r.length, 'author rule')}</span>`).join('') || '<span class="sub">no school uses it yet</span>';
    return `<details class="fold ${hit ? '' : 'dim'}">
      <summary><span class="ftitle fname">${esc(nm(p))}${plainLine(p)}</span><span class="fsum">${doubtPill(p.doubt)}${chips}<span class="sub"> · ${total} gems rest on it in all</span></span></summary>
      <div class="fbody">
        <p><b>Formal statement:</b> ${esc(p.title)}</p>
        <p><b>In practice:</b> ${esc(p.prescribes)}</p>
        <p>${voicePill(p)}${pill(lab('evidence', p.evidence), 'good')}${p.falsifier ? pill('says what would prove it wrong', 'good') : ''}</p>
        <h4>Why it holds (extended readings)</h4><ul>${(p.readings || []).map(r => `<li>${esc(r)}</li>`).join('')}</ul>
        ${evidenceHtml(p, [])}
        <h4>What would prove it wrong</h4><p>${esc(p.falsifier)}</p>
        <h4>Tenets that rest on it</h4>
        ${by.map(([s, k]) => `<div class="byschool"><button class="chip schoolgo" style="--wc:${worldColor(s.id)}" data-ctx="${esc(s.id)}">${esc(s.name)} →</button><ul class="list">${k.map(rowFor).join('')}</ul></div>`).join('') || '<p class="sub">None yet.</p>'}
        ${directBy.length ? '<h4>Author rules that rest on it directly</h4>' + directBy.map(([s, r]) => `<div class="byschool"><button class="chip schoolgo" style="--wc:${worldColor(s.id)}" data-ctx="${esc(s.id)}">${esc(s.name)} →</button><ul class="list">${r.map(g => `<li><button data-go="${esc(g.id)}"><b>${esc(g.ref)}</b> ${esc(g.title)}</button></li>`).join('')}</ul></div>`).join('') : ''}
        <p><button class="chip" data-gem="${esc(p.id)}">Open details</button></p>
      </div>
    </details>`;
  };
  root.innerHTML = `<h2 class="pageh">My principles</h2>
    <p class="sub">The few principles that hold whichever school you follow. Each school's tenets rest on them. Click a principle to see why it holds and which tenets rest on it; click a school to go there.</p>
    ${foundation.map(block).join('')}
    ${native.length ? `<details class="fold"><summary><span class="ftitle">Not derived from my principles</span><span class="fsum"><span class="sub">${countsLine(native.length, 'native tenet')}: school commitments I have not derived</span></span></summary><div class="fbody"><ul class="list">${native.map(g => `<li><button data-go="${esc(g.id)}"><b>${esc(g.title)}</b> <small>${esc(schoolName(g.school))}</small></button></li>`).join('')}</ul></div></details>` : ''}`;
}

const ABOUT_WHY = [
  ['Too many principles to hold in your head', 'Tenets: the dozen or so ideas that explain a school’s many rules. Learn a school from ten sentences and drill down only when you need to.'],
  ['Authors cannot be compared directly', 'A foundation of my own. Every school is read against it, and schools meet only through it, so “Dalio vs Buffett” becomes “how does each relate to the same ground”.'],
  ['Tensions are buried in prose', 'Each claim is a small structured record: a condition, a prescription and the named tension it sits on, so the tensions between claims can be listed and checked. Whether two claims really clash is a judgment, tested against the source by a reader who did not write it.'],
  ['Claims that can never be wrong', 'Every empirical claim says what would prove it wrong, and what that test assumes. A claim with no falsifier is flagged, not hidden.'],
  ['Blurring the author with my interpretation', 'Three voices, badged everywhere: the author’s words (a checked quote and a page), my reading, and my own. Anything shown as the author’s is a verified quotation.'],
  ['Principles that feel right but do not help me decide', 'A ledger of my own predictions with probabilities, written before the outcome and scored after, so I learn which principles earn their keep.'],
];
const ABOUT_WORDS = [
  ['Gem', 'One claim in one markdown file. Everything in the palace is a gem.'],
  ['Foundation principle', 'One of my own meta principles, true for any reasoner. It has a short name, a plain one-liner, a formal statement and a falsifier.'],
  ['Tenet', 'A school’s meta principle, in my reading. Derived means it rests on my foundation and says why; native means it is the school’s own commitment and says why it is not derivable.'],
  ['Rule', 'The school’s own concrete principle: a paraphrase, a quote of 25 words or fewer, and a page.'],
  ['School', 'A mind being studied, with its own tenets and rules. It relies only on itself and the foundation.'],
  ['Tension', 'A named variable where two gems pull opposite ways, shown as the plain question a reader would ask.'],
  ['Clash', 'Two passages that cannot both be followed by one actor. It sits on opposite sides of a shared question, with the reason. Rare: most apparent clashes turn out to be a trade-off or two halves of one piece of advice.'],
  ['Tension to weigh', 'Two passages that can both be followed but pull different ways, so a practitioner has to weigh them. The reason says what must be weighed and whether the author gives a rule for choosing.'],
  ['Falsifier', 'What would show a claim wrong. Beside it: what that test assumes, and the evidence that would defeat the test itself.'],
  ['Status', 'Proposed, accepted or superseded. Accepted needs a credence, a reopen condition and a check by someone other than the drafter. Today everything is a draft.'],
  ['Credence', 'A dated, reasoned probability for a gem, only ever recorded with its basis.'],
  ['Finding', 'An audit result about a school: a contradiction, an unrouted tension, an unfalsifiable or circular claim. It carries the author’s strongest reply and a suggested improvement.'],
  ['Ledger', 'My real predictions with a probability, scored after the outcome. It gives no verdict until 10 are resolved.'],
  ['Voice', 'Whose words a text is: the author’s, my reading, or my own.'],
];
const ABOUT_TOOLS = [
  ['Find a text', 'ingest.py', 'Fetches a page, PDF or text into the gitignored sources folder and indexes it. A new school starts here.'],
  ['Search everything', 'search.py', 'A local keyword index (SQLite full-text search, ranked by BM25, with word stemming) over every source passage and every gem. Each passage keeps its page. It answers \u201cdo we already have this?\u201d in a fraction of a second and refreshes itself when a file changes.'],
  ['Find an exact quote', 'search.py --quote', 'Returns word-for-word spans of 25 words or fewer, each checked against the source file. A quote typed by hand can be wrong; one the index returned is verbatim by construction.'],
  ['Write a rule from a quote', 'addrule.py', 'Turns a found quote into a rule under a tenet, so the author\u2019s words are never retyped.'],
  ['Check everything', 'gems.py check, verify.sh', 'Verifies structure, layers, every quote and every page against its source, then runs the tests. Run before every commit.'],
  ['Score my own calls', 'ledger.py', 'Logs predictions before the outcome, resolves them once, and scores them with Brier and calibration.'],
  ['Review my drafts', 'Review tab', 'Shows each unchecked draft with its evidence next to it: the ones I am unsure about first, then the ones the most other gems rest on. A verdict records a second-reader check or sends the draft back with a reason, and is logged with what the rubric flagged and how sure I said I was. It never accepts a gem.'],
  ['Log a decision', 'Decisions tab', 'Writes a prediction before the outcome is known and resolves it once. There is no edit and no delete.'],
];
const ABOUT_CHAIN = ['foundation.survival', 'berkshire.tenets.avoid-ruin', 'berkshire.rules.buffett-avoid-leverage-and-ruin'];

function epistemologyHtml() {
  const R = S.rubric;
  if (!R || !R.criteria || !R.criteria.length) return '';
  const by = new Map();
  const add = (id, text) => { if (!by.has(id)) by.set(id, []); by.get(id).push(text); };
  for (const c of R.criteria) for (const id of c.rests_on || []) add(id, c.title);
  for (const m of R.mechanisms || []) for (const id of m.rests_on || []) add(id, m.what);
  const rows = [...by.entries()].map(([id, items]) => [S.fullById.get(id), items]).filter(([g]) => g).sort((x, y) => y[1].length - x[1].length);
  if (!rows.length) return '';
  return `<h3>Epistemology is the method</h3>
    <p class="sub">Epistemology asks what counts as knowing and how to earn it. The palace holds its own gems to those standards, so a good gem is not a matter of taste: every criterion below rests on a principle in my foundation. This mapping is my reading, a draft for review.</p>
    <div class="eprows">${rows.map(([g, items]) => `<div class="eprow"><button class="chip" data-go="${esc(g.id)}"><b>${esc(nm(g))}</b></button><span class="sub">${esc(g.plain || '')}</span><span class="epgov">${items.map(esc).join(' · ')}</span></div>`).join('')}</div>
    <p class="sub">In Lakatos\u2019s terms the foundation is the fixed core and the rubric, lint and skills are the revisable belt around it. The review loop and the ledger decide whether a change is progress. Two limits: epistemology does not tell us facts about the world, only how to earn belief about them, so the empirical part is the outcomes the ledger records; and the layering (foundation, tenets, rules) quietly takes the foundationalist side of a live dispute, with the contact-with-the-world check as its answer to coherentism.</p>`;
}

function rubricHtml() {
  const R = S.rubric;
  if (!R || !R.criteria || !R.criteria.length) return '';
  const src = x => { const g = S.fullById.get(x.source); return g ? `from <button class="chip" data-go="${esc(g.id)}">${esc(nm(g))}</button>` : x.source === 'constructed' ? 'illustrative' : esc(x.source); };
  return `<h3>Good gem, bad gem</h3>
    <p class="sub">What a good gem looks like, one criterion at a time (rubric version ${esc(R.version)}). A script flags the ones it can check; the rest need a person. Reviewers send drafts back against these criteria, and that log is how the rubric gets better. Examples marked illustrative are made up to show the mistake.</p>
    <div class="rubric">${R.criteria.map(c => `<div class="rcrit"><div class="rhead"><b>${esc(c.title)}</b><span class="sub">for ${esc((c.applies || []).map(a => a === 'foundation' ? 'my principles' : a + 's').join(', '))}</span>${pill(c.check === 'mechanical' ? 'a script checks it' : 'needs a person', '')}</div>
      <p>${esc(c.why)}</p>
      ${(c.rests_on || []).length ? `<p class="sub">Rests on: ${c.rests_on.map(id => { const g = S.fullById.get(id); return g ? `<button class="chip" data-go="${esc(id)}">${esc(nm(g))}</button>` : ''; }).join(' ')}</p>` : ''}
      <div class="gb"><div class="good"><small>Good · ${src(c.good)}</small><p>${esc(c.good.text)}</p></div>
      <div class="bad"><small>Bad · ${src(c.bad)}</small><p>${esc(c.bad.text)}</p><p class="sub">${esc(c.bad.why)}</p></div></div></div>`).join('')}</div>`;
}

function renderAbout() {
  const root = $('#view-about'), f = S.full;
  const by = l => f.gems.filter(g => g.layer === l);
  const found = by('foundation'), tenets = by('tenet'), rules = by('rule');
  const nNative = tenets.filter(g => g.grounding === 'native').length;
  const schools = schoolList();
  const directRules = rules.filter(r => r.because.some(b => b.startsWith('foundation.'))).length;
  const layerRow = (cls, name, count, text, voice, open) => `<div class="alayer l-${cls}">
      <div class="ahead"><b>${name}</b><span class="acount">${count}</span>${voicePill({ voice })}</div>
      <p>${text}</p>${open || ''}</div>`;
  const chain = ABOUT_CHAIN.map(id => f.gems.find(g => g.id === id)).filter(Boolean);
  const chainLabel = ['Foundation', 'Tenet (my reading)', 'Rule (the author’s words)'];
  const chainHtml = chain.length === ABOUT_CHAIN.length ? `<h3>One chain, end to end</h3>
    <p class="sub">A real path from the bottom layer to an author’s words. Click any step to open it.</p>
    <div class="achain">${chain.map((g, i) => `<button class="astep" data-go="${esc(g.id)}"><small>${chainLabel[i]}</small><b>${esc(nm(g))}</b><span>${g.layer === 'rule' ? '“' + esc(g.quote) + '”' : esc(g.plain || g.title)}</span></button>${i < chain.length - 1 ? '<span class="aarrow" aria-hidden="true">→</span>' : ''}`).join('')}</div>
    <p class="sub">The foundation principle sits at the bottom. If it were wrong, everything above it would be shaky.</p>` : '';
  root.innerHTML = `<div class="about">
    <h2 class="pageh">How the Mind Palace works</h2>
    <p class="lede">It turns other people’s principles into small claims you can check, compares them on common ground (my own foundation), and keeps the author’s words apart from my interpretation of them.</p>

    ${epistemologyHtml()}

    <h3>The shape: three layers</h3>
    <p class="sub">Every gem lives in exactly one layer. Each layer rests on the one below it, never on the one above.</p>
    ${layerRow('rule', 'Rules', countsLine(rules.length, 'rule'), 'The author’s own principles: a paraphrase, a short quote and a page, checked word for word against the source.' + (directRules ? ' ' + countsLine(directRules, 'rule') + ' rest directly on a foundation principle, where the author’s words state it.' : ''), 'author')}
    <div class="arests">rest on ↓</div>
    ${layerRow('tenet', 'Tenets', countsLine(tenets.length, 'tenet') + ' in ' + countsLine(schools.length, 'school'), `The dozen or so ideas that explain a school’s rules. My reading, so every one is a draft for review. ${tenets.length - nNative} derived from my foundation, ${nNative} native to their school.`, 'reading')}
    <div class="arests">rest on ↓</div>
    ${layerRow('foundation', 'Foundation', countsLine(found.length, 'principle'), 'My own principles, true for any reasoner. Every school rests on them, and schools meet only through them. A contested position stays inside a school, because the foundation should not pretend a live dispute is settled.', 'mine', '<p><button class="chip" data-ctx="me">Open my principles →</button></p>')}

    ${chainHtml}

    <h3>Why it is built this way</h3>
    <div class="agrid">${ABOUT_WHY.map(([p, a]) => `<div class="acard"><small>The problem</small><b>${esc(p)}</b><small>What the palace does</small><p>${esc(a)}</p></div>`).join('')}</div>

    <h3>The tools behind it</h3>
    <p class="sub">Scripts decide anything a script can decide: structure, search, quotes, scores. No model is used for these. Model effort is spent only on judgments a script cannot make, such as what a principle means or whether two passages really clash, and those are marked as drafts. Search is keyword retrieval, not an AI that writes answers: a quote has to be word for word, so retrieval that cannot invent text is the right tool.</p>
    <div class="agrid">${ABOUT_TOOLS.map(([t, cmd, d]) => `<div class="acard"><b>${esc(t)}</b><code>${esc(cmd)}</code><p>${esc(d)}</p></div>`).join('')}</div>
    <p class="sub">The explorer can write in exactly two ways: review verdicts and the decisions ledger. Both only append, both go through the same scripts as the command line, and both need a token that exists only while the server runs. Everything else here is read-only.</p>
    ${rubricHtml()}

    <h3>The words used here</h3>
    <dl class="awords">${ABOUT_WORDS.map(([t, d]) => `<div><dt>${esc(t)}</dt><dd>${esc(d)}</dd></div>`).join('')}</dl>

    <h3>Where to go next</h3>
    <p><button class="chip" data-ctx="me">My principles</button> ${schools.map(s => `<button class="chip schoolgo" style="--wc:${worldColor(s.id)}" data-ctx="${esc(s.id)}">${esc(s.name.split(',')[0].split(' (')[0])}</button>`).join(' ')} <button class="chip" data-ctx="search">Search the texts</button></p>
  </div>`;
}

function renderTenets() {
  const root = $('#view-tenets'), d = S.data, s = schoolList().find(x => x.id === S.ctx) || {};
  const refNum = n => Number(String(n.g.ref).split(' ').pop()) || 0;
  const tenets = d.gems.filter(g => g.layer === 'tenet').map(g => S.byId.get(g.id)).sort((a, b) => refNum(a) - refNum(b));
  const rules = d.gems.filter(g => g.layer === 'rule');
  if (!tenets.length) { root.innerHTML = '<div class="empty">This school has no tenets yet. Add gems under gems/' + esc(S.ctx) + '/tenets/ (each rests on one of your principles, or is marked native).</div>'; return; }
  const derived = tenets.filter(n => n.g.grounding !== 'native'), native = tenets.filter(n => n.g.grounding === 'native');
  const usage = new Map();
  for (const n of derived) for (const b of n.g.because) { const p = S.byId.get(b); if (p && p.g && p.g.layer === 'foundation') usage.set(b, (usage.get(b) || 0) + 1); }
  const usageLine = [...usage].map(([id, n]) => `<button class="chip" data-gem="${esc(id)}">${esc(S.byId.get(id).g.ref)} · ${countsLine(n, 'tenet')}</button>`).join(' ');
  const q = S.q;
  const reliers = id => [...S.rev.get(id)].map(i => S.byId.get(i)).filter(n => n && n.g && n.g.layer === 'rule').sort((a, b) => byNat(a.id, b.id));
  const o = (d.outline || {})[S.ctx];
  const row = c => {
    const rs = reliers(c.id), slug = c.id.split('.').pop();
    const placedItems = o ? o.items.filter(i => i.placement && i.placement.primary === slug && i.level !== 'sub') : [];
    const via = c.g.because.map(b => S.byId.get(b)).filter(n => n && n.g && n.g.layer === 'foundation');
    const nat = c.g.grounding === 'native';
    const hit = !q || ((c.g.name || '') + ' ' + c.g.title + ' ' + c.g.prescribes).toLowerCase().includes(q);
    const written = new Set(rs.map(r => r.id));
    const gid = i => S.ctx + '.rules.' + i.ref.replace(':', '.');
    const list = placedItems.length
      ? `<ul class="list placed">${placedItems.map(i => { const w = written.has(gid(i)), split = i.placement.agreement !== '3/3', label = i.ref.replace(':', ' ') + (i.title ? '  ' + i.title : '');
          return `<li>${w ? `<button data-gem="${esc(gid(i))}"><b>${esc(label)}</b> <small>written as a gem</small></button>` : `<span class="plain">${esc(label)}</span>`}${split ? ' <small>(judges split)</small>' : ''}</li>`; }).join('')}</ul>`
      : gemList(rs.map(r => r.id));
    const ruleCount = placedItems.length ? `${placedItems.length} book principles · ${rs.length} written` : countsLine(rs.length, 'rule');
    return `<details class="fold tenetrow ${hit ? '' : 'dim'} ${nat ? 'native' : ''}">
      <summary><span class="ftitle fname">${esc(nm(c.g))}${plainLine(c.g)}</span>
        <span class="fsum">${doubtPill(c.g.doubt)}${nat ? pill('native', 'warn') : via.map(v => `<span class="schip" style="--wc:#2f61d5">${esc(v.g.ref)}</span>`).join('')}<span class="sub"> · ${ruleCount}</span></span></summary>
      <div class="fbody">
        <p><b>Formal statement:</b> ${esc(c.g.title)}</p>
        <p>${voicePill(c.g)}</p>
        ${evidenceHtml(c.g, rs)}
        <p class="why"><b>${nat ? 'Why it is not derived from my principles.' : 'Why it follows from my principles (my reasoning).'}</b> ${esc(c.g.body || c.g.prescribes)}</p>
        <p><b>In practice:</b> ${esc(c.g.prescribes)}</p>
        <p>${via.map(v => `<button class="chip" data-gem="${esc(v.id)}">Rests on: ${esc(v.g.ref)}</button>`).join(' ')} <button class="chip" data-gem="${esc(c.id)}">Open details</button></p>
        ${list ? `<h4>Rules that follow from it</h4>${list}` : '<p class="sub">No rules under this tenet yet.</p>'}
      </div></details>`;
  };
  root.innerHTML = `<h2 class="pageh">${esc(s.name || S.ctx)}: tenets</h2>
    <p class="sub"><b>Tenets are my reading</b> of the ideas that explain this school's rules; the author did not state them this way. Each rule below them is the author's own words. The ${countsLine(tenets.length, 'idea')} that explain this school's ${rules.length ? countsLine(rules.length - rules.filter(r => r.because.some(b => b.startsWith('foundation.'))).length, 'rule') + ' written so far' : 'rules'}${rules.some(r => r.because.some(b => b.startsWith('foundation.'))) ? ' (' + rules.filter(r => r.because.some(b => b.startsWith('foundation.'))).length + ' more rest directly on my principles)' : ''}. ${derived.length} derived from my principles${native.length ? ', ' + native.length + ' native to the school' : ''}. Rules that rest directly on one of my principles are listed under that principle in the Rules tab.
      Source: ${s.verified ? 'quotes checked against the local source text' : 'no local source text found: quotes unchecked'}.</p>
    ${usageLine ? `<p class="sub">Rest on my principles: ${usageLine}</p>` : ''}
    ${tenets.map(row).join('')}`;
}

const SS = { q: '', mode: 'search', kind: '', school: '', res: null, busy: false };
function renderSearch() {
  const root = $('#view-search');
  const schools = (S.full.schools || []).filter(s => s.id !== 'foundation');
  const hl = s => esc(s).replace(/\[/g, '<mark>').replace(/\]/g, '</mark>');
  const rows = !SS.res ? '' : !SS.res.length ? '<div class="empty">No matches.</div>' : SS.mode === 'quote'
    ? `<ul class="list">${SS.res.map((r, i) => `<li class="qres"><span class="sub">${esc(r.school)}/${esc(r.name)}${r.page ? ' · p.' + esc(r.page) : ''} · ${r.words} words · match ${r.score.toFixed(2)}</span><div class="qtext">“${esc(r.quote)}”</div><button class="chip" data-copyq="${i}">Copy quote</button></li>`).join('')}</ul>`
    : `<ul class="list">${SS.res.map(r => r.kind === 'gem'
      ? `<li><button data-go="${esc(r.name)}"><span class="evtag fact">gem</span> <b>${esc(r.school)}</b> ${hl(r.snippet)}</button></li>`
      : `<li class="sres"><span class="evtag author">text</span> <b>${esc(r.school)}/${esc(r.name)}</b>${r.loc ? ' <small>p.' + esc(r.loc) + '</small>' : ''}<div>${hl(r.snippet)}</div></li>`).join('')}</ul>`;
  root.innerHTML = `<h2 class="pageh">Search texts</h2>
    <div class="sbar"><input id="sq" type="search" placeholder="e.g. margin of safety, or words you remember from a passage" value="${esc(SS.q)}" autocomplete="off">
      <select id="smode"><option value="search" ${SS.mode === 'search' ? 'selected' : ''}>Ranked passages</option><option value="quote" ${SS.mode === 'quote' ? 'selected' : ''}>Exact quotes (≤ 25 words)</option></select>
      <select id="sschool"><option value="">All schools</option>${schools.map(s => `<option value="${esc(s.id)}" ${SS.school === s.id ? 'selected' : ''}>${esc(s.name)}</option>`).join('')}</select>
      <select id="skind"><option value="">Texts and gems</option><option value="source" ${SS.kind === 'source' ? 'selected' : ''}>Texts only</option><option value="gem" ${SS.kind === 'gem' ? 'selected' : ''}>Gems only</option></select>
      <button class="chip" id="sgo">Search</button></div>
    <p class="sub">${SS.busy ? 'Searching…' : SS.res ? SS.res.length + ' result' + (SS.res.length === 1 ? '' : 's') : 'Matches come from the local index, which refreshes itself when a text or gem changes. Exact quotes are checked against the source text.'}</p>
    ${rows}`;
  const go = async () => {
    SS.q = $('#sq').value.trim(); SS.mode = $('#smode').value; SS.school = $('#sschool').value; SS.kind = $('#skind').value;
    if (!SS.q) { SS.res = null; renderSearch(); return; }
    SS.busy = true; renderSearch();
    const url = (SS.mode === 'quote' ? '/api/quote' : '/api/search') + '?q=' + encodeURIComponent(SS.q) + (SS.school ? '&school=' + encodeURIComponent(SS.school) : '') + (SS.kind && SS.mode !== 'quote' ? '&kind=' + SS.kind : '');
    try { SS.res = (await (await fetch(url)).json()).results; } catch (_) { SS.res = []; }
    SS.busy = false; renderSearch();
    const el = $('#sq'); if (el) { el.focus(); el.setSelectionRange(el.value.length, el.value.length); }
  };
  $('#sgo').onclick = go;
  $('#sq').onkeydown = e => { if (e.key === 'Enter') go(); };
  ['smode', 'sschool', 'skind'].forEach(id => { $('#' + id).onchange = () => { if ($('#sq').value.trim()) go(); }; });
  $$('[data-copyq]', root).forEach(b => { b.onclick = () => { try { navigator.clipboard.writeText(SS.res[Number(b.dataset.copyq)].quote); b.textContent = 'Copied'; } catch (_) { /* clipboard unavailable */ } }; });
}

/* ---------- write paths: review verdicts and the decision ledger (append-only, guarded by a per-run token) ---------- */
S.skipped = new Set(); S.openCards = new Set(); S.rdraft = {}; S.draft = { principles: [] }; S.sendback = null; S.resolving = null; S.review = null; S.ledger = null; S.rubric = { version: 0, criteria: [] }; S.token = '';

async function loadExtras() {
  const get = async url => { try { const r = await fetch(url, { cache: 'no-store' }); return r.ok ? await r.json() : null; } catch (_) { return null; } };
  const [rv, lg, rb] = await Promise.all([get('/api/review'), get('/api/ledger'), get('/api/rubric')]);
  if (rv) S.review = rv;
  if (lg) S.ledger = lg;
  if (rb) S.rubric = rb;
}

async function mpPost(path, body) {
  for (let attempt = 0; attempt < 2; attempt++) {
    if (!S.token || attempt) S.token = (await (await fetch('/api/token', { cache: 'no-store' })).json()).token;
    const r = await fetch(path, { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-MP-Token': S.token }, body: JSON.stringify(body) });
    const j = await r.json().catch(() => ({ error: 'The server sent something unreadable.' }));
    if (r.status === 403 && attempt === 0 && /token/.test(j.error || '')) continue;
    if (!r.ok) throw new Error(j.error || r.statusText);
    return j;
  }
  throw new Error('Could not get permission to write.');
}

function toast(msg, bad) {
  let t = $('#toast');
  if (!t) { t = document.createElement('div'); t.id = 'toast'; t.setAttribute('role', 'status'); document.body.appendChild(t); }
  t.textContent = msg; t.className = 'toast ' + (bad ? 'bad' : 'good'); t.hidden = false;
  clearTimeout(toast.h); toast.h = setTimeout(() => { t.hidden = true; }, bad ? 7000 : 3500);
}
const storedReviewer = () => { try { return localStorage.getItem('mp_reviewer') || ''; } catch (_) { return ''; } };
const reviewerName = () => (S.review && S.review.reviewer) || S.reviewerName || storedReviewer();
const critOf = id => (S.rubric.criteria || []).find(c => c.id === id);
const todayLocal = () => { const d = new Date(); return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); };

/* ---------- Review queue ---------- */
const KIND_LABEL = { foundation: 'My principle', tenet: 'Tenet', finding: 'Audit finding' };

function reviewCard(it, first) {
  const rd = S.rdraft[it.id] || (S.rdraft[it.id] = {});
  const open = S.openCards.has(it.id) || (first && !S.openCards.has('closed:' + it.id));
  const flags = (it.lint || []).map(id => { const c = critOf(id); return `<span class="pill warn" title="May fall short on: ${esc(c ? c.title + '. ' + c.why : id)}">⚠ ${esc(c ? c.title : id)}</span>`; }).join('');
  const kindPill = pill(KIND_LABEL[it.kind] + (it.kind === 'tenet' && it.grounding ? ' · ' + it.grounding : ''), '');
  const rules = it.rules.length ? `<h4>The author's words under it (${it.rules.length}${it.rules_total > it.rules.length ? ' of ' + it.rules_total : ''}) — does the tenet really follow from these?</h4>
      <ul class="list">${it.rules.map(r => `<li><button data-go="${esc(r.id)}"><b>${esc(r.ref)}</b> ${esc(r.title)}<span class="q">“${esc(r.quote)}”</span></button></li>`).join('')}</ul>` : '';
  const restsOn = it.rests_on.length ? `<h4>${it.kind === 'finding' ? 'About' : 'Rests on'}</h4><p>${it.rests_on.map(x => `<button class="chip" data-go="${esc(x.id)}">${esc(x.name)}</button>`).join(' ')}</p>` : '';
  const who = reviewerName();
  const dis = who ? '' : ' disabled';
  const sb = S.sendback === it.id;
  const reasonOpts = (S.rubric.criteria || []).map(c => `<option value="${esc(c.id)}" ${rd.reason === c.id ? 'selected' : ''}>${esc(c.title)}</option>`).join('') + `<option value="other" ${rd.reason === 'other' ? 'selected' : ''}>Something else</option>`;
  return `<details class="fold rcard ${it.sent_back ? 'sentback' : ''}" data-card="${esc(it.id)}" ${open ? 'open' : ''}>
    <summary><span class="ftitle fname">${esc(it.name)}<span class="plainline">${esc(it.kind === 'finding' ? short(it.plain, 140) : it.plain)}</span></span>
      <span class="fsum">${kindPill}${pill(it.blast + (it.blast === 1 ? ' gem rests' : ' gems rest') + ' on it', '')}${it.sent_back ? pill('sent back', 'bad') : ''}${doubtPill(it.doubt)}${flags}</span></summary>
    <div class="fbody">
      ${doubtLine(it.doubt)}
      ${it.sent_back ? `<p class="sbnote"><b>Sent back${it.sent_back.reviewer ? ' by ' + esc(it.sent_back.reviewer) : ''}:</b> ${esc(it.sent_back.note)}${it.sent_back.reason && it.sent_back.reason !== 'other' ? ' <span class="sub">(' + esc((critOf(it.sent_back.reason) || { title: it.sent_back.reason }).title) + ')</span>' : ''}</p>` : ''}
      ${it.kind === 'finding' ? `<p><b>Strongest reply to it:</b> ${esc(it.plain)}</p><p><b>Suggested improvement (mine, not the author's):</b> ${esc(it.title)}</p>` : `<p><b>Formal statement:</b> ${esc(it.title)}</p>`}
      ${it.falsifier ? `<h4>What would prove it wrong</h4><p>${esc(it.falsifier)}</p>` : ''}
      ${it.assumes.length ? `<h4>What that test assumes</h4><ul>${it.assumes.map(a => `<li>${esc(a)}</li>`).join('')}</ul>` : ''}
      ${restsOn}${rules}
      ${flags ? `<h4>The rubric thinks this may fall short on (a script's guess, not a verdict)</h4><p>${(it.lint || []).map(id => { const c = critOf(id); return `<span class="pill warn">⚠ ${esc(c ? c.title : id)}</span> <span class="sub">${esc(c ? c.why : '')}</span>`; }).join('<br>')}</p>` : ''}
      <div class="ractions">
        <input type="text" class="rnote" data-draft="rn:${esc(it.id)}" maxlength="300" placeholder="What did you check? (optional)" value="${esc(rd.note || '')}" aria-label="What did you check?">
        <button class="primary" data-act="checked" data-id="${esc(it.id)}"${dis}>I have checked this</button>
        <button data-act="sendback-open" data-id="${esc(it.id)}"${dis}>Send back…</button>
        <button data-act="skip" data-id="${esc(it.id)}">Skip</button>
      </div>
      <p class="sub">“Checked” records you as the second reader. It does not accept the gem: accepting also needs a credence and a reopen condition, which are the owner's.</p>
      ${sb ? `<div class="sendform"><label>What is wrong with it?<select data-draft="rr:${esc(it.id)}"><option value="">Choose…</option>${reasonOpts}</select></label>
        <label>Tell the drafter what to fix<textarea data-draft="rb:${esc(it.id)}" rows="3" maxlength="1000" placeholder="Required">${esc(rd.bnote || '')}</textarea></label>
        <div><button class="primary" data-act="sendback" data-id="${esc(it.id)}">Send back</button> <button data-act="sendback-cancel">Cancel</button></div></div>` : ''}
    </div>
  </details>`;
}

function renderReview() {
  const root = $('#view-review'), R = S.review;
  if (!R) { root.innerHTML = '<div class="empty">Could not load the review queue.</div>'; return; }
  const items = R.items.filter(i => !S.skipped.has(i.id));
  const fresh = items.filter(i => !i.sent_back), back = items.filter(i => i.sent_back);
  const who = reviewerName();
  const nameBox = who ? `<p class="sub">Reviewing as <b>${esc(who)}</b>.</p>` : `<div class="sendform"><label>Your name (recorded with each verdict; the drafter, claude, cannot check its own work)<input type="text" id="rname" maxlength="60" value="${esc(S.reviewerName || '')}"></label><div><button class="primary" data-act="setname">Save name</button></div></div>`;
  root.innerHTML = `<h2 class="pageh">Review queue</h2>
    <p class="sub">These are my drafts. Nothing counts as checked until someone other than the drafter has read it against the evidence. The ones I am unsure about come first, least sure first, then the ones the most other gems rest on. Every verdict is logged, with what the rubric flagged and how sure I said I was, so the rubric and my own confidence can learn from your corrections.</p>
    ${nameBox}
    <p class="sub">${countsLine(fresh.length, 'draft')} waiting${back.length ? ', ' + back.length + ' sent back' : ''}${S.skipped.size ? ` · <button class="chip" data-act="unskip">${S.skipped.size} skipped, show them</button>` : ''}.</p>
    ${fresh.length ? fresh.map((it, i) => reviewCard(it, i === 0)).join('') : '<div class="empty">Nothing is waiting for a first check.</div>'}
    ${back.length ? `<h3 class="rsep">Sent back, waiting for the drafter</h3>${back.map(it => reviewCard(it, false)).join('')}` : ''}`;
}

async function reviewVerdict(id, verdict) {
  const rd = S.rdraft[id] || {};
  const body = { gem: id, verdict };
  if (!(S.review && S.review.reviewer)) body.reviewer = reviewerName();
  if (verdict === 'checked') body.note = rd.note || '';
  else { body.reason = rd.reason || ''; body.note = rd.bnote || ''; }
  if (verdict === 'sent_back' && (!body.reason || !body.note.trim())) { toast('Pick what is wrong and say what to fix.', true); return; }
  try {
    const j = await mpPost('/api/review', body);
    S.review = j.review; delete S.rdraft[id]; S.sendback = null;
    toast(verdict === 'checked' ? 'Recorded: you checked it. It is still a draft until accepted.' : 'Sent back, with your note.');
    renderChrome(); renderReview();
  } catch (e) { toast(e.message, true); }
}

/* ---------- Decisions (ledger) ---------- */
const pctText = p => Math.round(p * 1000) / 10 + '%';
const principleOptions = () => (S.full ? S.full.gems.filter(g => g.layer === 'foundation' || g.layer === 'tenet') : [])
  .sort((a, b) => (a.layer === b.layer ? 0 : a.layer === 'foundation' ? -1 : 1) || a.school.localeCompare(b.school) || nm(a).localeCompare(nm(b)));
const pName = id => { const g = S.fullById.get(id); return g ? nm(g) : id; };

function ledgerEntry(e, open) {
  const days = e.days_left;
  const due = open && days != null ? (days < 0 ? pill('overdue by ' + (-days) + (days === -1 ? ' day' : ' days'), 'bad') : days <= 14 ? pill(days === 0 ? 'due today' : 'due in ' + days + (days === 1 ? ' day' : ' days'), 'warn') : '') : '';
  const out = !open ? pill(e.outcome === 'yes' ? 'It happened' : 'It did not happen', e.outcome === 'yes' ? 'good' : 'bad') : '';
  const right = !open ? ((e.p >= 0.5) === (e.outcome === 'yes') ? pill('right call', 'good') : pill('wrong call', 'bad')) : '';
  const rs = S.resolving && S.resolving.id === e.id;
  return `<div class="lentry">
    <div class="lhead"><b>${esc(e.claim)}</b></div>
    <div class="lmeta">${pill('I said ' + pctText(e.p), '')}${open ? pill('resolve by ' + e.resolve_by, '') : pill('resolved ' + e.resolved_on, '')}${due}${out}${right}${e.domain && e.domain !== 'general' ? pill(e.domain, '') : ''}</div>
    <p class="sub"><b>Judged by:</b> ${esc(e.criteria)}</p>
    <p>${e.principles.map(p => `<button class="chip" data-go="${esc(p)}">${esc(pName(p))}</button>`).join(' ')}</p>
    ${e.why ? `<p class="sub">${esc(e.why)}</p>` : ''}
    ${open ? (rs ? `<div class="sendform"><p><b>${S.resolving.outcome === 'yes' ? 'It happened' : 'It did not happen'}.</b> This is final: a resolution is written once and never edited.</p>
        <input type="text" maxlength="500" data-draft="resnote" placeholder="Note (optional)" value="${esc(S.draft.resnote || '')}" aria-label="Note">
        <div><button class="primary" data-act="resolve-confirm">Confirm</button> <button data-act="resolve-cancel">Cancel</button></div></div>`
      : `<div class="ractions"><button data-act="resolve" data-id="${esc(e.id)}" data-outcome="yes">It happened</button> <button data-act="resolve" data-id="${esc(e.id)}" data-outcome="no">It did not happen</button></div>`) : ''}
  </div>`;
}

function renderDecisions() {
  const root = $('#view-decisions'), L = S.ledger;
  if (!L) { root.innerHTML = '<div class="empty">Could not load the ledger.</div>'; return; }
  const d = S.draft, opts = principleOptions();
  const chosen = new Set(d.principles);
  const groupsHtml = [['My principles', opts.filter(g => g.layer === 'foundation')]].concat(schoolList().map(s => [s.name.split(',')[0].split(' (')[0] + ' tenets', opts.filter(g => g.layer === 'tenet' && g.school === s.id)])).filter(([, a]) => a.length)
    .map(([t, a]) => `<div class="pgroup"><h4>${esc(t)}</h4>${a.map(g => `<label class="pick" data-name="${esc(nm(g).toLowerCase())}"><input type="checkbox" data-pick="${esc(g.id)}" ${chosen.has(g.id) ? 'checked' : ''}> <b>${esc(nm(g))}</b> <small>${esc(g.plain || '')}</small></label>`).join('')}</div>`).join('');
  const prog = L.progress.map(r => `<tr><td>${esc(schoolName(r.school))}</td><td>${r.resolved}</td><td>${r.right}</td><td>${r.brier == null ? '–' : r.brier.toFixed(3)}</td><td>${r.patches}</td><td>${esc(r.verdict)}</td></tr>`).join('');
  root.innerHTML = `<h2 class="pageh">Decisions</h2>
    <p class="sub">My own predictions, to find out which principles earn their keep. A prediction is written before the outcome is known with a probability and how it will be judged, resolved once, and never edited or deleted. The score is Brier (0 is perfect, 0.25 is always saying 50%).</p>
    <p class="sub">${L.n_resolved ? `${L.n_resolved} resolved · ${L.right} right calls · Brier ${L.brier.toFixed(3)}` : 'Nothing resolved yet.'}${L.due_count ? ` · <b>${L.due_count} due within 14 days or overdue</b>` : ''}</p>
    <details class="fold" open><summary><span class="ftitle">Log a prediction</span><span class="fsum"><span class="sub">before the outcome is known</span></span></summary>
      <div class="fbody lform">
        <label>What do I expect to happen?<input type="text" maxlength="280" data-draft="claim" value="${esc(d.claim || '')}" placeholder="One sentence a stranger could check"></label>
        <div class="two"><label>How sure am I? (percent, between 1 and 99)<input type="text" inputmode="decimal" data-draft="p" value="${esc(d.p || '')}" placeholder="70"></label>
        <label>Will be known by<input type="date" data-draft="resolve_by" min="${todayLocal()}" value="${esc(d.resolve_by || '')}"></label></div>
        <label>How will it be judged?<input type="text" maxlength="400" data-draft="criteria" value="${esc(d.criteria || '')}" placeholder="The observation that settles it, decided now"></label>
        <label>Why do I think so? (optional)<textarea rows="2" maxlength="2000" data-draft="why">${esc(d.why || '')}</textarea></label>
        <label>Topic (optional, one word)<input type="text" maxlength="30" data-draft="domain" value="${esc(d.domain || '')}" placeholder="investing"></label>
        <details class="pickbox" ${d.principles.length ? 'open' : ''}><summary>Which principles did I use? <b>${d.principles.length ? d.principles.map(pName).join(', ') : 'none chosen'}</b></summary>
          <input type="search" id="pfilter" placeholder="Filter principles" aria-label="Filter principles"><div class="pickl">${groupsHtml}</div></details>
        <div><button class="primary" data-act="ledger-add">Log it</button> <span class="sub">Written now, resolved later.</span></div>
      </div></details>
    <h3 class="rsep">Open (${L.open.length})</h3>${L.open.length ? L.open.map(e => ledgerEntry(e, true)).join('') : '<div class="empty">No open predictions. Log the next real one before you know how it goes.</div>'}
    <h3 class="rsep">Resolved (${L.resolved.length})</h3>${L.resolved.length ? L.resolved.map(e => ledgerEntry(e, false)).join('') : '<div class="empty">None yet.</div>'}
    <h3 class="rsep">Which school's principles are earning their keep</h3>
    <table class="ptable"><thead><tr><th>School</th><th>Resolved</th><th>Right calls</th><th>Brier</th><th>Fixes that only patched</th><th>Verdict</th></tr></thead><tbody>${prog}</tbody></table>
    <p class="sub">A school is progressive while its predictions come true more often than it needs patching. No verdict is given below ${L.min_resolved} resolved predictions.</p>`;
}

async function ledgerAdd() {
  const d = S.draft;
  let p = String(d.p || '').trim();
  if (p.endsWith('%')) p = String(parseFloat(p) / 100);
  else if (parseFloat(p) > 1) p = String(parseFloat(p) / 100);
  const body = { claim: d.claim || '', p, resolve_by: d.resolve_by || '', criteria: d.criteria || '', principles: d.principles, domain: (d.domain || '').trim().toLowerCase(), why: d.why || '' };
  if (!d.principles.length) { toast('Pick at least one principle you used, so the prediction can test it.', true); return; }
  try {
    const j = await mpPost('/api/ledger/add', body);
    S.ledger = j.ledger; S.draft = { principles: [] };
    toast('Logged. Come back and resolve it when you know.');
    renderChrome(); renderDecisions();
  } catch (e) { toast(e.message, true); }
}
async function ledgerResolve() {
  const r = S.resolving; if (!r) return;
  try {
    const j = await mpPost('/api/ledger/resolve', { id: r.id, outcome: r.outcome, note: S.draft.resnote || '' });
    S.ledger = j.ledger; S.resolving = null; delete S.draft.resnote;
    toast('Resolved. It is final.');
    renderChrome(); renderDecisions();
  } catch (e) { toast(e.message, true); }
}

function wireWrite() {
  document.addEventListener('click', e => {
    const b = e.target.closest('[data-act]');
    if (!b) return;
    const a = b.dataset.act, id = b.dataset.id;
    if (a === 'checked') reviewVerdict(id, 'checked');
    else if (a === 'sendback-open') { S.sendback = id; S.openCards.add(id); renderReview(); }
    else if (a === 'sendback-cancel') { S.sendback = null; renderReview(); }
    else if (a === 'sendback') reviewVerdict(id, 'sent_back');
    else if (a === 'skip') { S.skipped.add(id); renderReview(); }
    else if (a === 'unskip') { S.skipped.clear(); renderReview(); }
    else if (a === 'setname') { const v = ($('#rname').value || '').trim(); if (v.length < 2) { toast('Enter your name.', true); return; } S.reviewerName = v; try { localStorage.setItem('mp_reviewer', v); } catch (_) { /* storage unavailable */ } renderReview(); }
    else if (a === 'ledger-add') ledgerAdd();
    else if (a === 'resolve') { S.resolving = { id, outcome: b.dataset.outcome }; renderDecisions(); }
    else if (a === 'resolve-cancel') { S.resolving = null; renderDecisions(); }
    else if (a === 'resolve-confirm') ledgerResolve();
  });
  document.addEventListener('input', e => {
    const t = e.target;
    if (t.id === 'pfilter') { const q = t.value.toLowerCase(); $$('#view-decisions .pick').forEach(l => { l.hidden = q && !l.dataset.name.includes(q); }); return; }
    const k = t.dataset && t.dataset.draft;
    if (!k) return;
    if (k.startsWith('rn:')) (S.rdraft[k.slice(3)] = S.rdraft[k.slice(3)] || {}).note = t.value;
    else if (k.startsWith('rr:')) (S.rdraft[k.slice(3)] = S.rdraft[k.slice(3)] || {}).reason = t.value;
    else if (k.startsWith('rb:')) (S.rdraft[k.slice(3)] = S.rdraft[k.slice(3)] || {}).bnote = t.value;
    else S.draft[k] = t.value;
  });
  document.addEventListener('change', e => {
    const t = e.target;
    if (t.dataset && t.dataset.pick) {
      const s = new Set(S.draft.principles);
      if (t.checked) s.add(t.dataset.pick); else s.delete(t.dataset.pick);
      S.draft.principles = [...s];
      const sm = $('.pickbox summary b'); if (sm) sm.textContent = S.draft.principles.length ? S.draft.principles.map(pName).join(', ') : 'none chosen';
    } else if (t.dataset && t.dataset.draft && t.tagName === 'SELECT' && t.dataset.draft.startsWith('rr:')) (S.rdraft[t.dataset.draft.slice(3)] = S.rdraft[t.dataset.draft.slice(3)] || {}).reason = t.value;
  });
  document.addEventListener('toggle', e => {
    const d = e.target;
    if (!d.dataset || !d.dataset.card) return;
    if (d.open) { S.openCards.add(d.dataset.card); S.openCards.delete('closed:' + d.dataset.card); } else { S.openCards.delete(d.dataset.card); S.openCards.add('closed:' + d.dataset.card); }
  }, true);
}

function renderAdd() {
  $('#view-add').innerHTML = `<h2 class="pageh">Add a school</h2>
    <p class="sub">A school is one mind or one book. Give it a folder; it rests on your foundation and gets its own tab here automatically.</p>
    <div class="fbody addbox"><h4>1. Scaffold it</h4><pre>python3 tools/new_school.py munger "Charlie Munger" "Latticework of mental models" --source sources/munger.txt</pre>
    <h4>2. Write its tenets (the few ideas that explain its rules)</h4>
    <p>Create <code>gems/&lt;id&gt;/tenets/&lt;name&gt;.md</code>. Each tenet is either <code>grounding: derived</code> with <code>because: [foundation.bayes]</code> and a note on why it follows, or <code>grounding: native</code> with a note on why it is not derivable from your principles.</p>
    <h4>3. Write its rules (the source's own principles)</h4>
    <p>Create <code>gems/&lt;id&gt;/rules/&lt;name&gt;.md</code>: a short quote (25 words or fewer), a <code>where</code> pointer or a page, <code>because: [&lt;id&gt;.tenets.&lt;name&gt;]</code>.</p>
    <h4>4. Check it</h4><pre>python3 tools/gems.py check</pre>
    <p class="sub">The explorer refreshes on its own. Quotes are checked against the school's local source text if you list one in <code>gems/schools.txt</code>.</p></div>`;
}

function situationBlock(row) {
  const ids = [...new Set([...row.poles.flatMap(p => row.by_pole[p]), ...row.routers])].filter(id => S.byId.has(id) && !S.byId.get(id).ghost);
  const pairsHere = S.pairs.map((p, i) => [p, i]).filter(([p]) => p.axes.some(a => a.name === row.name));
  const q = S.q;
  const hit = !q || ids.some(i => S.byId.get(i).search.includes(q));
  const line = id => { const g = S.byId.get(id).g; return `<li><button data-gem="${esc(id)}"><span class="when"><small>Situation</small>${esc(g.applies_when)}</span><span class="do"><small>What to do</small><b>${esc(g.prescribes)}</b></span><span class="q">\u201c${esc(g.quote)}\u201d <small>${esc(g.ref)}${g.page ? ' · p.' + esc(g.page) : ''}</small></span> ${doubtPill(g.doubt)}</button></li>`; };
  return `<section class="axisrow ${hit ? '' : 'dim'}"><div class="axishead"><h3>${esc(row.question || axisName(row))}</h3></div>
    <ul class="situations">${ids.map(line).join('')}</ul>
    ${pairsHere.length ? `<h4>Recorded ${pairsHere.every(([p]) => isTension(p)) ? 'tension to weigh' : 'clash'}</h4>${pairsHere.map(([, i]) => pairCardHtml(i, row.name)).join('')}` : ''}</section>`;
}
function renderTensions() {
  const root = $('#view-tensions'), d = S.data;
  root.innerHTML = '<h2 class="pageh">Situations</h2><p class="sub">What the source says to do in each situation. Every line is one passage: when it applies, what it says to do, and the author\u2019s words. A clash or a tension to weigh appears only when one has been recorded with a concrete case where both passages apply at once.</p>' +
    d.axes.map(situationBlock).join('');
}

function renderRulesByTenet() {
  const root = $('#view-outline'), d = S.data, q = S.q, s = schoolList().find(x => x.id === S.ctx) || {};
  const refNum = n => Number(String(n.g.ref).split(' ').pop()) || 0;
  const tenets = d.gems.filter(g => g.layer === 'tenet').map(g => S.byId.get(g.id)).sort((a, b) => refNum(a) - refNum(b));
  const rulesOf = id => [...S.rev.get(id)].map(i => S.byId.get(i)).filter(n => n && n.g && n.g.layer === 'rule').sort((a, b) => byNat(a.id, b.id));
  const rule = n => {
    return `<li><button data-gem="${esc(n.id)}"><b>${esc(n.g.ref)}</b> ${esc(n.g.title)} ${doubtPill(n.g.doubt)}${pairPills(n.id)}<span class="q">“${esc(n.g.quote)}”</span></button></li>`;
  };
  const folds = tenets.map(c => {
    let rs = rulesOf(c.id);
    if (q) rs = rs.filter(r => r.search.includes(q));
    if (q && !rs.length) return '';
    return `<details class="fold" ${q ? 'open' : ''}><summary><span class="ftitle">${esc(nm(c.g))}</span><span class="fsum"><span class="sub">${countsLine(rs.length, 'rule')}</span></span></summary><div class="fbody"><ul class="list">${rs.map(rule).join('') || '<li class="sub">No rules under this tenet yet.</li>'}</ul></div></details>`;
  }).join('');
  const foundFolds = S.full.gems.filter(g => g.layer === 'foundation').map(fg => {
    let rs = d.gems.filter(g => g.layer === 'rule' && g.because.includes(fg.id)).map(g => S.byId.get(g.id)).filter(Boolean).sort((a, b) => byNat(a.id, b.id));
    if (q) rs = rs.filter(r => r.search.includes(q));
    if (!rs.length) return '';
    return `<details class="fold" ${q ? 'open' : ''}><summary><span class="ftitle">${esc(nm(fg))} <small class="sub">in my foundation</small></span><span class="fsum"><span class="sub">${countsLine(rs.length, 'rule')}</span></span></summary><div class="fbody"><ul class="list">${rs.map(rule).join('')}</ul></div></details>`;
  }).join('');
  root.innerHTML = `<h2 class="pageh">${esc(s.name || S.ctx)}: rules</h2><p class="sub">The school's own principles, each with the author's words, grouped under the tenet it follows from. Click a group to open it.</p>${folds}${foundFolds}`;
}

function renderOutline() {
  const root = $('#view-outline'), d = S.data, q = S.q;
  if (d.gems.some(g => g.layer === 'rule') && !d.gems.some(g => g.layer === 'rule' && g.part_of)) { renderRulesByTenet(); return; }
  if (!d.gems.length) { root.innerHTML = '<div class="empty">No gems found under gems/.</div>'; return; }
  const kids = new Map(), roots = [];
  for (const g of d.gems) {
    const p = g.part_of;
    if (p && S.byId.has(p) && !S.byId.get(p).ghost) { if (!kids.has(p)) kids.set(p, []); kids.get(p).push(g.id); } else roots.push(g.id);
  }
  roots.sort(byNat); for (const v of kids.values()) v.sort(byNat);
  const match = new Set();
  if (q) {
    const visit = id => { let hit = S.byId.get(id).search.includes(q); for (const k of kids.get(id) || []) if (visit(k)) hit = true; if (hit) match.add(id); return hit; };
    roots.forEach(visit);
  }
  const noFals = d.gems.filter(g => falsClass(g) === 'missing').length;
  const row = id => {
    const n = S.byId.get(id), g = n.g, ks = kids.get(id) || [];
    const caret = ks.length ? `<button class="chip" data-toggle="${esc(id)}" aria-label="Toggle children">${S.collapsed.has(id) ? '▸' : '▾'}</button>` : '<span style="width:26px"></span>';
    const badges = (falsClass(g) === 'stated' ? pill('says what would prove it wrong', 'good') : '') + pairPills(id) +
      (n.findings.length ? pill(n.findings.length + ' finding' + (n.findings.length > 1 ? 's' : ''), 'warn') : '') + (n.nDep ? pill(n.nDep + ' rely on it', '') : '');
    return `<div style="display:flex;align-items:center;gap:4px">${caret}<button class="row ${id === S.sel ? 'sel' : ''}" data-gem="${esc(id)}"><span class="id">${esc(n.label)}</span><span class="t">${esc(g.title)}</span>${badges}</button></div>`;
  };
  const node = id => {
    if (q && !match.has(id)) return '';
    const ks = kids.get(id) || [];
    const open = ks.length && (q || !S.collapsed.has(id));
    return row(id) + (open ? `<div style="margin-left:22px">${ks.map(node).join('')}</div>` : '');
  };
  root.innerHTML = `<h2 class="pageh">${esc((schoolList().find(x => x.id === S.ctx) || {}).name || 'Rules')}: rules</h2><p class="sub">The source's own structure. ${noFals} of ${d.gems.length} gems state nothing that could prove them wrong, so that is only marked where the source does say it.</p><div class="tree">` + roots.map(node).join('') + '</div>';
}

function findingHtml(f) {
  const pct = Math.round(Number(f.confidence) * 100) || 0, sec = sectionsOf(f.body);
  const known = new Set(['_', 'Claim', 'Evidence', 'Unverified']);
  const rest = Object.keys(sec).filter(k => !known.has(k) && sec[k]);
  return `<div class="fcard ${f.id === S.finding ? 'sel' : ''}" data-fid="${esc(f.id)}">
    <div class="fhead">${pill(CLASS_LABEL[f.class] || f.class, '')}${pill(f.status, f.status === 'open' ? 'warn' : 'good')}<span class="sub">${esc(fnum(f))} · how sure: <span class="meter"><i style="width:${pct}%"></i></span>${pct}%</span></div>
    <div class="sub"><span class="pill voice-mine">My audit</span></div>
    <h3 class="claim">${esc(claimOf(f))}</h3>
    <h4>About these gems</h4>${gemList(f.gems)}
    ${sec.Evidence ? `<h4>Evidence (the author's words with pages, and what I checked)</h4>${mdLite(sec.Evidence)}` : ''}
    <h4>What the author might say (my steelman, to confirm with the author)</h4><p>${esc(f.steelman)}</p>
    <div class="suggest"><h4>Suggested improvement (mine, not the author's)</h4><p>${esc(f.routing_rule)}</p></div>
    ${sec.Unverified ? `<h4>Still to check</h4>${mdLite(sec.Unverified)}` : ''}
    ${rest.map(k => `<h4>${esc(k)}</h4>${mdLite(sec[k])}`).join('')}
    <p><button class="chip" data-showfinding="${esc(f.id)}">Show these gems in the map</button></p></div>`;
}
function renderFindings() {
  const root = $('#view-findings'), d = S.data, q = S.q;
  const list = d.findings.filter(f => !q || (f.id + ' ' + f.class + ' ' + f.steelman + ' ' + f.routing_rule + ' ' + f.body).toLowerCase().includes(q));
  root.innerHTML = '<h2 class="pageh">Findings</h2><p class="sub">Each finding is a claim about a gap in the source, with the evidence, the author\'s best reply, and a candidate fix. All are open until checked against the text.</p>' +
    (list.map(findingHtml).join('') || '<div class="empty">No findings match.</div>');
}

function overviewHtml() {
  const d = S.data;
  if (S.ctx === 'review') return `<h2>Overview</h2><p class="sub">Open a draft on the left. Click a name inside it to read that gem here, or an author's quote to see it in its school.</p>`;
  if (S.ctx === 'decisions') return `<h2>Overview</h2><p class="sub">Click a principle chip to read it here.</p>`;
  if (S.ctx === 'about') return `<h2>Overview</h2><p class="sub">Click a step in the chain to read that gem here, or use the buttons at the bottom of the page to go straight to your principles or a school.</p>`;
  if (S.ctx === 'me') return `<h2>Overview</h2><p class="sub">These are your own principles. Open one on the left to see why it holds and which school tenets rest on it. Click a school's name there to work inside that school.</p>`;
  const found = S.nodes.filter(n => !n.ghost && !S.fwd.get(n.id).size && n.nDep > 0).sort((a, b) => b.nDep - a.nDep).slice(0, 6);
  const ghosts = S.nodes.filter(n => n.ghost).sort((a, b) => b.nDep - a.nDep).slice(0, 6);
  const noFals = d.gems.filter(g => falsClass(g) === 'missing').length, noEv = d.gems.filter(g => g.evidence === 'none').length;
  const item = n => `<li><button data-gem="${esc(n.id)}">${n.g ? lt(n.label, n.g) : `<b>${esc(n.label)}</b> not written yet`} <small>${n.nDep} rely on it</small></button></li>`;
  return `<h2>Overview</h2><p class="sub">Click a gem on the map, or pick something below.</p>
    <h4>Check these first</h4><p class="sub">The gems most others rest on. If one is wrong, everything that relies on it is shaky.</p>
    <ul class="list">${found.map(item).join('') || '<li class="sub">No dependencies recorded yet.</li>'}</ul>
    ${ghosts.length ? `<h4>Referenced but not written yet</h4><ul class="list">${ghosts.map(item).join('')}</ul>` : ''}
    ${d.axes.length ? `<h4>Situations</h4><ul class="list">${d.axes.map(a => `<li><button data-view="tensions">${esc(a.question || axisName(a))}</button></li>`).join('')}</ul>` : ''}
    <h4>Open findings</h4><ul class="list">${d.findings.filter(f => f.status === 'open').map(findingLine).join('') || '<li class="sub">None</li>'}</ul>
    <h4>Gaps</h4><p>${noFals} of ${d.gems.length} gems state nothing that could prove them wrong.<br>${noEv} of ${d.gems.length} cite no evidence at all.</p>
    <h4>Structural checks</h4>${d.problems.errors.length ? `<div class="warnbox">${d.problems.errors.map(esc).join('<br>')}</div>` : '<p>' + pill('no errors', 'good') + '</p>'}`;
}

function pairHtml(i) {
  const p = S.pairs[i], rows = p.axes.map(ax => S.data.axes.find(a => a.name === ax.name)).filter(Boolean);
  const ids = new Set([p.a, p.b]);
  const fs = S.data.findings.filter(f => f.gems.some(g => ids.has(g)));
  return `<p><button class="chip" data-clear="pair">← Overview</button></p><h2>${isTension(p) ? 'Two claims to weigh against each other' : 'Two claims that cannot both hold'}</h2>` + pairCardHtml(i) +
    rows.map(r => { const st = plainStatus(r); return `<h4>The question they answer differently</h4><p><b>${esc(r.question || axisName(r))}</b></p><p>${pill(st.text, st.cls)} <button class="chip" data-lens="${esc(r.name)}">Focus on this in the map</button></p>` +
      (r.routers.length ? `<p class="sub">What the text offers to decide:</p>${r.routers.map(routerCard).join('')}` : ''); }).join('') +
    (fs.length ? `<h4>What the audit found</h4><ul class="list">${fs.map(findingLine).join('')}</ul>` : '');
}

function renderDetail() {
  const el = $('#detail');
  if (!S.data) return;
  if (S.finding) {
    const f = S.data.findings.find(f => f.id === S.finding);
    el.innerHTML = f ? `<p><button class="chip" data-clear="finding">← Overview</button></p>` + findingHtml(f) : overviewHtml();
    return;
  }
  if (S.pair != null && S.pairs[S.pair]) { el.innerHTML = pairHtml(S.pair); return; }
  const n = S.sel && S.byId.get(S.sel);
  if (!n) {
    if (S.lensRow) el.innerHTML = `<p><button class="chip" data-clear="lens">← Overview</button></p>` + axisBlock(S.lensRow, { compact: true, noLens: true });
    else el.innerHTML = overviewHtml();
    return;
  }
  if (n.ghost) {
    el.innerHTML = `<p><button class="chip" data-clear="sel">← Overview</button></p><h2>${esc(n.id)}</h2><p>${pill('not written yet', 'warn')} Other gems rely on this, but it has not been written.</p>` +
      `<h4>Relied on by</h4>${gemList([...S.rev.get(n.id)])}`;
    return;
  }
  const g = n.g, fc = falsClass(g);
  const relies = S.links.filter(l => l.s === n && (l.type === 'uses' || l.type === 'because' || l.type === 'placed')).map(l => l.t.id);
  const relied = S.links.filter(l => l.t === n && (l.type === 'uses' || l.type === 'because' || l.type === 'placed')).map(l => l.s.id);
  const parent = g.part_of && S.byId.get(g.part_of);
  const children = S.links.filter(l => l.t === n && l.type === 'part_of').map(l => l.s.id).sort(byNat);
  const tensionRows = (g.axes || []).map(t => { const [name, pole] = t.split(':'), row = S.data.axes.find(a => a.name === name); return row ? { row, pole } : null; }).filter(Boolean);
  const seg = [['neighbors', 'Neighbors'], ['dependents', 'What relies on it'], ['reasons', 'What it relies on']]
    .map(([v, t]) => `<button data-trace="${v}" aria-pressed="${S.trace === v}">${t}</button>`).join('');
  el.innerHTML = `<p><button class="chip" data-clear="sel">← Overview</button></p>
    <div class="sub">${esc(lab('layer', g.layer))} · ${esc(g.layer === 'foundation' ? g.ref : g.ref + (g.page ? ' · pdf p.' + g.page : g.where ? ' · ' + g.where : ''))} · <button data-copy="${esc(g.id)}">copy id</button></div>
    <p style="margin:6px 0">${voicePill(g)}${reviewPill(g)}${doubtPill(g.doubt)}</p>
    ${doubtLine(g.doubt)}
    <h2>${esc(nm(g))}</h2>
    ${g.name ? `<p class="sub">${esc(g.title)}</p>` : ''}
    ${g.plain ? `<p class="plainbig">${esc(g.plain)}</p>` : ''}
    ${g.quote ? `<blockquote>“${esc(g.quote)}”</blockquote>` : ''}
    ${g.readings && g.readings.length ? `<h4>Extended readings</h4><ul>${g.readings.map(r => `<li>${esc(r)}</li>`).join('')}</ul>` : ''}
    <h4>When it applies</h4><p>${esc(g.applies_when)}</p>
    <h4>What it tells you to do</h4><p>${esc(g.prescribes)}</p>
    <div style="margin-top:10px">${pill(lab('kind', g.kind))}${pill(lab('evidence', g.evidence), g.evidence === 'none' ? 'bad' : '')}${pill(lab('falsifier', fc), fc === 'stated' ? 'good' : fc === 'missing' ? 'bad' : '')}${pill(g.status)}</div>
    ${pairBlock(n.id)}
    ${g.claims.length ? `<h4>Claims hidden in it</h4><ul>${g.claims.map(c => `<li>${esc(c)}</li>`).join('')}</ul>` : ''}
    ${g.falsifier ? `<h4>What would prove it wrong</h4><p>${esc(g.falsifier)}</p>` : ''}
    ${g.assumes && g.assumes.length ? `<h4>What that test assumes</h4><ul>${g.assumes.map(x => `<li>${esc(x)}</li>`).join('')}</ul>` : ''}
    ${g.undercutters && g.undercutters.length ? `<h4>What would undercut the evidence (without refuting the claim)</h4><ul>${g.undercutters.map(x => `<li>${esc(x)}</li>`).join('')}</ul>` : ''}
    ${credenceHtml(g)}
    ${revisionHtml(g)}
    ${tensionRows.length ? `<h4>Sits on these tensions</h4><ul class="list">${tensionRows.map(({ row, pole }) => `<li><button data-lens="${esc(row.name)}">${esc(row.question || axisName(row))} <small>leans ${esc(pole)}${g.routes.includes(row.name) ? ' · states a rule for choosing' : ''}</small></button></li>`).join('')}</ul>` : ''}
    <h4>How it connects</h4>
    <div class="seg" role="group" aria-label="Light up on the map">${seg}</div>
    <p class="sub">${n.nDep ? `<b>${n.nDep}</b> gem${n.nDep > 1 ? 's' : ''} rely on this, directly or through others.` : 'No other gem relies on this yet.'}</p>
    ${relies.length ? `<p class="sub">It relies on</p>${gemList(relies)}` : '<p class="sub">It relies on no other gem.</p>'}
    ${relied.length ? `<p class="sub">Directly relied on by</p>${gemList(relied)}` : ''}
    ${parent ? `<p class="sub">Part of</p>${gemList([parent.id])}` : ''}
    ${children.length ? `<p class="sub">Contains</p>${gemList(children)}` : ''}
    ${n.findings.length ? `<h4>Findings about it</h4><ul class="list">${n.findings.map(findingLine).join('')}</ul>` : ''}
    ${g.body ? `<h4>Notes</h4>${mdLite(g.body)}` : ''}
    <p class="sub" style="margin-top:18px"><code>${esc(g.path)}</code></p>`;
}

/* ---------- controls, hash, events ---------- */
function fillSelects() {
  const lens = $('#lens'), cur = S.lens || '';
  lens.innerHTML = '<option value="">Off</option>' + S.data.axes.map(a => `<option value="${esc(a.name)}">${esc(axisName(a))}</option>`).join('');
  lens.value = cur;
  const kinds = [...new Set(S.data.gems.map(g => g.kind))].sort(), fk = $('#fKind');
  fk.innerHTML = '<option value="">All kinds</option>' + kinds.map(k => `<option value="${esc(k)}">${esc(lab('kind', k))}</option>`).join('');
  fk.value = S.fKind;
  const fs = $('#fSchool');
  fs.innerHTML = '<option value="">All schools</option>' + (S.data.schools || []).map(s => `<option value="${esc(s.id)}">${esc(s.name)}</option>`).join('');
  fs.value = S.fSchool;
}
function setLive(on, msg) {
  const el = $('#live');
  el.className = 'live ' + (on ? 'on' : 'off') + (msg ? ' flash' : '');
  el.textContent = on ? (msg || 'live') : 'server stopped';
  if (msg) setTimeout(() => { if (el.textContent === msg) { el.className = 'live on'; el.textContent = 'live'; } }, 1800);
}
function writeHash() {
  const p = new URLSearchParams();
  p.set('c', S.ctx);
  p.set('v', S.view);
  if (S.sel) p.set('g', S.sel);
  if (S.lens) p.set('a', S.lens);
  if (S.finding) p.set('f', S.finding);
  if (S.pair != null) p.set('p', S.pair);
  if (S.trace !== 'neighbors') p.set('t', S.trace);
  history.replaceState(null, '', '#' + p.toString());
}
function readHash() {
  const p = new URLSearchParams(location.hash.slice(1));
  if (p.get('c')) S.ctx = p.get('c');
  if (ALL_VIEWS.includes(p.get('v'))) S.view = p.get('v');
  if (['neighbors', 'dependents', 'reasons'].includes(p.get('t'))) S.trace = p.get('t');
  return { g: p.get('g'), a: p.get('a'), f: p.get('f'), p: p.get('p') };
}

function wireControls() {
  $('#colorBy').addEventListener('change', e => { S.colorBy = e.target.value; refreshStyles(); });
  $('#lens').addEventListener('change', e => setLens(e.target.value));
  $('#fKind').addEventListener('change', e => { S.fKind = e.target.value; refreshStyles(); });
  $('#fSchool').addEventListener('change', e => { S.fSchool = e.target.value; refreshStyles(); });
  $('#fNoFals').addEventListener('change', e => { S.fNoFals = e.target.checked; refreshStyles(); });
  $('#fHasFinding').addEventListener('change', e => { S.fHasFinding = e.target.checked; refreshStyles(); });
  $$('input[name=trace]').forEach(r => r.addEventListener('change', () => { S.trace = r.value; refreshStyles(); renderDetail(); writeHash(); }));
  $$('[data-edge]').forEach(c => c.addEventListener('change', () => { S.edgeOn[c.dataset.edge] = c.checked; refreshStyles(); }));
  $('#btnFit').addEventListener('click', () => { S.userMoved = false; fit(); });
  $('#btnReheat').addEventListener('click', () => { S.userMoved = false; S.frames = 0; kick(1); });
  $('#btnUnpin').addEventListener('click', () => { S.nodes.forEach(n => { n.fx = n.fy = null; }); refreshStyles(); kick(0.4); });
  $('#search').addEventListener('input', e => { S.q = e.target.value.trim().toLowerCase(); refreshStyles(); renderView(); });
  $('#search').addEventListener('keydown', e => {
    if (e.key === 'Enter') { const m = S.nodes.find(n => !n.ghost && passes(n)); if (m) select(m.id, { center: S.view === 'graph' }); }
  });

  document.addEventListener('click', e => {
    const t = e.target.closest('[data-ctx],[data-view],[data-go],[data-gem],[data-lens],[data-finding],[data-pair],[data-trace],[data-copy],[data-toggle],[data-showfinding],[data-clear]');
    if (!t) return;
    const d = t.dataset;
    if (d.ctx) setCtx(d.ctx);
    else if (d.view) setView(d.view);
    else if (d.go) go(d.go);
    else if (d.gem) go(d.gem);
    else if (d.pair != null && d.pair !== '') openPair(Number(d.pair));
    else if (d.lens) { setLens(d.lens); if (S.view !== 'graph') setView('graph'); }
    else if (d.showfinding) { openFinding(d.showfinding); setView('graph'); }
    else if (d.finding) openFinding(d.finding);
    else if (d.trace) { S.trace = d.trace; refreshStyles(); renderDetail(); writeHash(); }
    else if (d.copy) { try { navigator.clipboard.writeText(d.copy); } catch (_) { /* clipboard unavailable */ } }
    else if (d.toggle) { if (S.collapsed.has(d.toggle)) S.collapsed.delete(d.toggle); else S.collapsed.add(d.toggle); renderOutline(); }
    else if (d.clear === 'lens') setLens(null);
    else if (d.clear) clearSelection();
  });
  document.addEventListener('keydown', e => {
    const typing = /^(INPUT|SELECT|TEXTAREA)$/.test(document.activeElement.tagName);
    if (e.key === '/' && !typing) { e.preventDefault(); $('#search').focus(); }
    else if (e.key === 'Escape') {
      if (typing) document.activeElement.blur();
      else if (S.finding || S.sel || S.pair != null) clearSelection();
      else if (S.lens) setLens(null);
    }
  });
  new ResizeObserver(() => { measure(); applyView(); }).observe($('#stage'));
}

function wireGraph() {
  const svg = $('#svg'), tip = $('#tooltip');
  let drag = null, last = { id: null, t: 0 };
  svg.addEventListener('pointerdown', e => {
    if (e.button !== 0) return;
    const ne = e.target.closest('.node'), ee = e.target.closest('.edge-hit');
    svg.setPointerCapture(e.pointerId);
    if (ne) drag = { type: 'node', n: S.byId.get(ne.dataset.id), sx: e.clientX, sy: e.clientY, moved: false };
    else drag = { type: ee ? 'edge' : 'pan', pair: ee ? Number(ee.dataset.pair) : null, sx: e.clientX, sy: e.clientY, tx: S.tx, ty: S.ty, moved: false };
    if (!ne) svg.classList.add('panning');
    tip.hidden = true;
  });
  svg.addEventListener('pointermove', e => {
    if (!drag) {
      const ne = e.target.closest('.node'), ee = e.target.closest('.edge-hit'), r = $('#stage').getBoundingClientRect();
      if (!ne && !ee) { tip.hidden = true; return; }
      tip.hidden = false;
      if (ne) { const n = S.byId.get(ne.dataset.id); tip.textContent = n.ghost ? n.id + ' (not written yet)' : n.label + ' · ' + n.g.title; }
      else { const pp = S.pairs[Number(ee.dataset.pair)]; tip.textContent = (isTension(pp) ? 'Tension to weigh: ' : 'Clash: ') + short(pp.reason, 170); }
      tip.style.left = Math.min(e.clientX - r.left + 14, r.width - 290) + 'px'; tip.style.top = (e.clientY - r.top + 14) + 'px';
      return;
    }
    const dx = e.clientX - drag.sx, dy = e.clientY - drag.sy;
    if (!drag.moved && Math.hypot(dx, dy) < 4) return;
    drag.moved = true; S.userMoved = true;
    if (drag.type === 'node' && !S.lensRow) { const p = toWorld(e); drag.n.fx = p.x; drag.n.fy = p.y; S.alphaTarget = 0.2; kick(0.3); }
    else { S.tx = drag.tx + dx; S.ty = drag.ty + dy; applyView(); }
  });
  const end = () => {
    if (!drag) return;
    const d = drag; drag = null; S.alphaTarget = 0; svg.classList.remove('panning');
    if (!d.moved) {
      if (d.type === 'node') {
        const now = Date.now();
        if (last.id === d.n.id && now - last.t < 350) { d.n.fx = d.n.fy = null; kick(0.3); refreshStyles(); last = { id: null, t: 0 }; return; }
        last = { id: d.n.id, t: now };
        select(d.n.id);
      } else if (d.type === 'edge') openPair(d.pair);
      else clearSelection();
    } else if (d.type === 'node') refreshStyles();
  };
  svg.addEventListener('pointerup', end);
  svg.addEventListener('pointercancel', end);
  svg.addEventListener('pointerleave', () => { tip.hidden = true; });
  svg.addEventListener('wheel', e => {
    e.preventDefault();
    const r = svg.getBoundingClientRect(), mx = e.clientX - r.left - S.w / 2, my = e.clientY - r.top - S.h / 2;
    const wx = (mx - S.tx) / S.k, wy = (my - S.ty) / S.k;
    S.k = Math.min(4, Math.max(0.15, S.k * Math.exp(-e.deltaY * 0.0015)));
    S.tx = mx - wx * S.k; S.ty = my - wy * S.k; S.userMoved = true;
    applyView();
  }, { passive: false });
}

async function poll() {
  try {
    const v = (await (await fetch('/api/version', { cache: 'no-store' })).json()).version;
    if (S.data && v !== S.data.version) await load(true); else setLive(true);
  } catch (_) { setLive(false); }
}

async function init() {
  const h = readHash();
  if (!location.hash) { try { if (!localStorage.getItem('mp_seen_about')) { S.ctx = 'about'; S.view = 'about'; localStorage.setItem('mp_seen_about', '1'); } } catch (_) { /* storage unavailable */ } }
  wireControls(); wireGraph(); wireWrite();
  try { await load(false); } catch (e) { console.error(e); setLive(false); $('#detail').innerHTML = '<div class="empty">' + (e instanceof TypeError ? 'The page hit an error: ' + esc(e.message) : 'Could not reach the server.') + '</div>'; return; }
  if (!VIEWS_FOR(S.ctx).some(v => v[0] === S.view) && S.view !== defaultView(S.ctx)) S.view = defaultView(S.ctx);
  if (h.a) setLensState(h.a);
  if (h.f) S.finding = h.f; else if (h.p != null && S.pairs[Number(h.p)]) S.pair = Number(h.p); else if (h.g && S.byId.has(h.g)) S.sel = h.g;
  renderChrome();
  setView(S.view);
  refreshStyles(); renderDetail();
  setInterval(poll, 2000);
}
init();
