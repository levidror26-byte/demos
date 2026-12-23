/* Défilements partagés par la prise (cap_ld.py) et le montage (reel.html) : mêmes courbes des deux côtés.
   La page n'avance que par pas d'une image du reel (Q.q secondes de prise) : chaque image du montage retrouve
   ainsi une image de la prise à la bonne hauteur, et le défilement reste régulier. */
const SCROLL_TAU = 0.325;
function scrollDur(s) { return s.kind === "flick" ? s.td + SCROLL_TAU * 5.5 : s.dur; }
function scrollOff(s, t) {            // de combien la page a bougé, t secondes après le début du geste
  if (t <= 0) return 0;
  if (s.kind === "flick") {           // on tire la page (td), puis elle continue sur son élan
    const sg = s.F < 0 ? -1 : 1, A = Math.abs(s.F);
    const dd = sg * Math.min(235, Math.max(Math.min(60, A), A * s.frac)), v0 = (s.F - dd) / SCROLL_TAU;
    const u = t / s.td;
    if (u < 1) { const k = v0 * s.td / dd; return dd * ((k - 2) * u * u * u + (3 - k) * u * u); }
    return dd + v0 * SCROLL_TAU * (1 - Math.exp(-(t - s.td) / SCROLL_TAU));
  }
  const u = Math.min(1, t / s.dur);   // défilement doux fait par le navigateur (ancre, champ qui remonte au-dessus du clavier)
  const e = s.kind === "anchor" ? (u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2) : 1 - Math.pow(1 - u, 3);
  return s.D * e;
}
