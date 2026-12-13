// Render completo de un episodio en un solo comando:
//   1) vídeo mudo 1080×1920 (Playwright → FFmpeg) + mapa de SFX
//   2) mezcla de audio (voz + música + SFX)
//   3) mux final → parte-NN/render/<parte>_final.mp4
// Uso: node tools/render_completo.mjs parte-01 [voz.wav]
import { execFileSync } from 'node:child_process';
import path from 'node:path';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const parte = process.argv[2] || 'parte-01';
const dir = path.join(root, parte);
const voz = path.resolve(process.argv[3] || path.join(dir, 'audio', 'voz_guia_tts.wav'));
const py = process.env.PYTHON || (process.platform === 'win32' ? 'python' : 'python3');
const run = (cmd, args) => { console.log('›', cmd, args.join(' ')); execFileSync(cmd, args, { stdio: 'inherit', cwd: root }); };

run('node', [path.join(root, 'engine', 'render.mjs'), parte]);
run(py, [path.join(root, 'tools', 'mezcla_audio.py'), path.join(dir, 'audio', 'sfx.json'), voz, path.join(dir, 'audio', 'mezcla.wav')]);
const out = path.join(dir, 'render', `${parte}_final.mp4`);
run('ffmpeg', ['-y', '-v', 'error', '-i', path.join(dir, 'render', 'video_mudo.mp4'), '-i', path.join(dir, 'audio', 'mezcla.wav'),
  '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out]);
console.log('\n✔ Listo:', out, `(${(fs.statSync(out).size / 1e6).toFixed(1)} MB)`);
