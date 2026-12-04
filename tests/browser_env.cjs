/* Locate a Chrome/Chromium binary for Playwright on layouts it does not assume.
   Playwright's channel 'chrome' expects /opt/google/chrome/chrome, which NixOS
   and distro packages do not use. Resolve the browser on PATH first. */
const fs = require('node:fs');
const path = require('node:path');

const CANDIDATES = ['google-chrome-stable', 'google-chrome', 'chromium', 'chromium-browser'];

function onPath(name) {
  for (const dir of (process.env.PATH || '').split(path.delimiter)) {
    if (!dir) continue;
    const candidate = path.join(dir, name);
    try {
      fs.accessSync(candidate, fs.constants.X_OK);
      return candidate;
    } catch {
      // Not executable here; keep searching.
    }
  }
  return null;
}

function chromeExecutable() {
  if (process.env.Demiurge_CHROME_PATH) return process.env.Demiurge_CHROME_PATH;
  for (const name of CANDIDATES) {
    const found = onPath(name);
    if (found) return found;
  }
  return null;
}

function launchOptions({ headless = false } = {}) {
  const executablePath = chromeExecutable();
  if (executablePath) return { executablePath, headless };
  return { channel: process.env.Demiurge_BROWSER_CHANNEL || 'chrome', headless };
}

module.exports = { chromeExecutable, launchOptions };
