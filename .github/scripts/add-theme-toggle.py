#!/usr/bin/env python3
"""Adds the light/dark toggle to every site page that lacks it (idempotent).

Run from the repo root. The scheduled-guide publisher runs it too, because queued
guides were generated from pages that predate the toggle.
"""
import pathlib, re, sys

LIGHT, DARK = "#FFFFFF", "#1A1B1E"
HEAD = ('<script>try{if(localStorage.getItem("theme")==="dark")'
        'document.documentElement.setAttribute("data-theme","dark")}catch(e){}</script>')
LABEL = {"es": "Modo oscuro", "pt-BR": "Modo escuro"}
ICONS = ('<svg class="moon" viewBox="0 0 24 24" aria-hidden="true"><path d="M20.5 14.1A8.5 8.5 0 0 1 9.9 3.5a8.5 8.5 0 1 0 10.6 10.6z"/></svg>'
         '<svg class="sun" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4.2"/>'
         '<path d="M12 2.5v2M12 19.5v2M2.5 12h2M19.5 12h2M5.3 5.3l1.4 1.4M17.3 17.3l1.4 1.4M5.3 18.7l1.4-1.4M17.3 6.7l1.4-1.4"/></svg>')

def button(lang):
    return (f'<button class="theme-toggle" type="button" aria-pressed="false" '
            f'aria-label="{LABEL.get(lang, "Dark mode")}">{ICONS}</button>')

changed = []
for p in sorted(pathlib.Path(".").rglob("*.html")):
    if p.parts[0] in (".git", "worker", "brand", "node_modules"):
        continue
    s = o = p.read_text()
    if "site.css" not in s or "theme-toggle" in s:
        continue
    lang = (re.search(r'<html lang="([^"]+)"', s) or [None, "en"])[1]
    s = re.sub(r'<meta name="theme-color" content="[^"]*"\s*/?>',
               f'<meta name="theme-color" content="{LIGHT}" data-light="{LIGHT}" data-dark="{DARK}" />', s, count=1)
    s = re.sub(r'(\n(\s*)<link rel="stylesheet" href="/?site\.css)',
               lambda m: f'\n{m[2]}{HEAD}{m[1]}', s, count=1)
    s = re.sub(r'(\n(\s*)<script src="/fade\.js[^"]*" defer></script>)',
               lambda m: f'{m[1]}\n{m[2]}<script src="/theme.js?v=20261213" defer></script>', s, count=1)
    s = re.sub(r'(<div class="nav-actions">\n(\s*))', lambda m: f'{m[1]}{button(lang)}\n{m[2]}', s, count=1)
    if s.count("theme-toggle") != 1 or HEAD not in s or "theme.js" not in s:
        sys.exit(f"{p}: page layout not recognised, toggle not added")
    p.write_text(s)
    changed.append(str(p))
print(f"Added theme toggle to {len(changed)} page(s)")
