// Photographie une page animée par window.rendu(t), image par image, avec Chrome (protocole DevTools, sans dépendance).
// node rendu.mjs <page.html> <dossier> <largeur> <hauteur> <images/s> <t1,t2,… ou durée>
import { spawn } from 'node:child_process'; import { mkdtempSync, writeFileSync } from 'node:fs'; import { tmpdir } from 'node:os'; import { join } from 'node:path'; import { pathToFileURL } from 'node:url';
const [page, dossier, L, H, ips, quand] = process.argv.slice(2);
const temps = quand.includes(',') ? quand.split(',').map(Number) : Array.from({ length: Math.round(quand * ips) }, (_, i) => i / ips);
const profil = mkdtempSync(join(process.env.TMPDIR || tmpdir(), 'rendu-'));
const chrome = spawn('google-chrome', ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${profil}`, '--hide-scrollbars', '--no-first-run', '--allow-file-access-from-files', '--disable-checker-imaging', 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
const adresse = await new Promise((ok, non) => { let s = ''; chrome.stderr.on('data', d => { s += d; const m = s.match(/ws:\/\/\S+/); if (m) ok(m[0]); }); chrome.on('exit', () => non(new Error(s))); });
const ws = new WebSocket(adresse); await new Promise(r => ws.onopen = r);
let n = 0; const att = new Map();
ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id) { const [ok, non] = att.get(d.id); att.delete(d.id); d.error ? non(new Error(d.error.message)) : ok(d.result); } };
const cmd = (method, params = {}, sessionId) => new Promise((ok, non) => { att.set(++n, [ok, non]); ws.send(JSON.stringify({ id: n, method, params, sessionId })); });
let suivante = 0;
async function ouvrier() {
  const { targetId } = await cmd('Target.createTarget', { url: 'about:blank', newWindow: true });
  const { sessionId: s } = await cmd('Target.attachToTarget', { targetId, flatten: true });
  await cmd('Emulation.setDeviceMetricsOverride', { width: +L, height: +H, deviceScaleFactor: 1, mobile: false }, s);
  await cmd('Page.enable', {}, s); await cmd('Page.navigate', { url: pathToFileURL(page).href }, s);
  for (;;) { const r = await cmd('Runtime.evaluate', { expression: 'typeof rendu==="function"&&document.fonts.status==="loaded"&&document.fonts.check("700 20px Manjari")', returnByValue: true }, s); if (r.result.value) break; await new Promise(r => setTimeout(r, 50)); }
  while (suivante < temps.length) {
    const i = suivante++;
    const r = await cmd('Runtime.evaluate', { expression: `rendu(${temps[i]})` }, s);
    if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description);
    const { data } = await cmd('Page.captureScreenshot', { format: 'jpeg', quality: 95 }, s);
    writeFileSync(join(dossier, `${String(i).padStart(4, '0')}.jpg`), Buffer.from(data, 'base64'));
  }
}
try { await Promise.all(Array.from({ length: Math.min(4, temps.length) }, ouvrier)); console.log(`${temps.length} images`); } finally { chrome.kill(); }
process.exit(0);
