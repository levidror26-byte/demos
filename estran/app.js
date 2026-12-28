// Estran : le film de la montre suit le défilement, puis on choisit la couleur du cadran.
import { REPERES } from './reperes.js';
import { TEMPS, PAQUETS, TOURS } from './images.js';
import { Lecteur } from './lecteur.js';
import { Film } from './film.js';
const $ = s => document.querySelector(s), k = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), S = (a, b, v) => { v = k((v - a) / (b - a)); return v * v * (3 - 2 * v); }, fen = (a, b, c, d, v) => S(a, b, v) * (1 - S(c, d, v)), mix = (a, b, t) => a.map((x, i) => Math.round(x + (b[i] - x) * t));
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches, nn = i => String(i).padStart(3, '0');

/* ---------- le film ----------
   t = nombre d'écrans défilés. CLE relie t au numéro d'image, avec une courbe douce entre les repères. */
{
  const CLE = [[0, 0], [.4, 3], [1.65, 34.5], [2.15, 38], [3.1, 78], [3.65, 87], [6.9, 131], [7.6, 139], [8.5, 163], [8.95, 171], [9.8, 206], [10.2, 209]], N = CLE.length;
  let tan = [], fin = 209; const regler = f => { fin = f; CLE[N - 2][1] = f - 2; CLE[N - 1][1] = f; const p = CLE.slice(1).map((c, i) => (c[1] - CLE[i][1]) / (c[0] - CLE[i][0])); tan = CLE.map((_, i) => i && i < N - 1 ? 2 * p[i - 1] * p[i] / (p[i - 1] + p[i]) : 0); };
  const image = t => { t = k(t, 0, CLE[N - 1][0]); let i = 0; while (i < N - 2 && t > CLE[i + 1][0]) i++; const [a, x] = CLE[i], [b, y] = CLE[i + 1], h = b - a, u = (t - a) / h, v = u * u, w = v * u; return (2 * w - 3 * v + 1) * x + (w - 2 * v + u) * h * tan[i] + (3 * v - 2 * w) * y + (w - v) * h * tan[i + 1]; };
  const film = $('#film'), scene = $('#scene'), c = $('#toile'), img = $('#affiche'), halo = $('#halo'), MER = ['#g0', '#g2', '#g3'].map($), DIT = ['#d0', '#d1', '#d2', '#d3', '#d4'].map($), on = [];
  const PIECES = [['lunette', 'Lunette', 'Céramique, 120 crans. Elle ne recule jamais.', 78, 83.5], ['verre', 'Verre', 'Saphir bombé, traité contre les reflets.', 83.5, 87], ['aiguilles', 'Aiguilles', 'Pleines de matière lumineuse.', 87, 91.8], ['cadran', 'Cadran', 'Des vagues gravées sous la laque.', 91.8, 99], ['boite', 'Boîte', 'Un bloc d’acier, couronne vissée.', 99, 106.5], ['fond', 'Fond', 'Saphir, vissé sur double joint.', 106.5, 113], ['rotor', 'Rotor', 'Vos gestes le lancent, il remonte la montre.', 113, 119.5], ['ponts', 'Ponts', 'Décorés comme le sable à marée basse.', 119.5, 128]];
  const LI = PIECES.map(([, nom, mot], i) => { const li = document.createElement('li'), s = document.createElement('span'), b = document.createElement('b'), p = document.createElement('span'); b.textContent = nom; p.textContent = mot; s.append(b, p); li.append(document.createElement('i'), s); if (i % 2) li.className = 'g'; return li; }); $('#noms').append(...LI);
  // mots géants derrière la montre : [texte, apparaît (de, à), disparaît (de, à), ligne, glisse en x (vw), monte en y (vh), force ordi, force téléphone]
  const MOTS = [['À CŒUR', 19, 25, 40, 45, -1, 26, 0, .94, .94], ['OUVERT', 20, 27, 41, 46, 1, -26, 0, .94, .94], ['PIÈCE', 45, 51, 60, 68, -1, 0, 46, .94, .94], ['PAR PIÈCE', 46, 53, 70, 77, 1, 0, 62, .94, .94],
    ['CÉRAMIQUE', 77, 80, 85, 90, 0, 0, 30, .11, .2], ['LAGON', 90, 93, 97, 100, 0, 0, 34, .12, .22], ['ACIER', 98, 101, 105, 108, 0, 0, 34, .13, .22], ['AUTOMATIQUE', 110, 113, 119, 123, 0, 0, 34, .12, .2], ['28 800', 126, 131, 138, 143, 0, 14, 0, .2, .26], ['PLUS BAS', 142, 146, 153, 158, 0, 0, 40, .92, .92]
  ].map(([mot, ...v]) => { const p = document.createElement('p'); p.className = 'mer mot'; p.setAttribute('aria-hidden', 'true'); p.textContent = mot; halo.after(p); return { p, v }; });
  // TEMPS[j] = moment du film de l'image j : les images sont plus serrées là où ça bouge vite
  const NI = TEMPS.length, L = new Lecteur(c, NI), TAU = 120, FIN = 10.2;
  const numero = f => { let a = 0, b = NI - 1; while (b - a > 1) { const m = a + b >> 1; TEMPS[m] <= f ? a = m : b = m; } return f - TEMPS[a] < TEMPS[b] - f ? a : b; };
  let V = new Film(c, NI), charger = () => { }, haute = false, W = 1, H = 1, box = null, goal = 0, avant = 0, vite = 0, vit = 0, cur = 0, raf = 0, last = 0, bord = false, fonduV, fonduH;
  // n'écrire dans la page que ce qui change
  const memo = new Map(), met = (e, p, v) => { let m = memo.get(e); if (!m) memo.set(e, m = {}); if (m[p] !== v) e.style[p] = m[p] = v; }, opa = (e, o) => { o = o < .01 ? 0 : o > .99 ? 1 : +o.toFixed(3); met(e, 'opacity', o); met(e, 'visibility', o ? 'visible' : 'hidden'); return o; };
  const fondu = (g, c) => { if (!haute && !bord) return; g.globalCompositeOperation = 'destination-out'; if (haute) { g.fillStyle = fonduV; g.fillRect(0, 0, c.width, c.height * .08); g.fillRect(0, c.height * .92, c.width, c.height * .08); } else { g.fillStyle = fonduH; g.fillRect(0, 0, c.width * .07, c.height); g.fillRect(c.width * .93, 0, c.width * .07, c.height); } g.globalCompositeOperation = 'source-over'; };
  const degrade = (x, y, a) => { const d = L.g.createLinearGradient(0, 0, x, y); d.addColorStop(0, '#000'); d.addColorStop(a, '#0000'); d.addColorStop(1 - a, '#0000'); d.addColorStop(1, '#000'); return d; };
  function preparer(w) { const l = [w], p0 = w; let p = cur, v = vit; for (let j = 1; j <= 7; j++) { p += (k(goal + v * j, 0, FIN) - p) * (1 - Math.exp(-16.7 / TAU)); l.push(numero(image(p))); } vite = raf ? Math.abs(l[1] - p0) : 0; if (V) V.viser(w, l.slice(1), vite); for (const d of [1, -1, 2, -2, 3, -3]) if (w + d >= 0 && w + d < NI) l.push(w + d); l.push(numero(image(goal))); L.vouloir(l); }
  // les vraies images dès qu'elles sont là, le film léger pour combler
  function montrer(w) { if (!V) return L.montrer(w, fondu); const i = L.proche(w), e = i < 0 ? 1e9 : Math.abs(i - w); if (e <= (raf ? Math.min(3, 1 + vite) : 0)) { V.vu = V.qual = -1; return L.montrer(w, fondu); } const t = V.vu; if (V.montrer(w, fondu)) { if (V.vu !== t) L.vu = -1; return true; } return e < 1e9 && L.montrer(w, fondu); }
  function paint() {
    const f = image(cur), w = numero(f); bord = f > 46 && f < 71; preparer(w); if (montrer(w)) met(img, 'visibility', 'hidden');
    const nuit = (.16 * S(84, 102, f) + .84 * S(101, 119, f)) * (1 - S(174, 190, f)); met(scene, 'backgroundColor', `rgb(${mix([222, 224, 223], [3, 16, 22], nuit)})`); met(scene, 'color', nuit > .5 ? '#eaf6f4' : '#10262c'); opa(halo, 1 - nuit);
    // lettres géantes : elles glissent derrière la montre
    const G = [[1 - S(9, 20, f), -cur * 7], [S(fin - 8, fin - 2, f) * .92, (fin - f) * .5], [fen(158, 164, 172, 180, f) * .95, (168 - f) * .5]];
    MER.forEach((m, i) => { if (opa(m, G[i][0])) met(m, 'transform', `translate3d(calc(-50% + ${(50 + G[i][1]).toFixed(3)}vw), -50%, 0)`); });
    MOTS.forEach(({ p, v: [a, b, c, d, l, x, y, o, m] }) => { const u = k((f - a) / (d - a)) - .5; if (opa(p, fen(a, b, c, d, f) * (haute ? m : o))) met(p, 'transform', `translate3d(calc(-50% - ${(u * x).toFixed(3)}vw), calc(-50% + ${(l * 58).toFixed(0)}% - ${((u * y + (haute || !l || H < 480 ? 0 : 9)) / 100 * H).toFixed(1)}px), 0)`); });
    const D = [1 - S(.18, .5, cur), fen(29, 33, 39, 43, f), fen(129, 133, 138.5, 143, f), fen(159, 164, 171, 176, f), S(fin - 7, fin - 2, f)];
    DIT.forEach((m, i) => { const a = opa(m, D[i]), v = a > .04; if (i && a) met(m, 'transform', `translate3d(0,${((1 - a) * 16).toFixed(1)}px,0)`); if (on[i] !== v) { on[i] = v; m.inert = !v; } });
    PIECES.forEach(([id, , , a, b], i) => {
      const li = LI[i]; let o;
      if (haute) o = fen(a, a + 1.1, b - 1.1, b, f);
      else {
        const R = REPERES.p[id], u = k(f - REPERES.de, 0, R.length - 1.001), r = u | 0, q = R[r].map((v, j) => v + (R[r + 1][j] - v) * (u - r)), y = q[1]; o = id === 'lunette' ? fen(75, 80, 86, 90, f) * S(.1, .2, y) : fen(75, 80, 128, 131, f) * fen(.2, .3, .68, .8, y);
        if (o > .01) { const s = i % 2 ? -1 : 1, x = box.x + (q[0] + s * (q[2] * REPERES.r[id] + .014)) * box.w; met(li, 'transform', `translate3d(${x.toFixed(1)}px,${(box.y + y * box.h).toFixed(1)}px,0) translate(${s > 0 ? 0 : -100}%,-50%)`); }
      }
      opa(li, o);
    });
  }
  const step = now => { const dt = Math.min(50, now - (last || now - 8)); last = now; vit = vit * .6 + (goal - avant) * .4; avant = goal; cur += (goal - cur) * (1 - Math.exp(-dt / TAU)); if (Math.abs(goal - cur) < .0006) cur = goal; paint(); charger(); if (cur === goal) { raf = last = vit = 0; preparer(numero(image(cur))); } else raf = requestAnimationFrame(step); };
  const read = () => { const r = film.getBoundingClientRect(); goal = k(-r.top / H, 0, FIN); if (r.bottom > -H && !raf) raf = requestAnimationFrame(step); };
  const size = () => { W = scene.clientWidth; H = scene.clientHeight; haute = H > W; const r = c.getBoundingClientRect(), s = scene.getBoundingClientRect(); box = { x: r.left - s.left, y: r.top - s.top, w: r.width, h: r.height }; regler(r.width < W ? 196 : 209); L.vu = -1; if (V) V.vu = V.qual = -1; MOTS.forEach(({ p, v }) => { p.style.fontSize = '100px'; p.style.fontSize = `${Math.min(100 * W * .95 / p.offsetWidth, H * (haute ? .42 : v[4] ? .33 : .42)).toFixed(1)}px`; }); };   // montre plus étroite que l’écran : on s’arrête avant qu’elle touche le bord
  if (calm) { c.hidden = true; $('#noms').hidden = true; DIT.slice(1).forEach(m => m.hidden = true); MER.forEach((m, i) => { m.hidden = !!i; m.style.transform = 'translate(-50%,-50%)'; m.style.left = '50%'; }); }
  else {
    fonduV = degrade(0, c.height, .07); fonduH = degrade(c.width, 0, .06); L.neuf = i => { if (!raf) { const w = numero(image(cur)); if (Math.abs(i - w) < Math.abs(L.vu - w) || L.vu < 0) paint(); } };
    size(); addEventListener('resize', () => { size(); paint(); read(); }); addEventListener('scroll', read, { passive: true }); paint(); read(); document.fonts?.ready.then(() => { size(); paint(); });
    // le film en vidéo légère ; si le navigateur ne sait pas la lire, on prend les images simples
    const simple = () => { V = null; L.base = 64; L.vu = -1; charger = images; charger(); paint(); };
    V.neuf = () => { if (!raf) paint(); }; V.avance = () => images(); V.panne = simple; charger = () => { V?.charger(); images(); }; V.ouvrir().then(ok => { if (!ok) V?.abandon(); else V?.pomper(); }); charger();
    // images simples : une sur 8 pour tout le film, puis une sur 4, puis le reste autour de l'endroit où l'on est
    const reste = PAQUETS.map((p, i) => ({ i, p, m: p[0][p[0].length >> 1], rang: p[2] }));
    const suivant = () => { const n = numero(image(cur)) + (V ? 4 : 10), P = V ? (V.debit < 1200 ? 30 : 200) : 0; let b = -1, s = 1e9; reste.forEach((r, j) => { const d = Math.abs(r.m - n), v = r.rang ? d + 1000 + (r.rang > 1 ? 120 : 0) : d; if (P ? d < s && d < P + (r.rang < 2 ? 36 : 8) : v < s && (r.rang < 2 || d < 260)) { s = P ? d : v; b = j; } }); return b < 0 ? null : reste.splice(b, 1)[0]; };
    let actifs = 0; function images() { const lent = V && V.debit < 1200; if (V && !V.tient(numero(image(cur)))) return; while (actifs < (lent ? 2 : 6)) { const r = suivant(); if (!r) return; actifs++; L.charger(`f2/${nn(r.i)}.webp`, r.p).then(ok => { actifs--; if (!ok && !r.x) { r.x = true; reste.push(r); } charger(); }); } }
  }
}

/* ---------- le choix du cadran ---------- */
{
  const T = {
    lagon: ['Lagon', '#0d7f88', '#0c727b', '#fff', 'L’eau claire au-dessus du sable, juste avant midi.'],
    abysse: ['Abysse', '#12315c', '#0e2647', '#fff', 'Le bleu qui reste quand le fond disparaît.'],
    corail: ['Corail', '#d4492a', '#b93a1c', '#fff', 'On vous retrouvera facilement sur le bateau.'],
    ecume: ['Écume', '#eef0ec', '#b9c6c5', '#10262c', 'Un cadran clair, comme la vague qui casse.']
  }, NA = 61, MIL = 30, sec = $('#choix'), vue = $('#vue'), c = $('#tour'), old = $('#avant'), go = old.getContext('2d'), SET = {};
  let sel = '', a = MIL, but = MIL, raf = 0, vu = false;
  const PAGE = {}, paquets = {}; for (const t in T) { PAGE[t] = new Lecteur(c, NA); PAGE[t].neuf = () => { if (t === sel && !raf) dessin(); }; }
  const charger = (t, i) => (paquets[t] ||= [])[i] ||= PAGE[t].charger(`c2/${t}-${i}.webp`, TOURS[t][i]);
  const dessin = () => { const L = PAGE[sel], n = Math.round(a), l = [n]; for (let j = 1; j < 5; j++) l.push(Math.round(a + (but - a) * (1 - .84 ** j))); for (const d of [1, -1, 2, -2]) if (n + d >= 0 && n + d < NA) l.push(n + d); L.vouloir(l); L.montrer(n); $('#astuce').classList.toggle('la', L.file.filter(Boolean).length > NA / 2); };
  const step = () => { a += (but - a) * .16; if (Math.abs(but - a) < .02) a = but; dessin(); vue.setAttribute('aria-valuenow', Math.round((a - MIL) * 40 / MIL)); raf = a === but ? 0 : requestAnimationFrame(step); };
  const vers = v => { but = k(v, 0, NA - 1); if (calm) a = but; raf ||= requestAnimationFrame(step); };
  async function choisir(t) {
    sel = t; const [nom, , fond, texte, mot] = T[t]; $('#recit').textContent = `${nom}. ${mot}`; $('#gc').textContent = nom.toUpperCase(); sec.style.setProperty('--ton', fond); sec.style.color = texte; sec.classList.toggle('clair', texte !== '#fff'); $('#mot').textContent = '';
    if (!vu) return; await charger(t, 0); await pret(t); if (sel !== t) return;
    if (!calm) { go.clearRect(0, 0, c.width, c.height); go.drawImage(c, 0, 0); old.getAnimations().forEach(x => x.cancel()); old.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 420, easing: 'ease-out', fill: 'forwards' }); c.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 260 }); }
    for (const x in PAGE) if (x !== t) PAGE[x].vider(); PAGE[t].vu = -1; dessin(); if (vu) tout(t);
  }
  // première image de la couleur prête à être montrée
  const pret = t => new Promise(ok => { const L = PAGE[t]; L.vouloir([Math.round(a), MIL]); const f = n => { if (L.bmp.size || !n) ok(); else setTimeout(f, 16, n - 1); }; f(120); });
  const tout = t => TOURS[t].forEach((_, i) => charger(t, i));
  $('#teintes').append(...Object.entries(T).map(([id, [nom, col]], i) => { const l = document.createElement('label'), e = document.createElement('input'), b = document.createElement('i'); e.type = 'radio'; e.name = 'teinte'; e.value = id; e.checked = !i; b.style.setProperty('--c', col); e.addEventListener('change', () => choisir(id)); l.append(e, b, nom); return l; }));
  let x0 = null, a0 = 0; vue.addEventListener('pointerdown', e => { x0 = e.clientX; a0 = but; vue.setPointerCapture(e.pointerId); }); vue.addEventListener('pointermove', e => { if (x0 !== null) vers(a0 + (e.clientX - x0) / Math.min(vue.clientWidth, 620) * 64); }); ['pointerup', 'pointercancel'].forEach(n => vue.addEventListener(n, () => { x0 = null; }));
  vue.addEventListener('keydown', e => { const d = { ArrowLeft: -5, ArrowDown: -5, ArrowRight: 5, ArrowUp: 5 }[e.key]; if (d) { e.preventDefault(); vers(but + d); } });
  $('#reserver').addEventListener('click', () => { $('#mot').textContent = `Belle idée, l’Estran ${T[sel][0]}. Mais c’est une démonstration : rien n’est réservé ni payé.`; });
  // rien n'est chargé ici avant que la section approche
  new IntersectionObserver((L, o) => { if (L.some(e => e.isIntersecting)) { o.disconnect(); vu = true; choisir(sel); } }, { rootMargin: '180% 0px' }).observe(sec);
  choisir('lagon');
}
