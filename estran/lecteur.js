// Lecteur d'images : les images arrivent par paquets, sont décodées juste avant d'être montrées, puis oubliées.
let postes = null, tour = 0, no = 0; const attente = new Map();
const ici = b => createImageBitmap(b).catch(() => null);
function ouvrir() {
  postes = [];
  try {
    for (let i = 0; i < 2; i++) { const w = new Worker(new URL('decode.js', import.meta.url)); w.onmessage = ({ data: [id, m] }) => { attente.get(id)?.ok(m); attente.delete(id); }; w.onerror = fermer; postes.push(w); }
    setTimeout(() => { if (attente.size && !postes.vu) fermer(); }, 2500);
  } catch { fermer(); }
}
function fermer() { postes?.forEach(w => w.terminate()); postes = []; attente.forEach(({ b, ok }) => ici(b).then(ok)); attente.clear(); }   // sans poste à part, on décode dans la page
const decoder = b => { if (!postes) ouvrir(); if (!postes.length) return ici(b); return new Promise(ok => { const id = ++no; attente.set(id, { b, ok: m => { if (postes) postes.vu = true; ok(m); } }); postes[tour++ % postes.length].postMessage([id, b]); }); };

export class Lecteur {
  constructor(canvas, n, base = 0) { Object.assign(this, { c: canvas, g: canvas.getContext('2d'), n, base, file: [], bmp: new Map(), cours: new Set(), voulu: [], vu: -1, neuf: () => { } }); }
  // paquet : plusieurs images à la suite dans un même fichier
  async charger(url, [ids, tailles]) { try { const r = await fetch(url); if (!r.ok) return false; const b = await r.blob(); let o = 0; ids.forEach((i, j) => { this.file[i] = b.slice(o, o += tailles[j], 'image/webp'); }); this.pomper(); return true; } catch { return false; } }
  vouloir(liste) { this.voulu = [...new Set(liste)]; const v = new Set(this.voulu); if (this.bmp.size > 18) for (const [i, b] of this.bmp) { if (this.bmp.size <= 18) break; if (!v.has(i) && i !== this.vu && !(this.base && i % this.base === 0)) { b.close(); this.bmp.delete(i); } } this.pomper(); }
  pomper() {
    for (const i of this.voulu) { if (this.cours.size >= 4) return; this.prendre(i); }
    if (this.base) for (let i = 0; i < this.n && this.cours.size < 2; i += this.base) this.prendre(i);
  }
  prendre(i) { if (!this.file[i] || this.bmp.has(i) || this.cours.has(i)) return; this.cours.add(i); decoder(this.file[i]).then(m => { this.cours.delete(i); if (m) { this.bmp.set(i, m); this.neuf(i); } else this.file[i] = null; this.pomper(); }); }
  proche(n) { let r = -1, e = 1e9; for (const i of this.bmp.keys()) { const d = Math.abs(i - n); if (d < e) { e = d; r = i; } } return r; }
  montrer(n, apres) { const i = this.proche(n); if (i < 0 || i === this.vu) return i >= 0; const { g, c } = this; g.globalCompositeOperation = 'copy'; g.drawImage(this.bmp.get(i), 0, 0, c.width, c.height); g.globalCompositeOperation = 'source-over'; apres?.(g, c); this.vu = i; return true; }
  vider() { this.bmp.forEach(b => b.close()); this.bmp.clear(); this.vu = -1; }
}
