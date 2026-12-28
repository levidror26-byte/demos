// Le film en vidéo : on ne décode que les petits groupes d'images autour de l'endroit où l'on est.
import { COUCHES } from './video.js';
const octets = s => Uint8Array.from(atob(s), c => c.charCodeAt(0)), nn = i => String(i).padStart(2, '0'), GARDE = [16, 5];

export class Film {
  constructor(canvas, n) { Object.assign(this, { c: canvas, g: canvas.getContext('2d'), n, vu: -1, qual: -1, neuf: () => { }, panne: () => { }, avance: () => { }, fich: COUCHES.map(() => []), cache: COUCHES.map(() => new Map()), cours: new Map(), voulu: [], no: 0, actifs: 0, voies: 3, debit: 0, w: 0, rates: 0, temps: COUCHES.map(() => []) }); this.reste = COUCHES.flatMap((c, k) => c.s.map((_, i) => ({ k, i, m: (i + .5) * c.segment * c.pas }))); }
  // vrai si ce navigateur sait lire le film ; sinon la page garde les images simples
  ouvrir() {
    return new Promise(ok => {
      if (!self.VideoDecoder || !self.OffscreenCanvas || !self.Worker) return ok(false); let t = setTimeout(() => ok(false), 4000);
      try { this.poste = new Worker(new URL('film-decode.js', import.meta.url)); } catch { return ok(false); }
      this.poste.onerror = () => { clearTimeout(t); ok(false); this.abandon(); };
      this.poste.onmessage = ({ data: m }) => { if ('pret' in m) { clearTimeout(t); return ok(m.pret); } this.recu(m); };
      this.poste.postMessage({ couches: COUCHES.map(({ codec, description, l, h }) => ({ codec, l, h, description: octets(description) })) });
    });
  }
  abandon() { if (this.mort) return; this.mort = true; this.poste?.terminate(); this.panne(); }
  recu({ id, r, ms }) {
    const q = this.cours.get(id); this.cours.delete(id); if (this.mort) return r?.forEach(b => b.close());
    if (!r || (!this.verifie && !this.sain(r[0]))) { if (++this.rates > 2 || r) return this.abandon(); return this.pomper(); }
    this.verifie = true; const T = this.temps[q.k]; T.push(ms); if (T.length > 6) T.shift();
    if (q.k === 1 && T.length === 6 && this.lent(1) > 14) { r.forEach(b => b.close()); return this.abandon(); }   // appareil trop lent pour la vidéo : images simples
    const m = this.cache[q.k]; m.set(q.g, r); this.menage(q.k); this.neuf(); this.pomper();
  }
  // la première image décodée doit avoir un coin transparent et un centre plein
  sain(b) { const t = document.createElement('canvas'); t.width = 40; t.height = 50; const g = t.getContext('2d'); g.drawImage(b, 0, 0, 40, 50); try { const a = (x, y) => g.getImageData(x, y, 1, 1).data[3]; return a(1, 1) < 30 && a(20, 25) > 200; } catch { return true; } }
  menage(k) { const m = this.cache[k], c = COUCHES[k], ici = this.w / c.pas / c.groupe; while (m.size > GARDE[k]) { let loin = -1, d = -1; for (const g of m.keys()) { const e = Math.abs(g + .5 - ici); if (e > d) { d = e; loin = g; } } m.get(loin).forEach(b => b.close()); m.delete(loin); } }
  lent(k) { const t = [...this.temps[k]].sort((a, b) => a - b); return t[t.length >> 1] || 0; }
  // le passage autour de w est-il déjà là en version légère ?
  tient(w) { if (this.debit < 1200) return !this.reste.some(r => r.k === 1) && this.actifs === 0; return !this.reste.some(r => r.k === 1 && Math.abs(r.m - w - 60) < 130) && !this.reste.some(r => r.k === 1 && r.x); }
  a(k, w) { const c = COUCHES[k], i = Math.round(w / c.pas); return this.cache[k].get(i / c.groupe | 0)?.[i % c.groupe]; }
  groupeDe(k, w) { const c = COUCHES[k]; return Math.round(w / c.pas) / c.groupe | 0; }
  // w : image à montrer, suite : images prévues juste après, vite : images franchies par rafraîchissement
  viser(w, suite, vite) {
    this.w = w; const v = [], met = (k, x) => { if (x >= 0 && x < this.n) v.push([k, this.groupeDe(k, x)]); }, sens = (suite.at(-1) ?? w) < w ? -1 : 1;
    met(1, w); for (const x of suite) met(1, x); met(1, w + 8 * sens); met(0, w); met(1, w + 16 * sens); met(1, w - 8 * sens); for (const d of [8, 16, 32, -8, 48]) met(0, w + d * sens); this.voulu = v; this.pomper();
  }
  pomper() {
    if (this.mort || !this.poste) return;
    for (const [k, g] of this.voulu) {
      if (this.cours.size >= 2) return; if (this.cache[k].has(g) || [...this.cours.values()].some(q => q.k === k && q.g === g)) continue;
      const c = COUCHES[k], p = g * c.groupe, f = this.fich[k][p / c.segment | 0]; if (!f) continue; const o = p % c.segment;
      const d = c.s[p / c.segment | 0].slice(o, o + c.groupe).map(([a, l]) => f.slice(a, a + l)), id = ++this.no; this.cours.set(id, { k, g }); this.poste.postMessage({ id, c: k, d }, d.map(x => x.buffer));
    }
  }
  // l'image du film léger, sinon la plus proche
  montrer(w, apres) {
    let b = null, i = w, q = 1; const leger = this.a(1, w);
    if (leger) b = leger;
    else { let e = 1e9; for (const k of [1, 0]) for (const [g, l] of this.cache[k]) { const c = COUCHES[k]; l.forEach((x, j) => { const y = (g * c.groupe + j) * c.pas, d = Math.abs(y - w); if (d < e) { e = d; b = x; i = y; q = k; } }); } }
    if (!b || (i === this.vu && q === this.qual)) return !!b;
    if (this.vu >= 0 && i !== w && Math.abs(this.vu - w) <= Math.abs(i - w)) return true;
    const { g, c } = this; g.globalCompositeOperation = 'copy'; g.drawImage(b, 0, 0, c.width, c.height); g.globalCompositeOperation = 'source-over'; apres?.(g, c); this.vu = i; this.qual = q; return true;
  }
  // charge d'abord ce qui est léger et proche
  charger() {
    while (this.actifs < this.voies && !this.mort) {
      // l'aperçu du passage en cours, puis le film léger d'ici à la fin
      let b = -1, s = 1e9; this.reste.forEach((r, j) => { const d = Math.abs(r.m - this.w - 12), v = r.k === 0 ? (d < 150 ? 20 : 40 + d * .1) : r.m > this.w - 24 ? d : d * 2; if (v < s) { s = v; b = j; } }); if (b < 0) return;
      const [r] = this.reste.splice(b, 1); this.actifs++; const t = performance.now();
      fetch(`v/${COUCHES[r.k].nom}-${nn(r.i)}.mp4`).then(x => { if (!x.ok) throw 0; return x.arrayBuffer(); }).then(x => { this.fich[r.k][r.i] = new Uint8Array(x); { const v = x.byteLength * this.actifs / (performance.now() - t); this.debit = this.debit ? this.debit * .7 + v * .3 : v; this.voies = this.debit < 250 ? 2 : 5; } this.pomper(); }, () => { r.x = (r.x || 0) + 1; if (r.x < 4) setTimeout(() => { this.reste.push(r); this.charger(); }, 800 * r.x); else if (r.k === 1) this.abandon(); }).finally(() => { this.actifs--; this.charger(); this.avance(); });
    }
  }
}
