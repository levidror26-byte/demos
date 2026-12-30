// Haim Vico : le film au défilement, la carte et le message WhatsApp. Aucun prix ici, exprès.
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)], k = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), S = (a, b, v) => { v = k((v - a) / (b - a)); return v * v * (3 - 2 * v); };
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches, PHONE = '972586160579', wa = t => `https://wa.me/${PHONE}?text=${encodeURIComponent(t)}`;

/* ---------- le film : un seul plan, de la nuit au matin ----------
   Une seule suite d'images, choisie par le défilement. t = nombre d'écrans défilés ;
   CLE relie t au numéro d'image : dehors, on monte à bord, on glisse vers la vitre, le jour se lève. */
{
  const tall = matchMedia('(max-aspect-ratio: 1/1)').matches, dir = tall ? 'p' : 'l', CLE = tall ? [[0, 0], [3, 131], [5.2, 231], [7.4, 296]] : [[0, 0], [3, 99], [5.2, 197], [7.4, 262]], NF = CLE[3][1] + 1;
  const stage = $('#scene'), film = $('#film'), c = $('#toile'), g = c.getContext('2d', { alpha: false }), img = $('#affiche'), M = ['#m0h', '#m0', '#m1', '#m2', '#m3', '#m4', '#m5'].map($), on = [];
  c.width = tall ? 810 : 1600; c.height = tall ? 1440 : 900; img.src = `${dir}/000.webp`;
  const file = [], bmp = new Map(), wait = new Set(); let drawn = -1, goal = 0, cur = 0, raf = 0, last = 0, H = 1;
  const at = () => { let j = 1; while (j < 3 && cur > CLE[j][0]) j++; const [a, x] = CLE[j - 1], [b, y] = CLE[j]; return Math.round(x + (y - x) * k((cur - a) / (b - a))); }, keep = (i, n) => i % 16 === 0 || Math.abs(i - n) <= 8;
  const decode = i => { if (!file[i] || bmp.has(i) || wait.has(i)) return; wait.add(i); createImageBitmap(file[i]).then(b => { wait.delete(i); if (!keep(i, at())) return b.close(); bmp.set(i, b); if (!raf && Math.abs(i - at()) < Math.abs(drawn - at())) paint(); }, () => wait.delete(i)); };
  const nearest = n => { for (let d = 0; d < NF; d++) { if (bmp.has(n - d)) return n - d; if (bmp.has(n + d)) return n + d; } return -1; };
  function paint() {
    const t = cur, w = at(), n = nearest(w); for (let d = 0; d <= 8; d++) { decode(w + d); if (d) decode(w - d); } bmp.forEach((b, i) => { if (!keep(i, w) && i !== drawn) { b.close(); bmp.delete(i); } });
    if (n >= 0 && n !== drawn) { g.drawImage(bmp.get(n), 0, 0); drawn = n; img.style.visibility = 'hidden'; }
    const j = S(6.2, 6.9, t); stage.classList.toggle('jour', j > .5);
    const o = [1 - S(.22, .55, t), 1 - S(.12, .4, t), S(.8, 1.05, t) * (1 - S(1.75, 2, t)), S(2.75, 3, t) * (1 - S(3.4, 3.6, t)), S(4.7, 4.95, t) * (1 - S(5.45, 5.65, t)), S(5.8, 6, t) * (1 - S(6.5, 6.7, t)), S(6.9, 7.2, t)];
    M.forEach((m, i) => { const a = o[i], v = a > .04; m.style.opacity = a; if (i > 1) m.style.transform = `translateY(${(1 - a) * 18}px)`; if (on[i] !== v) { on[i] = v; m.inert = !v; } });
  }
  const step = now => { const dt = Math.min(50, now - (last || now - 8)); last = now; cur += (goal - cur) * (1 - Math.exp(-dt / 90)); if (Math.abs(goal - cur) < .0008) cur = goal; paint(); raf = cur === goal ? (last = 0) : requestAnimationFrame(step); };
  const read = () => { const r = film.getBoundingClientRect(); goal = k(-r.top / H, 0, 9); if (r.bottom > -H && !raf) raf = requestAnimationFrame(step); };
  const load = async i => { try { const r = await fetch(`${dir}/${String(i).padStart(3, '0')}.webp`); if (r.ok) { file[i] = await r.blob(); if (keep(i, at())) decode(i); } } catch { } };
  const size = () => { H = stage.clientHeight; }; size(); addEventListener('resize', () => { size(); read(); });
  if (calm) { M.forEach((m, i) => { if (i > 1) m.hidden = true; }); }
  else {
    addEventListener('scroll', read, { passive: true }); paint(); read();
    // chargement : le film entier en gros d'abord, puis les images les plus proches de là où on est
    const gros = [], lent = tall ? 249 : 215, fin = new Set(Array.from({ length: NF }, (_, i) => i).filter(i => i < lent || (NF - 1 - i) % (NF - 1 - i < 24 ? 4 : 2) === 0));   // à la fin du lever de soleil, une image sur deux ou quatre suffit
    for (const s of [16, 4]) for (let i = 0; i < NF; i += s) if (fin.delete(i)) gros.push(i);
    const suivante = () => { if (gros.length) return gros.shift(); const n = at() + 6; let b = -1; fin.forEach(i => { if (b < 0 || Math.abs(i - n) < Math.abs(b - n)) b = i; }); fin.delete(b); return b; };
    Promise.all(Array.from({ length: 8 }, async () => { while (gros.length || fin.size) await load(suivante()); }));
  }
}

/* ---------- villes et routes : [lon, lat], puis liaisons [a, b, vitesse moyenne] ---------- */
const CITY = { safed: 'Safed', haifa: 'Haïfa', tiberiade: 'Tibériade', cesaree: 'Césarée', netanya: 'Netanya', raanana: 'Raanana', herzliya: 'Herzliya', telaviv: 'Tel-Aviv', tlv: 'Ben Gourion', ashdod: 'Ashdod', jerusalem: 'Jérusalem', ashkelon: 'Ashkelon', massada: 'Massada', beersheva: 'Beer-Sheva', mermorte: 'la mer Morte', eilat: 'Eilat' };
const N = { tlv: [34.885, 31.997], ganot: [34.835, 32.025], telaviv: [34.782, 32.075], glilot: [34.808, 32.15], herzliya: [34.842, 32.166], raanana: [34.872, 32.187], poleg: [34.853, 32.265], netanya: [34.86, 32.32], hadera: [34.905, 32.43], cesaree: [34.905, 32.50], zichron: [34.935, 32.58], haifa: [34.985, 32.80], akko: [35.09, 32.92], benshemen: [34.945, 31.965], eyal: [34.985, 32.20], baqa: [35.03, 32.42], yokneam: [35.09, 32.65], golani: [35.41, 32.775], tiberiade: [35.525, 32.79], rosh: [35.545, 32.965], safed: [35.498, 32.967], latrun: [34.985, 31.84], shaar: [35.03, 31.81], jerusalem: [35.205, 31.785], almog: [35.455, 31.80], eingedi: [35.383, 31.46], massada: [35.36, 31.31], mermorte: [35.362, 31.20], arad: [35.21, 31.26], beersheva: [34.79, 31.25], kgat: [34.77, 31.61], gedera: [34.785, 31.81], rishon: [34.80, 31.955], ashdod: [34.665, 31.80], ashkelon: [34.585, 31.67], dimona: [35.03, 31.07], arava: [35.30, 30.85], sapir: [35.19, 30.61], yotvata: [35.06, 29.90], eilat: [34.95, 29.56] };
const E = [['tlv', 'ganot', 70], ['ganot', 'telaviv', 38], ['ganot', 'glilot', 62], ['telaviv', 'glilot', 45], ['glilot', 'herzliya', 55], ['herzliya', 'raanana', 45], ['glilot', 'poleg', 80], ['raanana', 'poleg', 65], ['poleg', 'netanya', 60], ['netanya', 'hadera', 85], ['hadera', 'cesaree', 80], ['cesaree', 'zichron', 95], ['zichron', 'haifa', 85], ['haifa', 'akko', 55], ['tlv', 'benshemen', 80], ['benshemen', 'eyal', 100], ['eyal', 'baqa', 100], ['eyal', 'raanana', 70], ['baqa', 'yokneam', 95], ['baqa', 'hadera', 75], ['yokneam', 'haifa', 65], ['yokneam', 'golani', 75], ['golani', 'tiberiade', 60], ['tiberiade', 'rosh', 70], ['rosh', 'safed', 40], ['akko', 'safed', 60], ['benshemen', 'latrun', 95], ['latrun', 'shaar', 90], ['shaar', 'jerusalem', 62], ['jerusalem', 'almog', 75], ['almog', 'eingedi', 78], ['eingedi', 'massada', 78], ['massada', 'mermorte', 75], ['mermorte', 'arad', 62], ['arad', 'beersheva', 78], ['beersheva', 'kgat', 95], ['kgat', 'gedera', 92], ['kgat', 'latrun', 95], ['gedera', 'rishon', 75], ['rishon', 'ganot', 65], ['rishon', 'tlv', 70], ['gedera', 'ashdod', 72], ['rishon', 'ashdod', 80], ['ashdod', 'ashkelon', 75], ['ashkelon', 'kgat', 72], ['beersheva', 'dimona', 85], ['dimona', 'arava', 80], ['mermorte', 'arava', 82], ['arava', 'sapir', 88], ['sapir', 'yotvata', 90], ['yotvata', 'eilat', 85]];
const G = {}, R = Math.PI / 180; E.forEach(([a, b, v]) => { const p = N[a], q = N[b], d = 6371 * Math.hypot((p[0] - q[0]) * R * Math.cos((p[1] + q[1]) / 2 * R), (p[1] - q[1]) * R) * 1.17;[[a, b], [b, a]].forEach(([x, y]) => (G[x] ||= []).push([y, d / v * 60])); });
function path(a, b) {
  const D = { [a]: 0 }, P = {}, Q = new Set(Object.keys(N));
  while (Q.size) { let u = null; Q.forEach(n => { if (D[n] !== undefined && (u === null || D[n] < D[u])) u = n; }); if (u === null || u === b) break; Q.delete(u); G[u].forEach(([w, m]) => { if (D[w] === undefined || D[u] + m < D[w]) { D[w] = D[u] + m; P[w] = u; } }); }
  const o = [b]; while (o[0] !== a) o.unshift(P[o[0]]); return { nodes: o, min: D[b] + 6 };
}

/* ---------- état, calendrier ---------- */
const st = { from: 'tlv', to: 'netanya', date: '', hour: 16, pax: 4, vol: '' }, PAX = ['moi', 'deux', 'trois', 'quatre', 'cinq', 'six', 'sept', 'huit'];
const pad = n => String(n).padStart(2, '0'), hm = h => pad(Math.floor(h)) + ':' + pad(Math.round(h % 1 * 60)), iso = d => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`, day = s => { const [y, m, d] = s.split('-').map(Number); return new Date(y, m - 1, d); };
const DF = new Intl.DateTimeFormat('fr-FR', { weekday: 'long', day: 'numeric', month: 'long' }), dt = s => DF.format(day(s)), plus = (d, n) => { const e = new Date(d); e.setDate(e.getDate() + n); return e; };
function sunset(d) {                              // coucher du soleil à Netanya, à quelques minutes près, en heure d'Israël
  const n = Math.round((Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) - Date.UTC(d.getFullYear(), 0, 0)) / 864e5), g = 2 * Math.PI / 365 * (n - .5), eq = 229.18 * (.000075 + .001868 * Math.cos(g) - .032077 * Math.sin(g) - .014615 * Math.cos(2 * g) - .040849 * Math.sin(2 * g)), de = .006918 - .399912 * Math.cos(g) + .070257 * Math.sin(g) - .006758 * Math.cos(2 * g) + .000907 * Math.sin(2 * g);
  const ha = Math.acos(Math.cos(90.833 * R) / (Math.cos(32.3 * R) * Math.cos(de)) - Math.tan(32.3 * R) * Math.tan(de)) / R; let off = 2; try { off = +new Intl.DateTimeFormat('en-US', { timeZone: 'Asia/Jerusalem', timeZoneName: 'shortOffset' }).formatToParts(new Date(d.getFullYear(), d.getMonth(), d.getDate(), 12)).find(p => p.type === 'timeZoneName').value.replace('GMT', '') || 2; } catch { }
  return (720 - 4 * (34.86 - ha) - eq) / 60 + off;
}
function holiday(d) { try { const p = Object.fromEntries(new Intl.DateTimeFormat('en-u-ca-hebrew', { day: 'numeric', month: 'long' }).formatToParts(d).map(x => [x.type, x.value])); return !!{ Tishri: [1, 2, 10, 15, 22], Nisan: [15, 21], Sivan: [6] }[p.month]?.includes(+p.day); } catch { return false; } }
const rest = d => d.getDay() === 6 || holiday(d);
function check() {                                // Haim roule-t-il ? Sinon on propose le créneau le plus proche
  const d = day(st.date), now = new Date(), sun = sunset(d), end = Math.floor((sun - .33 - 2) * 2) / 2, start = Math.ceil((sun + .62 + 1) * 2) / 2, next = f => { let e = f; do e = plus(e, 1); while (rest(e) || e.getDay() === 5); return { date: iso(e), hour: st.hour }; };
  if (st.date < iso(now) || (st.date === iso(now) && st.hour <= now.getHours() + now.getMinutes() / 60)) return { t: 'Cette heure est déjà passée.', fix: next(now) };
  if (holiday(d)) return { t: 'C’est un jour de fête, je ne roule pas.', fix: next(d) };
  if ((d.getDay() === 5 || holiday(plus(d, 1))) && st.hour > end) return { t: `Je m’arrête 2 h avant l’entrée de Chabbat ou de la fête, vers ${hm(end)}.`, fix: { date: st.date, hour: end } };
  if (d.getDay() === 6 && st.hour < start) return holiday(plus(d, 1)) ? { t: 'C’est un jour de fête, je ne roule pas.', fix: next(d) } : { t: `Le samedi, je reprends 1 h après la sortie, vers ${hm(start)}.`, fix: { date: st.date, hour: start } };
  return { ok: true, t: 'Je roule à cette heure-là.' };
}

/* ---------- la phrase à compléter ---------- */
const words = () => ['Venez me chercher à ', '{from}', ', direction ', '{to}', ', le ', '{date}', ' à ', '{hour}', st.pax > 1 ? '. Nous serons ' : '. Ce sera juste pour ', '{pax}', '.'];
const val = n => n === 'from' || n === 'to' ? CITY[st[n]] : n === 'date' ? dt(st.date) : n === 'hour' ? hm(st.hour) : PAX[st.pax - 1], LAB = { from: 'Départ', to: 'Arrivée', date: 'Date', hour: 'Heure', pax: 'Passagers' };
const sentence = () => words().map(p => p[0] === '{' ? val(p.slice(1, -1)) : p).join('');
function field(n) {
  const l = document.createElement('label'), b = document.createElement('b'), e = document.createElement(n === 'date' ? 'input' : 'select'); l.className = 'mot'; l.dataset.k = n; e.id = 'c-' + n; e.setAttribute('aria-label', LAB[n]);
  if (n === 'date') { e.type = 'date'; e.min = iso(new Date()); e.addEventListener('click', () => { try { e.showPicker(); } catch { } }); } else (n === 'pax' ? PAX.map((w, i) => [i + 1, w]) : n === 'hour' ? Array.from({ length: 48 }, (_, i) => [i / 2, hm(i / 2)]) : Object.entries(CITY)).forEach(([v, t]) => e.add(new Option(t, v)));
  e.addEventListener('change', () => { if (e.value) pick(n, n === 'pax' || n === 'hour' ? +e.value : e.value); }); l.append(b, e); return l;
}
function pick(n, v) { if ((n === 'from' || n === 'to')) { const o = n === 'from' ? 'to' : 'from'; if (st[o] === v) st[o] = st[n]; } st[n] = v; draw(); }
let built = null;
function draw() {
  const ph = $('#phrase'), one = st.pax > 1, act = document.activeElement?.id;
  if (built !== one) {                            // chaque case reste collée à sa ponctuation
    built = one; const P = words(), out = []; P.forEach((_, i) => { const p = P[i]; if (p[0] !== '{') { if (p) out.push(document.createTextNode(p)); return; } const s = document.createElement('span'), n = (P[i + 1] || '').match(/^[,.]+/); s.className = 'lie'; s.append(field(p.slice(1, -1))); if (n) { s.append(n[0]); P[i + 1] = P[i + 1].slice(n[0].length); } out.push(s); });
    ph.replaceChildren(...out); if (act?.startsWith('c-')) document.getElementById(act)?.focus({ preventScroll: true });
  }
  ph.querySelectorAll('.mot').forEach(l => { l.firstChild.textContent = val(l.dataset.k); l.lastChild.value = st[l.dataset.k]; });
  const c = check(), a = $('#envoyer'), fx = $('#creneau'), air = st.from === 'tlv' || st.to === 'tlv'; $('#etat').textContent = c.t; $('#etat').classList.toggle('non', !c.ok); $('#vol').hidden = !air;
  fx.hidden = !!c.ok; if (!c.ok) { fx.textContent = 'Choisir ' + (c.fix.date !== st.date ? dt(c.fix.date) + ' à ' : '') + hm(c.fix.hour); fx.onclick = () => { Object.assign(st, c.fix); draw(); a.focus({ preventScroll: true }); }; }
  const vol = st.vol.trim().toUpperCase();
  if (c.ok) { a.href = wa(`Bonjour Haim.\n\n${sentence()}${air && vol ? `\nVol ${vol}.` : ''}\n\nPouvez-vous me donner votre prix ? Merci !`); a.removeAttribute('aria-disabled'); } else { a.removeAttribute('href'); a.setAttribute('aria-disabled', 'true'); }
  route();
}

/* ---------- la carte : côte, eau et routes seulement ---------- */
const Z = 186, X = l => (l - 34.42) * Z * .85, Y = l => (33.08 - l) * Z, plan = $('#plan'), svg = (t, o) => { const e = document.createElementNS('http://www.w3.org/2000/svg', t); for (const a in o) e.setAttribute(a, o[a]); return e; };
const curve = P => P.reduce((d, p, i) => { if (!i) return `M${p}`; const a = P[Math.max(0, i - 2)], b = P[i - 1], n = P[Math.min(P.length - 1, i + 1)], f = .16; return d + `C${b[0] + (p[0] - a[0]) * f},${b[1] + (p[1] - a[1]) * f} ${p[0] - (n[0] - b[0]) * f},${p[1] - (n[1] - b[1]) * f} ${p}`; }, '');
let seen = '', anim = 0;
{
  plan.setAttribute('viewBox', `-6 -4 ${X(35.66) + 12} ${Y(29.5) + 10}`);
  const coast = [[35.10, 33.08], [35.075, 32.95], [35.068, 32.91], [35.03, 32.84], [34.985, 32.835], [34.955, 32.83], [34.945, 32.70], [34.915, 32.56], [34.885, 32.45], [34.85, 32.33], [34.82, 32.18], [34.757, 32.06], [34.72, 31.93], [34.635, 31.80], [34.55, 31.68], [34.50, 31.60]].map(([a, b]) => [X(a), Y(b)]);
  const lake = P => curve([...P, P[0]].map(([a, b]) => [X(a), Y(b)])) + 'Z';
  plan.append(...E.map(([a, b]) => svg('path', { class: 'reseau', d: `M${X(N[a][0])},${Y(N[a][1])}L${X(N[b][0])},${Y(N[b][1])}` })), svg('path', { class: 'cote', d: curve(coast) }), svg('path', { class: 'eau', d: lake([[35.60, 32.89], [35.64, 32.81], [35.60, 32.72], [35.55, 32.76], [35.54, 32.85]]) }), svg('path', { class: 'eau', d: lake([[35.53, 31.76], [35.56, 31.60], [35.53, 31.38], [35.46, 31.33], [35.42, 31.48], [35.46, 31.66]]) }), svg('path', { class: 'eau', d: lake([[35.42, 31.27], [35.44, 31.16], [35.40, 31.08], [35.38, 31.18]]) }));
  Object.keys(CITY).forEach(c => plan.append(svg('circle', { class: 'pt', 'data-c': c, cx: X(N[c][0]), cy: Y(N[c][1]), r: 3.4 }))); plan.append(svg('path', { id: 'trace' }), svg('circle', { class: 'rond', id: 'ra', r: 11 }), svg('circle', { class: 'rond', id: 'rb', r: 11 }), svg('circle', { id: 'auto', r: 7.5 }));
  $('#villes').append(...Object.entries(CITY).map(([c, t]) => { const li = document.createElement('li'), b = document.createElement('button'); b.type = 'button'; b.dataset.c = c; b.textContent = t[0].toUpperCase() + t.slice(1); b.addEventListener('click', () => { if (c !== st.from) pick('to', c); else pick('from', st.to); }); li.append(b); return li; }));
}
function route(play) {
  const key = st.from + st.to; if (key === seen && !play) return; seen = key; const p = path(st.from, st.to), T = $('#trace'), m = Math.round(p.min / 5) * 5, h = Math.floor(m / 60), a = $('#auto');
  T.setAttribute('d', curve(p.nodes.map(n => [X(N[n][0]), Y(N[n][1])]))); const L = T.getTotalLength(); T.style.strokeDasharray = L; [['#ra', st.from], ['#rb', st.to]].forEach(([s, c]) => { $(s).setAttribute('cx', X(N[c][0])); $(s).setAttribute('cy', Y(N[c][1])); });
  $$('#villes button').forEach(b => { b.setAttribute('aria-pressed', String(b.dataset.c === st.to)); b.classList.toggle('dep', b.dataset.c === st.from); }); $$('#plan .pt').forEach(e => e.classList.toggle('on', [st.from, st.to].includes(e.dataset.c)));
  const d = $('#duree'), s = document.createElement('small'); s.textContent = 'Durée moyenne, hors bouchons. Pour changer le départ, touchez-le dans la liste.'; d.replaceChildren(`De ${CITY[st.from]} à ${CITY[st.to]}, environ ${h ? h + ' h' + (m % 60 ? ' ' + pad(m % 60) : '') : m + ' min'}.`, s);
  cancelAnimationFrame(anim); const t0 = performance.now(), D = calm ? 1 : 900 + Math.min(1300, L * 3), f = now => { const u = k((now - t0) / D), e = u < .5 ? 4 * u ** 3 : 1 - (-2 * u + 2) ** 3 / 2, q = T.getPointAtLength(L * e); T.style.strokeDashoffset = L * (1 - e); a.setAttribute('cx', q.x); a.setAttribute('cy', q.y); if (u < 1) anim = requestAnimationFrame(f); }; anim = requestAnimationFrame(f);
}

/* ---------- mise en route ---------- */
{ let d = new Date(); do d = plus(d, 1); while (rest(d) || d.getDay() === 5); st.date = iso(d); }
const boot = d => { if (d && d.date) { Object.assign(st, d); $('#c-vol').value = st.vol; } draw(); };
$('#c-vol').addEventListener('input', e => { st.vol = e.target.value; draw(); });
$$('[data-wa]').forEach(e => e.href = wa('Bonjour Haim, je voudrais organiser un trajet.'));
boot();
{ const h = window.claude?.hot; h?.snapshot?.(() => ({ ...st })); h?.ready ? h.ready(boot) : boot(h?.data); }
const rail = $('#rail'); $$('[data-p]').forEach(b => b.addEventListener('click', () => { const i = [...rail.children], x = rail.scrollLeft, w = i.map(e => e.offsetLeft - i[0].offsetLeft), n = w.findIndex(v => v > x - 8), j = k((w[n] - x > 8 ? n - 1 : n) + +b.dataset.p, 0, i.length - 1); rail.scrollTo({ left: w[j], behavior: calm ? 'auto' : 'smooth' }); }));
const vis = new Map(), io = new IntersectionObserver(L => { L.forEach(e => { vis.set(e.target.id, e.isIntersecting); if (e.target.id === 'plan' && e.isIntersecting && !plan.dataset.vu) { plan.dataset.vu = 1; route(true); } }); $('#barre').classList.toggle('la', !['film', 'trajet', 'fin', 'carte'].some(i => vis.get(i))); }, { threshold: 0 });
['film', 'trajet', 'fin', 'carte', 'plan'].forEach(i => io.observe(document.getElementById(i)));
if (!calm) { const f = $('#haim figure'), im = f.querySelector('img'); addEventListener('scroll', () => { const r = f.getBoundingClientRect(); if (r.bottom > 0 && r.top < innerHeight) im.style.transform = `translateY(${-7.4 * k((innerHeight - r.top) / (innerHeight + r.height))}%)`; }, { passive: true }); }
