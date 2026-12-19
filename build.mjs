// Builds the website into _site/.
//
//   npm run build
//
// What makes the site:
//   content/articles/*.md   one file per blog article (text + fields); edited in /admin
//   content/pages/*.md      landing pages at the site root (/slug/), same format
//   content/settings.json   store links, analytics id, author; edited in /admin
//   content/privacy.html    privacy policy
//   content/terms.html      terms of use
//   content/includes/       ready-made HTML pieces an article can pull in
//   templates/              the design: header, footer, cards, home page
//   static/                 files served as they are (pictures, PDF, /admin)
import { cpSync, existsSync, mkdirSync, readdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

import { Marked } from 'marked';
import YAML from 'yaml';

const root = dirname(fileURLToPath(import.meta.url));
const out = join(root, '_site');
const DOMAIN = 'biblepass.app';
const ORIGIN = `https://${DOMAIN}`;
const SUPPORT = `support@${DOMAIN}`;
const TOPICS = ['Reading plans', 'Reading habit', 'Screen time', 'Using the app'];
const SCREENS = ['home', 'reading', 'earned', 'books', 'pick-apps'];

rmSync(out, { recursive: true, force: true });
mkdirSync(out, { recursive: true });

const read = (...path) => readFileSync(join(root, ...path), 'utf8');
const template = (name) => read('templates', `${name}.html`).trim();
const settings = JSON.parse(read('content', 'settings.json'));
const privacyHtml = read('content', 'privacy.html');
const termsHtml = read('content', 'terms.html');
const GA_ID = process.env.GA_ID ?? settings.gaId ?? '';

const esc = (text) =>
  String(text).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const plain = (html) =>
  html
    .replace(/<[^>]+>/g, '')
    .replace(/&amp;/g, '&')
    .replace(/&quot;/g, '"')
    .replace(/&#39;/g, "'")
    .replace(/&gt;/g, '>')
    .replace(/&lt;/g, '<')
    .replace(/\s+/g, ' ')
    .trim();
const slugify = (text) =>
  text
    .toLowerCase()
    .replace(/['’"]/g, '')
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-|-$/g, '');
const fill = (html, values) =>
  html.replace(/\{\{(\w+)\}\}/g, (whole, key) => (key in values ? values[key] : whole));
const longDate = (iso) =>
  new Date(`${iso}T00:00:00Z`).toLocaleDateString('en-US', { month: 'long', day: 'numeric', year: 'numeric', timeZone: 'UTC' });

// Pictures the home page design refers to by their canvas ids.
const canvasPictures = {};

// ---------------------------------------------------------------- analytics
// Visitors in Europe (the UK and the EU ask for consent before analytics
// cookies) see a small banner and nothing is loaded until they agree;
// elsewhere analytics starts at once. Europe is told by the device's time
// zone. "Cookie choice" in the footer asks again, wherever the visitor is.
const analytics = GA_ID
  ? `<style>
#consent { position: fixed; left: 12px; right: 12px; bottom: 12px; z-index: 10; max-width: 560px; margin: 0 auto; background: #FFFFFF; color: #1D1A2E; border: 1px solid #E6DCC3; border-radius: 16px; padding: 16px 18px; box-shadow: 0 8px 28px rgba(0, 0, 0, 0.18); font: 15px/1.5 'Plus Jakarta Sans', system-ui, sans-serif; }
#consent p { margin: 0 0 12px; }
#consent div { display: flex; gap: 10px; flex-wrap: wrap; }
#consent button { font: inherit; font-weight: 800; border-radius: 999px; padding: 10px 20px; min-height: 44px; cursor: pointer; border: 1px solid #8A5E0A; background: transparent; color: #8A5E0A; }
#consent button[data-yes] { background: #8A5E0A; color: #FFFFFF; }
</style>
<script>
(function () {
  var ID = '${GA_ID}', KEY = 'analytics-consent';
  var zone = '';
  try { zone = Intl.DateTimeFormat().resolvedOptions().timeZone || ''; } catch (e) {}
  var asks = /^(Europe\\/|Atlantic\\/(Canary|Madeira|Azores|Reykjavik|Faroe)|Arctic\\/)/.test(zone) || zone === '';
  var choice = null;
  try { choice = localStorage.getItem(KEY); } catch (e) {}
  function start() {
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
  document.addEventListener('DOMContentLoaded', function () {
    var again = document.getElementById('cookie-choice');
    if (again) again.addEventListener('click', function (e) {
      e.preventDefault();
      try { localStorage.setItem(KEY, 'ask'); } catch (err) {}
      location.reload();
    });
  });
  if (choice === 'yes' || (!asks && choice !== 'no' && choice !== 'ask')) return start();
  if (choice === 'no') return;
  document.addEventListener('DOMContentLoaded', function () {
    var box = document.createElement('div');
    box.id = 'consent';
    box.setAttribute('role', 'dialog');
    box.setAttribute('aria-label', 'Cookies');
    box.innerHTML = '<p>We would like to count visits to this site with Google Analytics, which uses cookies. No advertising. <a href="/privacy/">Privacy policy</a></p><div><button data-yes>OK</button><button data-no>No, thanks</button></div>';
    box.addEventListener('click', function (e) {
      var yes = e.target.hasAttribute('data-yes'), no = e.target.hasAttribute('data-no');
      if (!yes && !no) return;
      try { localStorage.setItem(KEY, yes ? 'yes' : 'no'); } catch (err) {}
      box.remove();
      if (yes) start();
    });
    document.body.appendChild(box);
  });
})();
</script>`
  : '';

const fonts = `<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>
body{margin:0;background:#17142E}
a{color:#8A5E0A}a:hover{color:#6E4A06}
summary{list-style:none;cursor:pointer}
summary::-webkit-details-marker{display:none}
details[open] summary svg{transform:rotate(45deg)}
html { -webkit-text-size-adjust: 100%; scroll-behavior: smooth; }
img { max-width: 100%; height: auto; }
:target { scroll-margin-top: 16px; }
@media (max-width: 640px) {
  h1 { font-size: 36px !important; line-height: 1.12 !important; }
  h2 { font-size: 26px !important; }
}
</style>`;

// -------------------------------------------------------- design → site
const sections = { 'How it works': 'how', Plans: 'plans', Support: 'support', 'Get the app': 'get' };
const storeLink = (which) => {
  const url = which === 'apple' ? settings.appStoreUrl : '';
  return url ? `href="${esc(url)}" rel="noopener"` : 'href="/get/"';
};

// The templates keep the links of the design canvas; here they become the
// site's own addresses.
function localise(html, name) {
  let result = html;
  result = result.replace(
    /<a href="Main\.dc\.html"([^>]*)>(How it works|Plans|Support|Get the app)<\/a>/g,
    (_, attrs, label) =>
      label === 'Get the app' && settings.appStoreUrl
        ? `<a ${storeLink('apple')}${attrs}>${label}</a>`
        : `<a href="/#${sections[label]}"${attrs}>${label}</a>`,
  );
  // The header button on the home page jumps to its own section; with the app
  // in the App Store it goes straight there instead.
  if (settings.appStoreUrl)
    result = result.replace(/<a href="#get"([^>]*)>Get the app<\/a>/g, `<a ${storeLink('apple')}$1>Get the app</a>`);
  result = result.replaceAll('href="Main.dc.html"', 'href="/"').replaceAll('href="Blog.dc.html"', 'href="/blog/"');
  result = result.replace(
    /<a href="#"([^>]*)>Privacy policy<\/a>/g,
    (_, attrs) =>
      `<a href="/privacy/"${attrs}>Privacy policy</a>\n<a href="/terms/"${attrs}>Terms of use</a>` +
      (settings.appStoreUrl ? `\n<a ${storeLink('apple')}${attrs}>Download on the App Store</a>` : ''),
  );
  result = result.replace(/<a href="#"([^>]*)>([\s\S]*?)<\/a>/g, (whole, attrs, inner) => {
    if (inner.includes('App Store')) return `<a ${storeLink('apple')}${attrs}>${inner}</a>`;
    if (inner.includes('Google Play')) return `<a ${storeLink('google')}${attrs}>${inner}</a>`;
    return whole;
  });
  result = result.replace(/<img src="\/_blob\/([0-9a-f]+)"/g, (_, id) => {
    const picture = canvasPictures[id];
    if (!picture) throw new Error(`${name}: no site picture for canvas picture ${id}`);
    const loading = picture.eager ? 'fetchpriority="high"' : 'loading="lazy" decoding="async"';
    return `<img src="/images/${picture.file}" width="${picture.w}" height="${picture.h}" ${loading}`;
  });
  if (settings.appStoreUrl) result = result.replaceAll('Coming soon to the', 'Download on the');
  if (GA_ID) {
    result = result.replace(
      /(<footer[\s\S]*?)(<a href="mailto:)/,
      '$1<a href="#" id="cookie-choice" style="color: #FFFFFF; font-weight: 600; padding: 8px 0">Cookie choice</a>\n$2',
    );
  }
  const left = result.match(/href="(#|[^"]*\.dc\.html)"(?! id="cookie-choice")/);
  if (left) throw new Error(`${name}: a design link is left: ${left[0]}`);
  if (result.includes('/_blob/')) throw new Error(`${name}: a canvas picture is left`);
  return result;
}

const headerOnBlog = localise(template('shell-top'), 'shell-top');
// On other pages "Blog" in the menu is not the current page.
const header = headerOnBlog
  .replace(' aria-current="page"', '')
  .replace('text-decoration: underline; text-underline-offset: 6px; font-weight: 800', 'text-decoration: none; font-weight: 600');
const footer = localise(template('shell-bottom'), 'shell-bottom');
const callToAction = localise(template('cta'), 'cta');

// Safari on iPhone shows its own install banner above the page.
const appStoreId = (settings.appStoreUrl.match(/\/id(\d+)/) || [])[1];
const appBanner = appStoreId ? `<meta name="apple-itunes-app" content="app-id=${appStoreId}">` : '';

function page({ title, head, body }) {
  return `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${title}</title>
${fonts}
${head}
<link rel="icon" href="/favicon.png">
<link rel="apple-touch-icon" href="/logo-512.png">
${appBanner}
<meta name="theme-color" content="#17142E">
${analytics}
</head>
<body>
${body}
</body>
</html>
`;
}

function write(address, html) {
  const file = address.endsWith('/') ? join(out, address, 'index.html') : join(out, address);
  mkdirSync(dirname(file), { recursive: true });
  writeFileSync(file, html);
}

// ------------------------------------------------------------- articles
const H2 = 'margin: 40px 0 12px; font-size: 30px; line-height: 1.2; font-weight: 800; letter-spacing: -0.01em';
const H3 = 'margin: 28px 0 10px; font-size: 23px; line-height: 1.25; font-weight: 800';
const LIST = 'margin: 0 0 22px; padding-left: 26px; display: flex; flex-direction: column; gap: 8px';
const TICK =
  '<span aria-hidden="true" style="flex: 0 0 auto; width: 20px; height: 20px; margin-top: 5px; border: 2px solid #8A5E0A; border-radius: 6px; box-sizing: border-box; background: #FFFFFF"></span>';

const markdown = new Marked({
  gfm: true,
  renderer: {
    heading({ tokens, depth }) {
      const html = this.parser.parseInline(tokens);
      if (depth <= 2) return `<h2 id="${slugify(plain(html))}" style="${H2}">${html}</h2>\n`;
      return `<h3 style="${H3}">${html}</h3>\n`;
    },
    paragraph({ tokens }) {
      return `<p style="margin: 0 0 22px">${this.parser.parseInline(tokens)}</p>\n`;
    },
    checkbox() {
      return '';
    },
    list(token) {
      const items = token.items.map((item) => this.parser.parse(item.tokens, false).trim());
      if (token.items.length && token.items.every((item) => item.task)) {
        return `<ul style="margin: 0 0 22px; padding: 0; list-style: none; display: flex; flex-direction: column; gap: 10px">${items
          .map((html) => `<li style="display: flex; gap: 14px; align-items: flex-start">${TICK}<span>${html}</span></li>`)
          .join('')}</ul>\n`;
      }
      const tag = token.ordered ? 'ol' : 'ul';
      return `<${tag} style="${LIST}">${items.map((html) => `<li>${html}</li>`).join('')}</${tag}>\n`;
    },
    blockquote({ tokens }) {
      const text = tokens
        .filter((token) => token.type === 'paragraph')
        .map((token) => this.parser.parseInline(token.tokens))
        .join('<br><br>');
      return `<div style="margin: 30px 0; background: #F6EEDC; color: #17142E; border-radius: 20px; padding: 22px 28px; font-size: 17px; line-height: 1.6">${text}</div>\n`;
    },
    link({ href, tokens }) {
      const outside = /^https?:\/\//.test(href) && !href.startsWith(ORIGIN);
      return `<a href="${esc(href)}"${outside ? ' target="_blank" rel="noopener"' : ''}>${this.parser.parseInline(tokens)}</a>`;
    },
    image({ href, text }) {
      return `<img src="${esc(href)}" alt="${esc(text)}" loading="lazy" decoding="async" style="display: block; border-radius: 18px; margin: 0 0 22px">`;
    },
    hr() {
      return '';
    },
    table(token) {
      const cell = (tokens) => this.parser.parseInline(tokens);
      const head = token.header
        .map((h) => `<th scope="col" style="padding: 10px 8px; font-size: 14px; font-weight: 800; color: #17142E; text-align: left; border-bottom: 2px solid #17142E">${cell(h.tokens)}</th>`)
        .join('');
      const rows = token.rows
        .map((row) => `<tr>${row.map((c) => `<td style="padding: 12px 8px; border-bottom: 1px solid #E6DCC3; vertical-align: top">${cell(c.tokens)}</td>`).join('')}</tr>`)
        .join('');
      return `<div style="margin: 0 0 30px; background: #FFFFFF; border: 1px solid #E6DCC3; border-radius: 22px; padding: 22px 24px; overflow-x: auto"><table style="width: 100%; border-collapse: collapse; font-size: 16px"><thead><tr>${head}</tr></thead><tbody>${rows}</tbody></table></div>\n`;
    },
  },
});

const appBlock = localise(template('app-block'), 'app-block');
const downloadBlock = template('download-block');

// Special blocks are written in an article on a line of their own:
//   {{app screen="parent-home" alt="…" label="In the app" title="…" text="…"}}
//   {{download file="/downloads/x.pdf" label="…" title="…" text="…" button="…"}}
//   {{include file="name"}}            (content/includes/name.html)
function specialBlock(name, values, article) {
  if (name === 'app') {
    if (!SCREENS.includes(values.screen)) {
      throw new Error(`${article}: the app block names the screen "${values.screen}"; choose one of: ${SCREENS.join(', ')}`);
    }
    return fill(appBlock, { label: 'In the app', alt: '', text: '', ...values });
  }
  if (name === 'download') return fill(downloadBlock, { label: 'Free download', button: 'Download', text: '', ...values });
  if (name === 'include') {
    const file = join(root, 'content', 'includes', `${values.file}.html`);
    if (!existsSync(file)) throw new Error(`${article}: there is no content/includes/${values.file}.html`);
    return readFileSync(file, 'utf8').trim();
  }
  throw new Error(`${article}: unknown block {{${name}}}`);
}

// Scheduled publishing: an article or page whose date is after today (Kyiv time) stays off the
// site until that morning. The daily run in .github/workflows/deploy.yml publishes it.
const TODAY = process.env.PUBLISH_DATE || new Intl.DateTimeFormat('en-CA', { timeZone: 'Europe/Kyiv' }).format(new Date());
const sources = [
  ...readdirSync(join(root, 'content', 'articles')).filter((file) => file.endsWith('.md')).map((file) => ({ folder: 'articles', file })),
  ...readdirSync(join(root, 'content', 'pages')).filter((file) => file.endsWith('.md')).map((file) => ({ folder: 'pages', file })),
];
const scheduled = new Set(
  sources
    .filter(({ folder, file }) => {
      const head = read('content', folder, file).match(/^date:\s*"?(\d{4}-\d{2}-\d{2})/m);
      return head && head[1] > TODAY;
    })
    .map(({ file }) => file.replace(/\.md$/, '')),
);
// A link to an article or page that is not out yet becomes plain text, so no page links to a 404.
const unlinkScheduled = (html) =>
  html.replace(/<a href="\/(?:blog\/)?([a-z0-9-]+)\/(?:#[^"]*)?"[^>]*>([\s\S]*?)<\/a>/g, (whole, slug, text) =>
    scheduled.has(slug) ? text : whole,
  );

function renderBody(text, article) {
  const blocks = [];
  const source = text.replace(/^\{\{(\w+)((?:\s+\w+="[^"]*")*)\s*\}\}[ \t]*$/gm, (_, name, rest) => {
    const values = {};
    for (const found of rest.matchAll(/(\w+)="([^"]*)"/g)) values[found[1]] = found[2];
    blocks.push(specialBlock(name, values, article));
    return `\n<!--block:${blocks.length - 1}-->\n`;
  });
  const html = markdown.parse(source);
  const broken = html.match(/\{\{[^}]{0,80}/);
  if (broken) throw new Error(`${article}: a special block is not written correctly: ${broken[0]}…`);
  return unlinkScheduled(html.replace(/<!--block:(\d+)-->/g, (_, index) => blocks[Number(index)]));
}

const everything = sources
  .map(({ folder, file }) => {
    const isPage = folder === 'pages';
    const raw = read('content', folder, file).replace(/\r\n/g, '\n');
    const parts = raw.match(/^---\n([\s\S]*?)\n---\n?([\s\S]*)$/);
    if (!parts) throw new Error(`${file}: the fields block between --- lines is missing`);
    const fields = YAML.parse(parts[1]) ?? {};
    const slug = file.replace(/\.md$/, '');
    for (const needed of ['title', 'description', 'topic', 'date']) {
      if (!fields[needed]) throw new Error(`${file}: the field "${needed}" is empty`);
    }
    if (!/^[a-z0-9-]+$/.test(slug)) throw new Error(`${file}: the address may hold only small letters, digits and hyphens`);
    const date = String(fields.date).slice(0, 10);
    const faq = (fields.faq ?? []).filter((item) => item && item.question && item.answer);
    const body = renderBody(parts[2], file);
    const words = plain(`${fields.title} ${fields.lead ?? ''} ${body} ${faq.map((item) => `${item.question} ${item.answer}`).join(' ')}`).split(' ').length;
    return {
      ...fields,
      slug,
      isPage,
      url: isPage ? `/${slug}/` : `/blog/${slug}/`,
      date,
      updated: String(fields.updated || date).slice(0, 10),
      faq,
      body,
      words,
      minutes: fields.read_minutes || Math.max(1, Math.round(words / 230)),
      cardTitle: fields.card_title || fields.title,
      cardSummary: fields.card_summary || fields.description,
      image: fields.og_image || '/og/blog.png',
      order: fields.order ?? 999,
    };
  })
  .filter((article) => !article.draft && article.date <= TODAY)
  .sort((a, b) => b.date.localeCompare(a.date) || a.order - b.order || a.title.localeCompare(b.title));
const articles = everything.filter((item) => !item.isPage);
const landingPages = everything.filter((item) => item.isPage);

const cardValues = (article) => ({
  url: article.url,
  title: esc(article.cardTitle),
  topic: esc(article.topic),
  summary: esc(article.cardSummary),
  date: article.date,
  date_text: longDate(article.date),
  minutes: article.minutes,
});
const smallCards = (list) => list.map((article) => fill(template('card-small'), cardValues(article))).join('\n');

const organization = {
  '@type': 'Organization',
  '@id': `${ORIGIN}/#organization`,
  name: 'BiblePass',
  url: `${ORIGIN}/`,
  logo: { '@type': 'ImageObject', url: `${ORIGIN}/logo-512.png`, width: 512, height: 512 },
};
const jsonLd = (graph) =>
  `<script type="application/ld+json">${JSON.stringify({ '@context': 'https://schema.org', '@graph': graph }, null, 1)}</script>`;

for (const article of everything) {
  const address = `${ORIGIN}${article.url}`;
  const published = `${article.date}T09:00:00+00:00`;
  const modified = `${article.updated}T09:00:00+00:00`;
  const image = `${ORIGIN}${article.image}`;
  const answers = article.faq.map((item) => ({ question: item.question, answer: unlinkScheduled(markdown.parseInline(item.answer)) }));
  const graph = [
    {
      '@type': article.isPage ? 'Article' : 'BlogPosting',
      '@id': `${address}#article`,
      headline: article.title,
      description: article.description,
      image: { '@type': 'ImageObject', url: image, width: 1200, height: 630 },
      datePublished: published,
      dateModified: modified,
      author: {
        '@type': 'Person',
        '@id': `${ORIGIN}/#andrii-nalyvaiko`,
        name: settings.authorName,
        jobTitle: 'Founder',
        description: settings.authorBio,
        worksFor: { '@id': `${ORIGIN}/#organization` },
      },
      publisher: organization,
      mainEntityOfPage: { '@type': 'WebPage', '@id': address },
      ...(article.isPage ? {} : { isPartOf: { '@type': 'Blog', '@id': `${ORIGIN}/blog/#blog`, name: 'BiblePass blog' } }),
      articleSection: article.topic,
      ...(article.keywords ? { keywords: article.keywords } : {}),
      wordCount: article.words,
      inLanguage: 'en-US',
    },
    {
      '@type': 'BreadcrumbList',
      itemListElement: article.isPage
        ? [
            { '@type': 'ListItem', position: 1, name: 'Home', item: `${ORIGIN}/` },
            { '@type': 'ListItem', position: 2, name: article.title, item: address },
          ]
        : [
            { '@type': 'ListItem', position: 1, name: 'Home', item: `${ORIGIN}/` },
            { '@type': 'ListItem', position: 2, name: 'Blog', item: `${ORIGIN}/blog/` },
            { '@type': 'ListItem', position: 3, name: article.title, item: address },
          ],
    },
  ];
  if (answers.length) {
    graph.push({
      '@type': 'FAQPage',
      '@id': `${address}#faq`,
      mainEntity: answers.map((item) => ({
        '@type': 'Question',
        name: item.question,
        acceptedAnswer: { '@type': 'Answer', text: plain(item.answer) },
      })),
    });
  }
  const questions = answers.length
    ? `<section aria-labelledby="faq" style="margin: 48px 0 8px"><h2 id="faq" style="${H2}; margin-top: 0">Questions people ask</h2><div style="display: flex; flex-direction: column; gap: 14px; margin-top: 18px">${answers
        .map(
          (item) =>
            `<div style="background: #FFFFFF; border: 1px solid #E6DCC3; border-radius: 22px; padding: 24px 28px"><h3 style="margin: 0 0 8px; font-size: 20px; line-height: 1.3; font-weight: 800">${esc(item.question)}</h3><p style="margin: 0; font-size: 17px; line-height: 1.65">${item.answer}</p></div>`,
        )
        .join('')}</div></section>`
    : '';
  const others = articles.filter((other) => other.slug !== article.slug).slice(0, 3);
  const crumbs = article.isPage
    ? `<a href="/" style="color: #17142E; padding: 6px 0">Home</a>`
    : `<a href="/blog/" style="color: #17142E; padding: 6px 0">Blog</a>
<span aria-hidden="true" style="padding: 6px 0">/</span>
<a href="/blog/" style="color: #17142E; padding: 6px 0">${esc(article.topic)}</a>`;
  const byline = article.isPage
    ? ''
    : `<p style="margin: 0; font-size: 15px; font-weight: 600; color: #3A3350">By ${esc(settings.authorName)} · <time datetime="${article.date}">${longDate(article.date)}</time> · ${article.minutes} min read</p>`;
  const authorBox = article.isPage
    ? ''
    : `<div style="max-width: 1120px; margin: 0 auto; padding: 24px 24px 0">
<div style="border-top: 1px solid #E6DCC3; padding-top: 26px; display: flex; flex-wrap: wrap; gap: 16px; align-items: center">
<span aria-hidden="true" style="width: 56px; height: 56px; border-radius: 28px; background: #F6EEDC; color: #8A5E0A; font-weight: 800; font-size: 20px; display: flex; align-items: center; justify-content: center">${esc(settings.authorInitials)}</span>
<div style="flex: 1 1 280px; min-width: 0">
<p style="margin: 0; font-weight: 800">${esc(settings.authorName)}</p>
<p style="margin: 0; font-size: 16px; color: #625C70">${esc(settings.authorBio)}</p>
</div>
</div>
</div>`;
  write(
    article.url,
    page({
      title: esc(article.seo_title || article.title),
      head: `<meta name="description" content="${esc(article.description)}">
<link rel="canonical" href="${address}">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
<meta name="author" content="${esc(settings.authorName)}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="BiblePass">
<meta property="og:locale" content="en_US">
<meta property="og:title" content="${esc(article.title)}">
<meta property="og:description" content="${esc(article.description)}">
<meta property="og:url" content="${address}">
<meta property="og:image" content="${image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="${esc(article.title)}">
<meta property="article:published_time" content="${published}">
<meta property="article:modified_time" content="${modified}">
<meta property="article:author" content="${esc(settings.authorName)}">
<meta property="article:section" content="${esc(article.topic)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="${esc(article.title)}">
<meta name="twitter:description" content="${esc(article.description)}">
<meta name="twitter:image" content="${image}">
<meta name="twitter:image:alt" content="${esc(article.title)}">
${jsonLd(graph)}`,
      body: `${header}

<article>
<div style="max-width: 1120px; margin: 0 auto; padding: 32px 24px 0">
<div style="background: linear-gradient(135deg, #F6EEDC 0%, #E9CF93 100%); color: #17142E; border-radius: 28px; padding: 44px 48px 48px">
<nav aria-label="Breadcrumb" style="display: flex; flex-wrap: wrap; gap: 8px; font-size: 15px; font-weight: 700; margin-bottom: 72px">
${crumbs}
</nav>
<h1 style="margin: 0 0 18px; font-size: 54px; line-height: 1.08; font-weight: 800; letter-spacing: -0.02em; max-width: 900px">${esc(article.title)}</h1>
${article.lead ? `<p style="margin: 0 0 22px; font-size: 21px; line-height: 1.5; color: #3A3350; max-width: 820px">${esc(article.lead)}</p>\n` : ''}${byline}
</div>
</div>

<div style="max-width: 1120px; margin: 0 auto; padding: 40px 24px 0; font-size: 19px; line-height: 1.7">
${article.body}${questions}
</div>

${authorBox}
</article>
${
  others.length
    ? `
<section style="max-width: 1120px; margin: 0 auto; padding: 64px 24px 40px">
<h2 style="margin: 0 0 24px; font-size: 30px; line-height: 1.2; font-weight: 800; letter-spacing: -0.01em">Keep reading</h2>
<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 20px">
${smallCards(others)}
</div>
</section>
`
    : ''
}
${callToAction}

${footer}`,
    }),
  );
}

// ------------------------------------------------------------------- blog
const blogDescription =
  'Free Bible reading plans with printable PDFs, help for building a daily Bible reading habit, and ways to spend less time on your phone.';
const featured = articles.find((article) => article.featured) ?? articles[0];
const rest = articles.filter((article) => article !== featured);
const blogIntro = localise(template('blog-intro'), 'blog-intro').replace(/<nav aria-label="Topics"[\s\S]*?<\/nav>/, (nav) =>
  nav.replace(/<a href="\/blog\/"([^>]*)>([^<]+)<\/a>/g, '<a href="/blog/" data-filter="$2"$1>$2</a>'),
);
write(
  '/blog/',
  page({
    title: 'Bible Reading Plans and Habits: Blog | BiblePass',
    head: `<meta name="description" content="${esc(blogDescription)}">
<link rel="canonical" href="${ORIGIN}/blog/">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta property="og:type" content="website">
<meta property="og:site_name" content="BiblePass">
<meta property="og:title" content="BiblePass blog">
<meta property="og:description" content="${esc(blogDescription)}">
<meta property="og:url" content="${ORIGIN}/blog/">
<meta property="og:image" content="${ORIGIN}/og/blog.png">
<meta name="twitter:card" content="summary_large_image">
${jsonLd([
  {
    '@type': 'Blog',
    '@id': `${ORIGIN}/blog/#blog`,
    name: 'BiblePass blog',
    url: `${ORIGIN}/blog/`,
    description: blogDescription,
    inLanguage: 'en-US',
    publisher: { '@id': `${ORIGIN}/#organization` },
    blogPost: articles.map((article) => ({
      '@type': 'BlogPosting',
      headline: article.title,
      url: `${ORIGIN}${article.url}`,
      datePublished: article.date,
    })),
  },
  {
    '@type': 'BreadcrumbList',
    itemListElement: [
      { '@type': 'ListItem', position: 1, name: 'Home', item: `${ORIGIN}/` },
      { '@type': 'ListItem', position: 2, name: 'Blog', item: `${ORIGIN}/blog/` },
    ],
  },
])}`,
    body: `${headerOnBlog}

${blogIntro}
${
  featured
    ? `
<section style="max-width: 1120px; margin: 0 auto; padding: 12px 24px 24px">
${fill(template('card-featured'), cardValues(featured))}
</section>
`
    : ''
}
<section style="max-width: 1120px; margin: 0 auto; padding: 12px 24px 40px">
<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px">
${rest.map((article) => fill(template('card'), cardValues(article))).join('\n')}
</div>
<p id="no-articles" hidden style="margin: 8px 0 0; font-size: 19px; color: #625C70">No articles on this topic yet.</p>
</section>

${callToAction}

${footer}
<script>
(function () {
  var chips = [].slice.call(document.querySelectorAll('[data-filter]'));
  var cards = [].slice.call(document.querySelectorAll('[data-topic]'));
  var none = document.getElementById('no-articles');
  if (chips.length < 2) return;
  var on = chips[0].getAttribute('style'), off = chips[1].getAttribute('style');
  function show(topic) {
    var shown = 0;
    cards.forEach(function (card) {
      var match = topic === 'All' || card.getAttribute('data-topic') === topic;
      card.style.display = match ? 'flex' : 'none';
      if (match) shown++;
    });
    chips.forEach(function (chip) {
      var active = chip.getAttribute('data-filter') === topic;
      chip.setAttribute('style', active ? on : off);
      if (active) chip.setAttribute('aria-current', 'true'); else chip.removeAttribute('aria-current');
    });
    none.hidden = shown > 0;
  }
  chips.forEach(function (chip) {
    chip.addEventListener('click', function (e) { e.preventDefault(); show(chip.getAttribute('data-filter')); });
  });
})();
</script>`,
  }),
);

// ------------------------------------------------------------------- home
const homeTitle = 'BiblePass: The Screen Time App That Unlocks After You Read the Bible';
const homeDescription =
  'A screen time limit app for iPhone: Instagram, TikTok and other apps stay locked until you read the Bible. One minute of reading earns 3, 5 or 10 minutes.';
const home = unlinkScheduled(localise(fill(template('home'), { blog_cards: smallCards(articles.slice(0, 3)) }), 'home'));
const homeQuestions = [...home.matchAll(/<details[^>]*>\s*<summary[^>]*>([\s\S]*?)<\/summary>([\s\S]*?)<\/details>/g)].map((found) => ({
  '@type': 'Question',
  name: plain(found[1]),
  acceptedAnswer: { '@type': 'Answer', text: plain(found[2]) },
}));
write(
  '/',
  page({
    title: esc(homeTitle),
    head: `<meta name="description" content="${esc(homeDescription)}">
<link rel="canonical" href="${ORIGIN}/">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
<meta property="og:type" content="website">
<meta property="og:site_name" content="BiblePass">
<meta property="og:locale" content="en_US">
<meta property="og:title" content="Read what matters first, scroll after">
<meta property="og:description" content="${esc(homeDescription)}">
<meta property="og:url" content="${ORIGIN}/">
<meta property="og:image" content="${ORIGIN}/og/home.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="BiblePass: read what matters first, scroll after">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="Read what matters first, scroll after">
<meta name="twitter:description" content="${esc(homeDescription)}">
<meta name="twitter:image" content="${ORIGIN}/og/home.png">
${jsonLd([
  { ...organization, email: SUPPORT, founder: { '@id': `${ORIGIN}/#andrii-nalyvaiko` } },
  {
    '@type': 'Person',
    '@id': `${ORIGIN}/#andrii-nalyvaiko`,
    name: settings.authorName,
    jobTitle: 'Founder',
    worksFor: { '@id': `${ORIGIN}/#organization` },
  },
  {
    '@type': 'WebSite',
    '@id': `${ORIGIN}/#website`,
    url: `${ORIGIN}/`,
    name: 'BiblePass',
    inLanguage: 'en-US',
    publisher: { '@id': `${ORIGIN}/#organization` },
  },
  {
    '@type': 'SoftwareApplication',
    '@id': `${ORIGIN}/#app`,
    name: 'BiblePass: Screen Time Control',
    operatingSystem: 'iOS',
    applicationCategory: 'LifestyleApplication',
    description: homeDescription,
    publisher: { '@id': `${ORIGIN}/#organization` },
    offers: { '@type': 'Offer', price: '0', priceCurrency: 'USD' },
  },
  { '@type': 'FAQPage', '@id': `${ORIGIN}/#faq`, mainEntity: homeQuestions },
])}`,
    body: home,
  }),
);

// ------------------------------------------------------------ plain pages
// `first` is markup for the very start of the head, before analytics loads.
const plainPage = ({ address, title, description, robots = 'index, follow', content, first = '' }) =>
  write(
    address,
    page({
      title: esc(title),
      head: `${first}<meta name="description" content="${esc(description)}">
${address.endsWith('/') ? `<link rel="canonical" href="${ORIGIN}${address}">\n` : ''}<meta name="robots" content="${robots}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="BiblePass">
<meta property="og:title" content="${esc(title)}">
<meta property="og:description" content="${esc(description)}">
<meta property="og:image" content="${ORIGIN}/og/home.png">`,
      body: `${header}
<main style="max-width: 820px; margin: 0 auto; padding: 56px 24px 88px; font-size: 19px; line-height: 1.7">
${content}
</main>
${footer}`,
    }),
  );

const h1 = 'margin: 0 0 14px; font-size: 48px; line-height: 1.1; font-weight: 800; letter-spacing: -0.02em';
const h2 = 'margin: 40px 0 12px; font-size: 28px; line-height: 1.2; font-weight: 800; letter-spacing: -0.01em';
const styled = (html) =>
  html
    .replaceAll('<h1>', `<h1 style="${h1}">`)
    .replaceAll('<h2>', `<h2 style="${h2}">`)
    .replaceAll('<p class="note">', '<p style="margin: 0 0 8px; font-size: 16px; color: #625C70">')
    .replaceAll('<p>', '<p style="margin: 0 0 16px">')
    .replaceAll('<ul>', '<ul style="margin: 0 0 16px; padding-left: 24px">');

plainPage({
  address: '/privacy/',
  title: 'Privacy Policy | BiblePass',
  description: 'BiblePass collects nothing: no account, no analytics in the app, and everything stays on your iPhone. Read the full privacy policy.',
  content: styled(privacyHtml),
});

plainPage({
  address: '/terms/',
  title: 'Terms of Use | BiblePass',
  description: 'Terms of Use for the BiblePass app and the BiblePass Plus subscription.',
  content: styled(termsHtml),
});

const storeButton = (label, small, url) =>
  `<a href="${esc(url)}" rel="noopener" style="background: #17142E; color: #FFFFFF; text-decoration: none; padding: 13px 26px; border-radius: 16px; display: flex; flex-direction: column; line-height: 1.2"><span style="font-size: 13px; font-weight: 600; color: #EDE6D3">${small}</span><span style="font-size: 20px; font-weight: 800">${label}</span></a>`;
const inStores = [settings.appStoreUrl && storeButton('App Store', 'Download on the', settings.appStoreUrl)].filter(Boolean);
plainPage({
  address: '/get/',
  title: 'Get BiblePass for iPhone',
  description: 'Where to get BiblePass, the iPhone app that keeps social apps locked until you read the Bible.',
  robots: inStores.length ? 'index, follow' : 'noindex, follow',
  content: `<h1 style="${h1}">Get BiblePass</h1>
${
  inStores.length
    ? `<p style="margin: 0 0 24px; color: #625C70">BiblePass is free to start: lock one app and read the whole Bible. On iPhone now; the Android version is coming soon.</p>
<div style="display: flex; flex-wrap: wrap; gap: 12px">${inStores.join('\n')}</div>`
    : `<p style="margin: 0 0 16px">BiblePass is not in the App Store yet. Apple is reviewing the first version for iPhone.</p>
<p style="margin: 0 0 16px">Write to <a href="mailto:${SUPPORT}?subject=Tell%20me%20when%20BiblePass%20is%20out">${SUPPORT}</a> and we will email you the day it is out. We will use your address for that one message only.</p>
<p style="margin: 0"><a href="/blog/" style="font-weight: 800">Get a free Bible reading plan while you wait</a></p>`
}`,
});

plainPage({
  address: '/404.html',
  title: 'Page not found | BiblePass',
  description: 'This page does not exist.',
  robots: 'noindex',
  content: `<h1 style="${h1}">Page not found</h1>
<p style="margin: 0 0 16px">This address does not lead anywhere. Try the <a href="/">home page</a> or the <a href="/blog/">blog</a>.</p>`,
});

// Addresses that moved. GitHub Pages has no server redirects, so each old address gets a small
// page that sends the visitor (and Google, through the canonical link) to the new one.
const moved = { '/bible-in-a-year-reading-plan/': '/blog/bible-in-a-year-reading-plan/' };
for (const [from, to] of Object.entries(moved)) {
  write(
    from,
    `<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Moved</title><link rel="canonical" href="${ORIGIN}${to}"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url=${to}"></head><body><p>This page moved to <a href="${to}">${ORIGIN}${to}</a>.</p></body></html>\n`,
  );
}

// ------------------------------------------------------- files and lists
cpSync(join(root, 'static'), out, { recursive: true });
writeFileSync(join(out, 'CNAME'), `${DOMAIN}\n`);
writeFileSync(join(out, '.nojekyll'), '');

const today = new Date().toISOString().slice(0, 10);
const newest = articles.map((article) => article.updated).sort().pop() ?? today;
const listed = [
  { address: '/', updated: newest },
  { address: '/blog/', updated: newest },
  ...landingPages.map((item) => ({ address: item.url, updated: item.updated })),
  ...articles.map((article) => ({ address: article.url, updated: article.updated })),
  { address: '/privacy/', updated: today },
  { address: '/terms/', updated: today },
];
writeFileSync(
  join(out, 'sitemap.xml'),
  `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
${listed.map((item) => `  <url><loc>${ORIGIN}${item.address}</loc><lastmod>${item.updated}</lastmod></url>`).join('\n')}
</urlset>
`,
);
writeFileSync(join(out, 'robots.txt'), `User-agent: *\nAllow: /\nDisallow: /admin/\n\nSitemap: ${ORIGIN}/sitemap.xml\n`);

console.log(
  `_site/ built: home, blog, ${landingPages.length} pages (${landingPages.map((item) => item.slug).join(', ')}), ${articles.length} articles (${articles.map((article) => article.slug).join(', ')}), ${scheduled.size} scheduled; analytics ${GA_ID || 'off'}; App Store ${inStores.length ? 'linked' : 'not linked yet'}`,
);
