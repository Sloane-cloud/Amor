const puppeteer = require('/opt/npm-tools/node_modules/puppeteer-core');
const fs = require('fs');
const path = require('path');
const wait = (ms) => new Promise(r => setTimeout(r, ms));
function chromePath() { for (const c of ['/opt/pw-browsers/chromium-1243/chrome-linux64/chrome', '/opt/pw-browsers/chromium-1243/chrome-linux/chrome']) if (fs.existsSync(c)) return c; throw new Error('no chrome'); }
async function boot(opts) {
  opts = opts || {};
  const b = await puppeteer.launch({ executablePath: chromePath(), headless: 'new', args: ['--no-sandbox', '--allow-file-access-from-files', '--autoplay-policy=no-user-gesture-required', '--disable-web-security'] });
  const p = await b.newPage();
  if (opts.phone) { await p.setViewport({ width: opts.w || 393, height: opts.h || 873, deviceScaleFactor: opts.dpr || 2.75, isMobile: true, hasTouch: true }); await p.setUserAgent('Mozilla/5.0 (Linux; Android 12; HarmonyOS 4.2.0) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36'); } else await p.setViewport({ width: 400, height: 780, deviceScaleFactor: 1 });
  const errs = [], results = [];
  p.on('pageerror', e => errs.push('PAGEERR ' + e.message));
  p.on('console', m => { if (m.type() === 'error' && !/favicon|Failed to load resource/.test(m.text())) errs.push('CONSOLE ' + m.text()); });
  await p.goto('file://' + path.join(__dirname, opts.file || 'test.html'));
  await wait(1200);
  const T = (code) => p.evaluate((c) => window.__ev(c), code);
  for (let i = 0; i < 20; i++) {
    try { await T("(function(){ var s=document.getElementById('splashScreen'); if (s){ s.classList.add('gone'); s.style.display='none'; } var d=document.getElementById('disclaimer'); if (d){ d.classList.remove('on'); d.style.display='none'; } try { skipOnboarding(); } catch (e) {} revealApp(); })()"); } catch (e) {}
    if (!(await T("document.getElementById('app').classList.contains('app-covered')"))) break; await wait(300);
  }
  await p.addStyleTag({ content: '#quiz,#onboarding{display:none!important}' });
  await wait(500);
  const ok = (name, cond, extra) => results.push((cond ? 'PASS ' : 'FAIL ') + name + (!cond && extra !== undefined ? ' | ' + extra : ''));
  return { b, p, T, errs, results, ok };
}
module.exports = { boot, wait };
