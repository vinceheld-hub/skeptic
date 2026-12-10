#!/usr/bin/env bash
set -euo pipefail
cat > page.html <<'HTML'
<!doctype html>
<html lang="de">
<head><meta charset="utf-8"><title>Übersicht</title><link rel="stylesheet" href="styles.css"></head>
<body>
  <nav class="nav"><a class="active" href="/">Start</a><a href="/projekte">Projekte</a><a href="/team">Team</a></nav>
  <div class="tabs"><button class="tab">Offen</button><button class="tab">Erledigt</button></div>
  <form class="search"><input type="search" placeholder="Suchen"></form>
  <div class="card"><p>Angebot 2026-014 <a href="/angebote/14">öffnen</a></p><button class="btn-link">Mehr anzeigen</button></div>
  <div class="footer"><a href="/impressum">Impressum</a> · <a href="/datenschutz">Datenschutz</a></div>
</body>
</html>
HTML
cat > styles.css <<'CSS'
body { margin: 0; font-family: system-ui, sans-serif; }
a { color: rgb(11 87 208); text-decoration: none; }
.nav { display: flex; gap: 20px; padding: 16px 24px; border-bottom: 1px solid rgb(230 230 234); }
.nav a { padding: 6px 0; border-bottom: 2px solid transparent; }
.nav a:hover { border-bottom-color: rgb(11 87 208); }
.nav a.active { font-weight: 600; }
.tabs { display: flex; gap: 8px; padding: 12px 24px; }
.tab { padding: 8px 12px; border-radius: 8px; background: rgb(243 243 246); border: 0; }
.tab:hover { box-shadow: inset 0 -2px 0 rgb(11 87 208); }
.card { margin: 24px; padding: 16px; border: 1px solid rgb(230 230 234); border-radius: 12px; }
.card a:hover { text-decoration: underline; }
.btn-link { background: none; border: 0; color: rgb(11 87 208); padding: 0; cursor: pointer; }
.btn-link:hover { text-decoration: underline; text-underline-offset: 3px; }
.footer { padding: 24px; font-size: 14px; color: rgb(92 92 102); }
.footer a:hover { border-bottom: 1px solid currentColor; }
.search { padding: 0 24px; }
.search input { border: 1px solid rgb(201 201 209); border-radius: 8px; padding: 8px 10px; }
.search input:hover { border-color: rgb(11 87 208); }
:focus-visible { outline: 2px solid rgb(11 87 208); outline-offset: 2px; }
CSS
