// Kulak: ses dosyasını yerel iki modelle dinler. node kulak.cjs <iş.json>; iş: {sorular:[..], dosyalar:[{ad,yol,ss?,t?,ref?}]}
const { execFileSync } = require('child_process'); const fs = require('fs'); const FF = 'C:/Users/Helss_0/OneDrive/Masaüstü/projeler/warsim/tools/rec/node_modules/ffmpeg-static/ffmpeg.exe';
const pcm = (f, sr, ss, t) => { const b = execFileSync(FF, ['-nostdin', '-loglevel', 'error', ...(ss ? ['-ss', String(ss)] : []), ...(t ? ['-t', String(t)] : []), '-i', f, '-ac', '1', '-ar', String(sr), '-f', 'f32le', '-'], { maxBuffer: 1 << 30 }); return new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.length - (b.length % 4))); };
const norm = (a) => { let s = 0; for (const x of a) s += x * x; s = Math.sqrt(s); return Float32Array.from(a, (x) => x / s); }; const dot = (a, b) => a.reduce((s, x, i) => s + x * b[i], 0);
(async () => {
  const T = await import('@huggingface/transformers'); T.env.localModelPath = __dirname + '/model/'; T.env.allowRemoteModels = false; const C = 'Xenova/larger_clap_general', A = 'Xenova/ast-finetuned-audioset-10-10-0.4593'; const O = { dtype: 'fp32' };
  const job = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')); const [tok, tm, proc, am, tag] = await Promise.all([T.AutoTokenizer.from_pretrained(C), T.ClapTextModelWithProjection.from_pretrained(C, O), T.AutoProcessor.from_pretrained(C), T.ClapAudioModelWithProjection.from_pretrained(C, O), T.pipeline('audio-classification', A, O)]);
  const Q = job.sorular; const { text_embeds } = await tm(tok(Q.map((q) => q.en), { padding: true, truncation: true })); const D = text_embeds.dims[1]; const qv = Q.map((_, i) => norm(text_embeds.data.slice(i * D, (i + 1) * D)));
  const out = []; let ok = 0, n = 0; const emb = {};
  for (const f of job.dosyalar) {
    let a = pcm(f.yol, 48000, f.ss, f.t); if (a.length < 48000) { const b = new Float32Array(48000); b.set(a); a = b; } let pk = 0; for (const x of a) pk = Math.max(pk, Math.abs(x)); a = a.map((x) => (x / (pk || 1)) * 0.9);
    const e = norm((await am(await proc(a))).audio_embeds.data); emb[f.ad] = e; const s = qv.map((v) => dot(v, e)); const ex = s.map((x) => Math.exp(x * 30)); const z = ex.reduce((p, c) => p + c, 0); const r = Q.map((q, i) => [q.tr, ex[i] / z, q.id]).sort((x, y) => y[1] - x[1]);
    let b = pcm(f.yol, 16000, f.ss, f.t); if (b.length < 16000) { const c = new Float32Array(16000); c.set(b); b = c; } const g = (await tag(b, { top_k: 4 })).map((x) => `${x.label} ${(x.score * 100).toFixed(0)}`); if (f.dogru) { n++; if (f.dogru.split(',').includes(r[0][2])) ok++; }
    out.push(`${f.dogru ? (f.dogru.split(',').includes(r[0][2]) ? 'DOĞRU ' : 'YANLIŞ') : '      '} ${f.ad.padEnd(16)} ${r.slice(0, 3).map((x) => `${x[0]} %${(x[1] * 100).toFixed(0)}`).join(', ')}  ||  ${g.join(', ')}`);
  }
  console.log(out.join('\n')); if (n) console.log(`\nbildiği: ${ok}/${n}`); for (const [x, y] of job.kiyas ?? []) console.log(`benzerlik ${x} ~ ${y}: ${dot(emb[x], emb[y]).toFixed(2)}`);
})().catch((e) => { console.error('HATA', String(e.stack || e).slice(0, 900)); process.exit(1); });
