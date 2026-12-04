"""Locate a Chrome/Chromium binary for Playwright on layouts it does not assume.

Playwright's ``channel='chrome'`` looks for /opt/google/chrome/chrome, which
NixOS and many distro packages do not use. Resolve the browser on PATH first
and fall back to the channel when nothing is found.
"""
import os
import shutil

CANDIDATES = ('google-chrome-stable', 'google-chrome', 'chromium', 'chromium-browser')


def chrome_executable():
    override = os.environ.get('Demiurge_CHROME_PATH')
    if override:
        return override
    for name in CANDIDATES:
        found = shutil.which(name)
        if found:
            return found
    return None


def launch_options(headless=True):
    executable = chrome_executable()
    if executable:
        return {'executable_path': executable, 'headless': headless}
    return {'channel': os.environ.get('Demiurge_BROWSER_CHANNEL', 'chrome'), 'headless': headless}
