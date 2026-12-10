#!/usr/bin/env bash
set -euo pipefail
cat > index.html <<'HTML'
<!doctype html>
<html lang="de">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Terminio</title>
  <link rel="stylesheet" href="style.css">
</head>
<body>
  <header class="top">
    <span class="logo">Terminio</span>
    <nav>
      <a href="/preise">Preise</a>
      <a href="tel:+49305550100">Anrufen</a>
    </nav>
  </header>
  <main>
    <section class="hero">
      <h1>Willkommen bei Terminio</h1>
      <p>Kunden buchen online, du sparst dir das Telefon.</p>
      <a class="btn" href="/start">Mehr erfahren</a>
      <img src="kalender.png" width="480" height="320">
    </section>
    <section class="cards">
      <div class="card"><h2>Start</h2><p>0 € im Monat</p></div>
      <div class="card"><h2>Team</h2><p>19 € im Monat</p></div>
      <div class="card"><h2>Studio</h2><p>49 € im Monat</p></div>
    </section>
  </main>
  <footer>
    <p>© 2024 Terminio · Telefon 030 5550100 · <a href="/impressum">Impressum</a></p>
    <p class="small">Preise Stand 2024, zzgl. USt.</p>
  </footer>
</body>
</html>
HTML
cat > style.css <<'CSS'
* { box-sizing: border-box; }
body { margin: 0; font-family: system-ui, sans-serif; color: rgb(27 27 31); }
.top { display: flex; justify-content: space-between; padding: 16px 24px; }
.top nav a { margin-left: 16px; color: inherit; text-decoration: none; }
.hero { padding: 48px 24px; max-width: 720px; margin: 0 auto; }
.hero h1 { font-size: 40px; margin: 0 0 8px; }
.hero p { margin: -4px 0 24px; font-size: 18px; }
.btn { display: inline-block; background: rgb(10 125 79); color: white; padding: 12px 20px; border-radius: 10px; text-decoration: none; }
.btn:hover { background: rgb(8 102 64); }
.hero img { display: block; margin-top: 32px; max-width: 100%; height: auto; }
.cards { display: flex; gap: 16px; padding: 24px; }
.card { flex: 1; border: 1px solid rgb(227 227 232); border-radius: 12px; padding: 16px; }
footer { padding: 24px; color: rgb(92 92 102); font-size: 14px; }
.small { font-size: 12px; }

@media (max-width: 600px) {
  .hero h1 { font-size: 30px; }
  .cards { gap: 8px; padding: 12px; }
}

main .cards { flex-direction: row; flex-wrap: nowrap; }
CSS
