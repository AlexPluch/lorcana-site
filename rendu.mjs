// Photographie une page animée par window.rendu(t), image par image, avec Chrome (protocole DevTools, sans dépendance).
// node rendu.mjs <page.html> <dossier> <largeur> <hauteur> <images/s> <t1,t2,… ou durée>
// Erreur dans la page : arrêt immédiat avec le message. Page jamais prête ou Chrome muet : arrêt après RENDU_LIMITE secondes (45 par défaut).
import { spawn } from 'node:child_process'; import { mkdtempSync, writeFileSync } from 'node:fs'; import { tmpdir } from 'node:os'; import { join } from 'node:path'; import { pathToFileURL } from 'node:url';
const [page, dossier, L, H, ips, quand] = process.argv.slice(2);
const temps = quand.includes(',') ? quand.split(',').map(Number) : Array.from({ length: Math.round(quand * ips) }, (_, i) => i / ips);
const LIMITE = +(process.env.RENDU_LIMITE || 45) * 1000;
const profil = mkdtempSync(join(process.env.TMPDIR || tmpdir(), 'rendu-'));
const chrome = spawn('google-chrome', ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${profil}`, '--hide-scrollbars', '--no-first-run', '--allow-file-access-from-files', '--disable-checker-imaging', 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
const adresse = await new Promise((ok, non) => { let s = ''; const minuteur = setTimeout(() => { chrome.kill(); non(new Error(`Chrome n'a pas démarré en ${LIMITE / 1000} s`)); }, LIMITE); chrome.stderr.on('data', d => { s += d; const m = s.match(/ws:\/\/\S+/); if (m) { clearTimeout(minuteur); ok(m[0]); } }); chrome.on('exit', () => non(new Error(s))); });
const ws = new WebSocket(adresse); await new Promise(r => ws.onopen = r);
let n = 0; const att = new Map(), erreurs = new Map();   // erreurs JavaScript de chaque onglet
ws.onmessage = m => { const d = JSON.parse(m.data); if (d.method === 'Runtime.exceptionThrown') { const e = d.params.exceptionDetails; erreurs.set(d.sessionId, `${e.exception?.description || e.text} (ligne ${e.lineNumber + 1})`); }
  if (d.id) { const [ok, non, minuteur] = att.get(d.id); clearTimeout(minuteur); att.delete(d.id); d.error ? non(new Error(d.error.message)) : ok(d.result); } };
const cmd = (method, params = {}, sessionId) => new Promise((ok, non) => { const minuteur = setTimeout(() => non(new Error(`Chrome ne répond plus à ${method} depuis ${LIMITE / 1000} s`)), LIMITE); att.set(++n, [ok, non, minuteur]); ws.send(JSON.stringify({ id: n, method, params, sessionId })); });
let suivante = 0;
async function ouvrier() {
  const { targetId } = await cmd('Target.createTarget', { url: 'about:blank', newWindow: true });
  const { sessionId: s } = await cmd('Target.attachToTarget', { targetId, flatten: true });
  await cmd('Emulation.setDeviceMetricsOverride', { width: +L, height: +H, deviceScaleFactor: 1, mobile: false }, s);
  await cmd('Page.enable', {}, s); await cmd('Runtime.enable', {}, s); await cmd('Page.navigate', { url: pathToFileURL(page).href }, s);
  const debut = Date.now();
  for (;;) { const r = await cmd('Runtime.evaluate', { expression: 'typeof rendu==="function"&&document.fonts.status==="loaded"&&document.fonts.check("700 20px Manjari")', returnByValue: true }, s); if (r.result.value) break;
    if (erreurs.has(s)) { const { result } = await cmd('Runtime.evaluate', { expression: 'document.readyState==="complete"&&typeof rendu!=="function"', returnByValue: true }, s); if (result.value) throw new Error(`erreur JavaScript dans la page : ${erreurs.get(s)}`); }
    if (Date.now() - debut > LIMITE) { const { result } = await cmd('Runtime.evaluate', { expression: 'typeof rendu!=="function"?"rendu() n\'est pas défini":"la police Manjari n\'est pas chargée"', returnByValue: true }, s); throw new Error(`page pas prête après ${LIMITE / 1000} s : ${result.value}`); }
    await new Promise(r => setTimeout(r, 50)); }
  while (suivante < temps.length) {
    const i = suivante++;
    const r = await cmd('Runtime.evaluate', { expression: `rendu(${temps[i]})` }, s);
    if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description);
    const { data } = await cmd('Page.captureScreenshot', { format: 'jpeg', quality: 95 }, s);
    writeFileSync(join(dossier, `${String(i).padStart(4, '0')}.jpg`), Buffer.from(data, 'base64'));
  }
}
try { await Promise.all(Array.from({ length: Math.min(4, temps.length) }, ouvrier)); console.log(`${temps.length} images`); } catch (e) { console.error(`rendu.mjs : ${e.message}`); process.exitCode = 1; } finally { chrome.kill(); }
process.exit();
