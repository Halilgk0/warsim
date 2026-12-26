// Yalnız AST etiketleyici: node etiket.cjs dosya[:ss:t] ...  (metin modeli inmeden çalışır)
const { execFileSync } = require('child_process'); const FF = 'C:/Users/Helss_0/OneDrive/Masaüstü/projeler/warsim/tools/rec/node_modules/ffmpeg-static/ffmpeg.exe';
(async () => {
  const T = await import('@huggingface/transformers'); T.env.localModelPath = __dirname + '/model/'; T.env.allowRemoteModels = false;
  const tag = await T.pipeline('audio-classification', 'Xenova/ast-finetuned-audioset-10-10-0.4593', { dtype: 'fp32' });
  for (const q of process.argv.slice(2)) {
    const [f, ss, t] = q.split('@'); const b = execFileSync(FF, ['-nostdin', '-loglevel', 'error', ...(ss ? ['-ss', ss] : []), ...(t ? ['-t', t] : []), '-i', f, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], { maxBuffer: 1 << 30 });
    let a = new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.length - (b.length % 4))); if (a.length < 16000) { const c = new Float32Array(16000); c.set(a); a = c; }
    const g = await tag(a, { top_k: 5 }); console.log((f.split('/').pop() + (ss ? ` ${ss}+${t}` : '')).padEnd(24), g.map((x) => `${x.label} ${(x.score * 100).toFixed(0)}`).join(' | '));
  }
})().catch((e) => { console.error('HATA', String(e.stack || e).slice(0, 700)); process.exit(1); });
