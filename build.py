#!/usr/bin/env python3
"""Builds the BiblePass website into _site/ (plain HTML, no dependencies).

Settings live in settings.json: domain (written to CNAME when set), contact email,
publisher, App Store link (empty = the button says the app is coming soon).
Run:  python3 build.py
"""
import html, json, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
S = json.loads((ROOT / "settings.json").read_text())
OUT = ROOT / "_site"
EMAIL = S["email"]
CONTACT = f'<a href="mailto:{EMAIL}">{EMAIL}</a>' if EMAIL else "the Support link on our App Store page"

GA_ID = S.get("gaId", "")
# Google Analytics. Visitors in European time zones (the UK and the EU ask for consent before
# analytics cookies) see a small banner first; elsewhere it loads at once. Ads consent is always denied.
ANALYTICS = "" if not GA_ID else """
<style>
#consent{position:fixed;left:12px;right:12px;bottom:12px;z-index:10;max-width:560px;margin:0 auto;background:#fff;color:#1c1b22;border:1px solid #e6dcc3;border-radius:16px;padding:16px 18px;box-shadow:0 8px 28px rgba(0,0,0,.18);font-size:15px;line-height:1.5}
#consent p{margin:0 0 12px}#consent div{display:flex;gap:10px;flex-wrap:wrap}
#consent button{font:inherit;font-weight:700;border-radius:12px;padding:10px 20px;min-height:44px;cursor:pointer;border:1.5px solid #D99E26;background:transparent;color:#5c3f06}
#consent button[data-yes]{background:#D99E26;color:#2a1c02}
</style>
<script>
(function () {
  var ID = '%s', KEY = 'analytics-consent';
  function read() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  function write(v) { try { localStorage.setItem(KEY, v); } catch (e) {} }
  function load() {
    if (window.gtag) return;
    var s = document.createElement('script');
    s.async = true;
    s.src = 'https://www.googletagmanager.com/gtag/js?id=' + ID;
    document.head.appendChild(s);
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { dataLayer.push(arguments); };
    gtag('consent', 'default', { ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied', analytics_storage: 'granted' });
    gtag('js', new Date());
    gtag('config', ID);
  }
  function ask() {
    if (document.getElementById('consent')) return;
    var box = document.createElement('div');
    box.id = 'consent';
    box.setAttribute('role', 'dialog');
    box.setAttribute('aria-label', 'Cookie choice');
    box.innerHTML = '<p>We use Google Analytics to see how many people visit this site. No ads, no tracking across sites.</p><div><button data-yes>OK</button><button data-no>No, thanks</button></div>';
    box.querySelector('[data-yes]').onclick = function () { write('yes'); box.remove(); load(); };
    box.querySelector('[data-no]').onclick = function () { write('no'); box.remove(); };
    document.body.appendChild(box);
  }
  var zone = '';
  try { zone = Intl.DateTimeFormat().resolvedOptions().timeZone || ''; } catch (e) {}
  var europe = zone.indexOf('Europe/') === 0 || zone.indexOf('Atlantic/') === 0;
  var choice = read();
  window.cookieChoice = function () { ask(); return false; };
  document.addEventListener('DOMContentLoaded', function () {
    if (choice === 'yes' || (!europe && choice !== 'no')) load();
    else if (europe && choice === null) ask();
  });
})();
</script>
""" % GA_ID

CSS = """
:root{--paper:#FCF8EE;--ink:#17142E;--card:#29264F;--gold:#D99E26;--goldtext:#8A5E0A;--text:#1c1b22;--muted:#6b6656}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--text);font:17px/1.6 -apple-system,BlinkMacSystemFont,'Helvetica Neue',Arial,sans-serif}
a{color:var(--goldtext)}a:hover{color:#5c3f06}
header,main,footer{max-width:760px;margin:0 auto;padding:0 20px}
header{display:flex;align-items:center;justify-content:space-between;gap:16px;padding-top:22px;padding-bottom:22px;flex-wrap:wrap}
.brand{display:flex;align-items:center;gap:12px;text-decoration:none;color:var(--text);font:700 22px ui-serif,'New York',Georgia,serif}
.brand img{width:40px;height:40px;border-radius:10px}
nav{display:flex;gap:18px;flex-wrap:wrap}nav a{text-decoration:none;font-weight:600}
h1{font:700 40px/1.15 ui-serif,'New York',Georgia,serif;margin:28px 0 14px;text-wrap:balance}
h2{font:700 24px/1.25 ui-serif,'New York',Georgia,serif;margin:36px 0 10px}
.lead{font-size:20px;color:var(--muted);margin:0 0 24px}
.card{background:var(--card);color:#fff;border:1.5px solid var(--gold);border-radius:24px;padding:26px;margin:28px 0}
.card h2{margin-top:0;color:#fff}.card p{color:#e6e3f3;margin:0 0 10px}
.button{display:inline-block;background:var(--gold);color:#2a1c02;font-weight:700;text-decoration:none;padding:14px 22px;border-radius:14px;margin-top:8px}
.button:hover{color:#2a1c02;background:#e3ab37}
ol,ul{padding-left:22px}li{margin:6px 0}
.note{color:var(--muted);font-size:15px}
footer{padding-top:28px;padding-bottom:40px;margin-top:48px;border-top:1px solid #e6dcc3;color:var(--muted);font-size:15px;display:flex;gap:18px;flex-wrap:wrap}
"""


def page(path, title, description, body):
    doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<link rel="icon" href="/icon.png">
<style>{CSS}</style>{ANALYTICS}
</head>
<body>
<header>
<a class="brand" href="/"><img src="/icon.png" alt="">BiblePass</a>
<nav><a href="/#how">How it works</a><a href="/#support">Support</a><a href="/privacy/">Privacy</a><a href="/terms/">Terms</a></nav>
</header>
<main>
{body}
</main>
<footer><span>© 2026 {html.escape(S['publisher'].split(',')[0])}</span><a href="/privacy/">Privacy Policy</a><a href="/terms/">Terms of Use</a><a href="/#support">Support</a>{'<a href="#" onclick="return cookieChoice()">Cookie choice</a>' if GA_ID else ''}</footer>
</body>
</html>
"""
    target = OUT / path / "index.html" if path else OUT / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(doc)


store = (f'<a class="button" href="{S["appStoreUrl"]}">Download on the App Store</a>' if S["appStoreUrl"]
         else '<p class="note" style="color:#c9c6dc">Coming soon to the App Store for iPhone.</p>')

HOME = f"""
<h1>Read what matters first. Scroll after.</h1>
<p class="lead">BiblePass keeps your social apps locked until you open the Bible. One minute in the Word earns five minutes in your apps.</p>
<div class="card">
<h2>Put the Word first. Literally.</h2>
<p>Choose the apps that eat your time. They lock. Read the Bible to open them.</p>
{store}
</div>

<h2 id="how">How it works</h2>
<ol>
<li>Choose the apps that distract you: Instagram, TikTok, YouTube, or any others.</li>
<li>They lock.</li>
<li>Open BiblePass and read. The whole King James Bible is one continuous page, and it opens where you stopped.</li>
<li>Close the Bible and your apps unlock for the minutes you earned.</li>
</ol>
<p>You set the rate: one minute of reading gives 3, 5 or 10 minutes in your apps. Only real reading counts: the timer pauses when you stop scrolling. Three times a day you can open your apps for 5 minutes without reading.</p>

<h2>Free and Plus</h2>
<ul>
<li><strong>Free:</strong> lock 1 app, read the whole Bible, 3 skips a day.</li>
<li><strong>BiblePass Plus:</strong> lock any number of apps. Yearly (with a free week) or weekly, through your Apple Account.</li>
</ul>

<h2>Private by design</h2>
<p>BiblePass uses Apple's Screen Time to lock apps. It never learns which apps you chose, and nothing leaves your iPhone. No account, no sign-up. See the <a href="/privacy/">Privacy Policy</a>.</p>

<h2 id="support">Support</h2>
<p>Questions, a problem, or an idea? Write to {CONTACT}. We read every message.</p>
<p><strong>Cancel or change a subscription:</strong> on your iPhone open Settings, tap your name, then Subscriptions, then BiblePass.</p>
<p><strong>The apps did not lock:</strong> open BiblePass, tap the "apps locked" line on the home screen and check that your apps are ticked. BiblePass needs Screen Time access (Settings, Screen Time).</p>
"""

PRIVACY = f"""
<h1>Privacy Policy</h1>
<p class="note">Last updated: {S['policyDate']}</p>
<p>BiblePass ("the app") is published by {html.escape(S['publisher'])}. This policy explains what the app does with information. The short version: the app collects nothing, and everything stays on your iPhone.</p>

<h2>What we collect</h2>
<p>Nothing. The app has no accounts, no sign-up, no analytics, no advertising and no tracking. We do not receive or store any personal data on our servers, because the app does not have servers.</p>

<h2>What stays on your iPhone</h2>
<ul>
<li><strong>The apps you chose to lock.</strong> Locking works through Apple's Screen Time (Family Controls). Apple gives the app sealed tokens, not names: the app does not know which apps you picked and cannot read your usage of them.</li>
<li><strong>Your reading and minutes.</strong> Where you stopped in the Bible, reading time today, earned minutes, your exchange rate and how many passes you used today.</li>
</ul>
<p>This information is stored only on your device and is removed when you delete the app.</p>

<h2>Purchases</h2>
<p>BiblePass Plus is bought through your Apple Account. Apple processes the payment; we never see your card or billing details. The app only learns from Apple whether a subscription is active.</p>

<h2>Notifications</h2>
<p>If you allow notifications, the app shows one on your own device when you tap "Read the Bible" on a locked app. It is created on the iPhone and is not sent through any server of ours.</p>

<h2>This website</h2>
<p>The app itself has no analytics. This website uses Google Analytics to count visits (pages viewed, country, type of device). Visitors in Europe are asked first and can say no; you can change your answer any time with the "Cookie choice" link at the bottom of the page. We do not use advertising cookies. The site is hosted on GitHub Pages; as with any website, the host may log technical data such as IP addresses.</p>

<h2>Children</h2>
<p>The app is not directed at children under 13 and does not knowingly collect information from anyone.</p>

<h2>Changes</h2>
<p>If this policy changes, the new version will be published on this page with a new date.</p>

<h2>Contact</h2>
<p>Questions about privacy: {CONTACT}.</p>
"""

TERMS = f"""
<h1>Terms of Use</h1>
<p class="note">Last updated: {S['policyDate']}</p>
<p>These terms apply to BiblePass ("the app"), published by {html.escape(S['publisher'])}. By using the app you agree to them. The app is also licensed under Apple's standard <a href="https://www.apple.com/legal/internet-services/itunes/dev/stdeula/">Licensed Application End User License Agreement</a>.</p>

<h2>What the app does</h2>
<p>The app locks the apps you choose on your own iPhone and unlocks them for minutes you earn by reading the Bible. It is a self-control tool for your own device. It is not a parental-control product and gives no guarantee that a lock cannot be bypassed.</p>

<h2>BiblePass Plus</h2>
<ul>
<li>BiblePass Plus is an auto-renewing subscription, yearly or weekly. The yearly plan may start with a free trial.</li>
<li>Payment is charged to your Apple Account at confirmation of purchase.</li>
<li>The subscription renews automatically unless it is cancelled at least 24 hours before the end of the current period.</li>
<li>You can manage or cancel it in your App Store account settings. Refunds are handled by Apple.</li>
<li>When Plus ends, the free plan applies: one locked app.</li>
</ul>

<h2>The Bible text</h2>
<p>The app contains the King James Version of the Bible.</p>

<h2>No warranty</h2>
<p>The app is provided "as is", without warranties of any kind. To the extent the law allows, the publisher is not liable for any loss arising from the use of the app, including time spent in or locked out of other apps.</p>

<h2>Changes</h2>
<p>These terms may be updated; the new version will be published on this page with a new date.</p>

<h2>Contact</h2>
<p>{CONTACT}.</p>
"""

NOT_FOUND = '<h1>Page not found</h1><p>Go back to the <a href="/">home page</a>.</p>'

if OUT.exists():
    shutil.rmtree(OUT)
OUT.mkdir()
page("", "BiblePass: Screen Time Control",
     "BiblePass keeps your social apps locked until you read the Bible. One minute in the Word earns minutes in your apps.", HOME)
page("privacy", "Privacy Policy | BiblePass", "BiblePass collects nothing: everything stays on your iPhone.", PRIVACY)
page("terms", "Terms of Use | BiblePass", "Terms of Use for the BiblePass app and the BiblePass Plus subscription.", TERMS)
(OUT / "404.html").write_text((OUT / "index.html").read_text().split("<main>")[0] + "<main>\n" + NOT_FOUND + "\n</main>\n</body>\n</html>\n")
for extra in (ROOT / "static").iterdir():  # icon, Google verification file
    shutil.copy(extra, OUT / extra.name)
(OUT / ".nojekyll").write_text("")
if S["domain"]:
    (OUT / "CNAME").write_text(S["domain"] + "\n")
    base = f"https://{S['domain']}"
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                     + "".join(f"<url><loc>{base}{p}</loc></url>\n" for p in ["/", "/privacy/", "/terms/"]) + "</urlset>\n")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {base}/sitemap.xml\n")
print("built", sorted(str(p.relative_to(OUT)) for p in OUT.rglob("*") if p.is_file()))
