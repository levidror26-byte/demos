// décode les images à part, pour ne jamais bloquer le défilement
onmessage = async ({ data: [id, b] }) => { try { const m = await createImageBitmap(b); postMessage([id, m], [m]); } catch { postMessage([id, null]); } };
