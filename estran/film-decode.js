// décode le film à part. Chaque image vidéo contient la couleur en haut et la transparence en bas : on les réunit ici.
let C = [], file = Promise.resolve();
const programme = c => {
  const o = new OffscreenCanvas(c.l, c.h), g = o.getContext('webgl', { alpha: true, antialias: false, depth: false }); if (!g) throw 0;
  const s = (t, x) => { const h = g.createShader(t); g.shaderSource(h, x); g.compileShader(h); return h; }, p = g.createProgram();
  g.attachShader(p, s(g.VERTEX_SHADER, 'attribute vec2 a;varying vec2 v;void main(){v=vec2(a.x*.5+.5,.5-a.y*.5);gl_Position=vec4(a,0.,1.);}'));
  g.attachShader(p, s(g.FRAGMENT_SHADER, `precision highp float;varying vec2 v;uniform sampler2D t;void main(){float e=.75/${(c.h * 2).toFixed(1)};float y=clamp(v.y*.5,e,.5-e);float m=clamp((texture2D(t,vec2(v.x,y+.5)).g-.03)/.94,0.,1.);gl_FragColor=vec4(texture2D(t,vec2(v.x,y)).rgb*m,m);}`));
  g.linkProgram(p); if (!g.getProgramParameter(p, g.LINK_STATUS)) throw 0; g.useProgram(p);
  g.bindBuffer(g.ARRAY_BUFFER, g.createBuffer()); g.bufferData(g.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), g.STATIC_DRAW); const a = g.getAttribLocation(p, 'a'); g.enableVertexAttribArray(a); g.vertexAttribPointer(a, 2, g.FLOAT, false, 0, 0);
  g.bindTexture(g.TEXTURE_2D, g.createTexture()); for (const k of [g.TEXTURE_WRAP_S, g.TEXTURE_WRAP_T]) g.texParameteri(g.TEXTURE_2D, k, g.CLAMP_TO_EDGE); for (const k of [g.TEXTURE_MIN_FILTER, g.TEXTURE_MAG_FILTER]) g.texParameteri(g.TEXTURE_2D, k, g.LINEAR);
  return f => { g.viewport(0, 0, c.l, c.h); g.texImage2D(g.TEXTURE_2D, 0, g.RGB, g.RGB, g.UNSIGNED_BYTE, f); g.drawArrays(g.TRIANGLES, 0, 3); if (g.isContextLost()) throw 0; return o.transferToImageBitmap(); };
};
const conf = c => ({ codec: c.codec, description: c.description, codedWidth: c.l, codedHeight: c.h * 2 });
async function groupe(n, d) {
  const c = C[n], out = []; c.unir ||= programme(c); let rate = null;
  if (!c.dec || c.dec.state === 'closed') { c.dec = new VideoDecoder({ output: f => c.sortie(f), error: e => c.echec(e) }); c.dec.configure(conf(c)); }
  c.sortie = f => { try { out.push(c.unir(f)); } catch (e) { rate = e || 1; } finally { f.close(); } }; c.echec = e => { rate = e; };
  d.forEach((data, i) => c.dec.decode(new EncodedVideoChunk({ type: i ? 'delta' : 'key', timestamp: i * 33333, data }))); await c.dec.flush(); if (rate || out.length !== d.length) throw rate || 0; return out;
}
onmessage = ({ data: m }) => {
  if (m.couches) { C = m.couches; (async () => { let ok = !!self.VideoDecoder && !!self.OffscreenCanvas; try { for (const c of C) ok &&= (await VideoDecoder.isConfigSupported(conf(c))).supported; } catch { ok = false; } postMessage({ pret: ok }); })(); }
  else file = file.then(async () => { const t = performance.now(), r = await groupe(m.c, m.d); postMessage({ id: m.id, r, ms: (performance.now() - t) / r.length }, r); }).catch( () => postMessage({ id: m.id, r: null }));
};
