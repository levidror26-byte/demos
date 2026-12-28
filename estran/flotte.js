// Les autres montres : chacune tourne pendant que son panneau traverse l'écran.
import { Lecteur } from './lecteur.js';
import { N, FLOTTE } from './flotte-images.js';
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches, k = (v, a, b) => Math.min(b, Math.max(a, v)), actifs = new Set();
let raf = 0; const tourner = () => { raf = 0; let encore = false; for (const m of actifs) encore = m.pas() || encore; if (encore) raf = requestAnimationFrame(tourner); };
const reveil = () => { raf ||= requestAnimationFrame(tourner); };
document.querySelectorAll('#flotte li').forEach((li, rang) => {
  const nom = li.dataset.k, c = li.querySelector('canvas'), mot = li.querySelector('.geant'), L = new Lecteur(c, N), sens = rang % 2 ? 1 : -1, mil = N >> 1; let a = null, charge = false;
  const but = () => { if (calm) return mil - sens * N * .25 | 0; const r = li.getBoundingClientRect(), p = k((innerHeight - r.top) / (innerHeight + r.height), 0, 1); return mil + sens * k(.5 - 1.5 * p, -.5, .5) * (N - 1); };
  const m = { pas() { const b = but(); a = a === null ? b : a + (b - a) * .2; if (Math.abs(b - a) < .02) a = b; const n = Math.round(a), d = Math.sign(b - a) || 1; L.vouloir([n, n + d, n + 2 * d, n + 3 * d, n - d].filter(i => i >= 0 && i < N)); if (L.montrer(n)) c.classList.add('la'); mot.style.transform = `translate(calc(-50% + ${((a - mil) / N * 4).toFixed(2)}vw),-50%)`; return a !== b; }, juste: () => L.vu === Math.round(but()) };
  L.neuf = () => { L.vu = -1; reveil(); };
  new IntersectionObserver(([e]) => { if (e.isIntersecting) { if (!charge) { charge = true; const P = FLOTTE[nom].map((p, i) => () => L.charger(`k/${nom}-${i}.webp`, p).then(reveil)); P[0]().then(P[1]); } actifs.add(m); reveil(); } else { actifs.delete(m); L.vider(); } }, { rootMargin: '150% 0px' }).observe(li);
  li.querySelector('.btn').addEventListener('click', () => { li.querySelector('[role=status]').textContent = `Bon choix, la ${li.querySelector('h3').textContent}. Mais c’est une démonstration : rien n’est réservé ni payé.`; });
});
addEventListener('scroll', reveil, { passive: true }); addEventListener('resize', reveil);
