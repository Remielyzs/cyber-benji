// Local, offline wiki reader for the Cyber Benji stage.
// All displayed strings come from textContent; no user/remote HTML is parsed.

const STYLE_ID = 'cyber-benji-wiki-style';
const SKIP_SELECTOR = 'a,button,script,style,noscript,textarea,input,select,option,q,blockquote,code,pre,[contenteditable="true"],[data-wiki-skip],.wiki-link';

const CSS = `
html.wiki-modal-open{overscroll-behavior:none}
#analysis .wiki-link,#profile .wiki-link,#emperor .wiki-link,
.wiki-dialog .wiki-link{
  appearance:none;display:inline;min-height:0;margin:0;padding:0 1px;
  border:0;border-bottom:1px dashed #e9c588;border-radius:2px;
  background:linear-gradient(transparent 64%,#e9c5881f 0);
  color:#ffdd9f;font:inherit;line-height:inherit;letter-spacing:inherit;
  vertical-align:baseline;text-decoration:none;cursor:pointer;
  overflow-wrap:anywhere;text-align:inherit;
}
#analysis .wiki-link:hover,#profile .wiki-link:hover,#emperor .wiki-link:hover,
.wiki-dialog .wiki-link:hover{color:#fff3cc;border-bottom-color:#fff3cc;background:#e9c5882e}
#analysis .wiki-link:focus-visible,#profile .wiki-link:focus-visible,
#emperor .wiki-link:focus-visible,.wiki-dialog .wiki-link:focus-visible{
  outline:2px solid #b4ebff;outline-offset:3px;
}
#public .wiki-entry{
  appearance:none;display:inline-flex;align-items:center;justify-content:center;
  margin:9px auto 0;padding:6px 14px;min-height:36px;
  border:1px solid #e9c58866;border-radius:999px;
  background:#e9c58812;color:#ffe0a3;
  font:14px/1.3 STKaiti,KaiTi,'Songti SC',serif;letter-spacing:.06em;
  cursor:pointer;
}
#public .wiki-entry:hover{background:#e9c58822;border-color:#e9c588cc;color:#fff1c9}
#public .wiki-entry:focus-visible{outline:2px solid #b4ebff;outline-offset:3px}

dialog.wiki-dialog{
  --wiki-bg:#12102a;--wiki-panel:#15122e;--wiki-ink:#f6e8ce;
  --wiki-muted:#bbb5d2;--wiki-gold:#e9c588;--wiki-accent:#89c3fa;
  box-sizing:border-box;position:fixed;inset:0;margin:auto;
  width:min(720px,calc(100vw - 24px));height:min(820px,calc(100dvh - 24px));
  max-width:none;max-height:none;padding:0;overflow:hidden;
  border:1px solid #c49b62b8;border-radius:18px;
  background:
    radial-gradient(ellipse at 50% 0,color-mix(in srgb,var(--wiki-accent) 18%,transparent),transparent 58%),
    linear-gradient(180deg,#17142f,#0d0b20);
  color:var(--wiki-ink);color-scheme:dark;
  box-shadow:0 24px 70px #02010bcc,inset 0 0 0 1px #e9c58826;
  font:16px/1.78 system-ui,sans-serif;
}
dialog.wiki-dialog[open]{display:flex;flex-direction:column}
dialog.wiki-dialog::backdrop{background:#050412d9;backdrop-filter:blur(4px)}
.wiki-dialog *,.wiki-dialog *::before,.wiki-dialog *::after{box-sizing:border-box}
.wiki-dialog button{
  appearance:none;font:inherit;color:inherit;cursor:pointer;
  min-height:36px;padding:5px 11px;border:1px solid #ae895766;border-radius:12px;
  background:#211b3bd9;font-size:13px;line-height:1.25;
}
.wiki-dialog button:hover:not(:disabled){color:#ffe3ad;border-color:#c9a672;background:#2a2148e6}
.wiki-dialog button:focus-visible{outline:2px solid #b4ebff;outline-offset:2px}
.wiki-dialog button:disabled{opacity:.42;cursor:not-allowed}
.wiki-bar{
  flex:0 0 auto;display:flex;align-items:center;gap:8px;min-width:0;
  padding:10px 12px;border-bottom:1px solid #ae89574d;background:#15122ed9;
}
.wiki-brand{
  flex:1 1 auto;min-width:0;text-align:center;white-space:nowrap;
  overflow:hidden;text-overflow:ellipsis;color:var(--wiki-gold);
  font:16px/1.35 STKaiti,KaiTi,'Songti SC',serif;letter-spacing:.08em;
}
.wiki-badge{
  display:inline-block;margin-left:4px;padding:1px 6px;
  border:1px solid #e9c58866;border-radius:999px;
  color:#ffd993;font:11px/1.5 system-ui,sans-serif;letter-spacing:0;vertical-align:1px;
}
.wiki-scroll{
  flex:1 1 auto;min-height:0;overflow:auto;overflow-x:hidden;
  overscroll-behavior:contain;-webkit-overflow-scrolling:touch;
  padding:clamp(16px,4vw,30px);scrollbar-color:#927452 #100e21;
}
.wiki-article{max-width:640px;margin:0 auto;min-width:0}
.wiki-eyebrow{margin:0 0 8px;color:#ffd58f;font:13px/1.55 system-ui,sans-serif;letter-spacing:.04em}
.wiki-title{
  margin:0 0 8px;color:#ffe6b9;overflow-wrap:anywhere;
  font:clamp(24px,5.5vw,36px)/1.28 STKaiti,KaiTi,'Songti SC',serif;letter-spacing:.04em;
}
.wiki-title:focus{outline:none}
.wiki-title:focus-visible{outline:2px solid #b4ebff;outline-offset:4px;border-radius:4px}
.wiki-meta{display:flex;flex-wrap:wrap;gap:4px 12px;margin:0;color:var(--wiki-gold);font:15px/1.65 STKaiti,KaiTi,'Songti SC',serif}
.wiki-meta span{min-width:0;overflow-wrap:anywhere}
.wiki-meta span+span:before{content:'·';margin-right:12px;color:#ae8957}
.wiki-rule{height:1px;margin:14px 0 16px;background:linear-gradient(90deg,#c49b62aa,transparent)}
.wiki-body p{margin:0 0 1em;color:#ede7f8;text-align:justify;overflow-wrap:anywhere;word-break:break-word}
.wiki-body p:last-child{margin-bottom:0}
.wiki-body p.wiki-empty{color:var(--wiki-muted);text-align:left}
.wiki-disclaimer{
  margin:22px 0 0;padding:10px 12px;border:1px solid #ae89574d;border-radius:10px;
  background:#0c0a1b66;color:var(--wiki-muted);font-size:13px;line-height:1.65;overflow-wrap:anywhere;
}
.wiki-nav{
  flex:0 0 auto;display:flex;align-items:center;justify-content:space-between;gap:8px;
  padding:10px 12px;border-top:1px solid #ae89574d;background:#15122ed9;
}
.wiki-nav button{flex:0 1 auto;min-width:0}
.wiki-pos{flex:1 1 auto;min-width:0;text-align:center;color:var(--wiki-muted);font-size:12px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}

@media (max-width:420px){
  dialog.wiki-dialog{
    width:100vw;height:100dvh;max-width:100vw;max-height:100dvh;
    margin:0;border-radius:0;border-left:0;border-right:0;
  }
  .wiki-bar{padding:8px 10px;gap:6px}
  .wiki-bar button{padding:5px 8px;font-size:12px}
  .wiki-brand{font-size:14px}
  .wiki-scroll{padding:16px 14px}
  .wiki-nav{padding:8px 10px}
  .wiki-nav button{padding:5px 8px;font-size:12px}
}
@media (max-height:520px) and (min-width:421px){
  dialog.wiki-dialog{height:calc(100dvh - 8px);width:min(760px,calc(100vw - 8px));max-height:calc(100dvh - 8px)}
}
@media (prefers-reduced-motion:reduce){
  dialog.wiki-dialog *{scroll-behavior:auto}
}
`;

function getData(lang) {
  const court = window.court || {}, annals = window.annals || {};
  if (lang !== 'en') return {court, annals};
  return {court: {...court, ...window.courtEn}, annals: {...annals, ...window.annalsEn}};
}

function safeColor(raw) {
  if (typeof raw !== 'string') return null;
  const hex = raw.trim().replace(/^#/, '');
  return /^[0-9a-fA-F]{3,8}$/.test(hex) ? '#' + hex : null;
}

function getEntry(key, {court, annals}) {
  if (typeof key !== 'string' || !key) return null;
  const row = Array.isArray(court[key]) ? court[key] : null;
  const annal = (annals[key] && typeof annals[key] === 'object') ? annals[key] : null;
  if (!row && !annal) return null;
  const name = (annal && typeof annal.name === 'string' && annal.name.trim())
    || (row && typeof row[0] === 'string' && row[0].trim())
    || key;
  return {
    key,
    name,
    title: (annal && typeof annal.title === 'string' && annal.title.trim()) || '',
    body: (annal && typeof annal.body === 'string') ? annal.body : '',
    order: (annal && typeof annal.order === 'string' && annal.order.trim()) || '',
    row
  };
}

const unaccent = text => text.normalize('NFD').replace(/\p{M}/gu, '');

function buildAliases(data, lang) {
  const zh = getData('zh');
  const names = new Map(), folded = new Map();
  const keys = new Set([...Object.keys(data.annals), ...Object.keys(data.court)]);
  for (const key of keys) {
    const full = getEntry(key, zh)?.name;
    if (full) {
      names.set(full, key);
      if (full.startsWith('蛙') && full.length >= 3) names.set(full.slice(1), key);
    }
    if (lang !== 'en') continue;
    const name = getEntry(key, data)?.name.replace(/^Emperor\s+/i, '').normalize('NFC').toLowerCase();
    if (!name) continue;
    names.set(name, key);
    // Jìngzōng and Jǐngzōng coincide without tones. Match the portal's default.
    const plain = unaccent(name);
    if (!folded.has(plain) || key === 'gongjingzong') folded.set(plain, key);
    names.set(name.replace(/ō/g, 'o'), key);
  }
  const patterns = [...names.keys()].filter(s => /^\p{Script=Han}+$/u.test(s)).sort((a,b) => b.length-a.length);
  if (lang === 'en') patterns.push(String.raw`(?:Emperor\s+)?[\p{Script=Latin}\p{M}\d_]+`);
  return {names, folded, pattern: new RegExp(patterns.join('|') || '(?!)', 'giu')};
}

// Match the original text so decomposed accents never shift link boundaries.
function findMatches(text, {names, folded, pattern}) {
  const found = [];
  for (const match of text.matchAll(pattern)) {
    const name = match[0].replace(/^Emperor\s+/i, '').normalize('NFC').toLowerCase();
    const key = names.get(name) || folded.get(unaccent(name));
    if (key) found.push({index: match.index, length: match[0].length, key});
  }
  return found;
}

function makeWikiButton(label, key, options) {
  const btn = document.createElement('button');
  btn.type = 'button';
  btn.className = 'wiki-link' + (options && options.linkClass ? ' ' + options.linkClass : '');
  btn.dataset.wikiKey = key;
  btn.textContent = label;
  const desc = options.linkAria?.replace('{name}', () => label) ?? options.labelPrefix + label;
  btn.setAttribute('aria-label', desc);
  btn.title = desc;
  btn.addEventListener('click', (ev) => {
    ev.preventDefault();
    ev.stopPropagation();
    if (options && typeof options.onOpen === 'function') options.onOpen(key, btn);
  });
  return btn;
}

function appendLinkified(parent, text, aliases, options, matches = findMatches(text, aliases)) {
  const skipKey = options && options.skipKey;
  let last = 0;
  let linked = false;
  for (const m of matches) {
    if (m.key === skipKey || (options.onlyKey && m.key !== options.onlyKey)) continue;
    if (m.index > last) parent.append(document.createTextNode(text.slice(last, m.index)));
    const label = text.slice(m.index, m.index + m.length);
    parent.append(makeWikiButton(label, m.key, options));
    last = m.index + m.length;
    linked = true;
  }
  if (!linked) {
    if (text) parent.append(document.createTextNode(text));
    return;
  }
  if (last < text.length) parent.append(document.createTextNode(text.slice(last)));
}

function linkifyRoot(root, aliases, options) {
  if (!root) return;
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
    acceptNode(node) {
      if (!node.nodeValue || !node.nodeValue.trim()) return NodeFilter.FILTER_REJECT;
      const parent = node.parentElement;
      if (!parent) return NodeFilter.FILTER_REJECT;
      if (parent.closest(SKIP_SELECTOR)) return NodeFilter.FILTER_REJECT;
      return NodeFilter.FILTER_ACCEPT;
    }
  });
  const nodes = [];
  while (walker.nextNode()) nodes.push(walker.currentNode);
  for (const node of nodes) {
    if (!node.parentNode) continue;
    const text = node.nodeValue;
    const matches = findMatches(text, aliases);
    if (!matches.length) continue;
    const frag = document.createDocumentFragment();
    appendLinkified(frag, text, aliases, options, matches);
    if (frag.childNodes.length) node.parentNode.replaceChild(frag, node);
  }
}

function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text != null) node.textContent = text;
  return node;
}

function injectStyle() {
  if (typeof document === 'undefined' || document.getElementById(STYLE_ID)) return;
  const style = document.createElement('style');
  style.id = STYLE_ID;
  style.textContent = CSS;
  (document.head || document.documentElement).append(style);
}

export function mountWiki({getKey, getLang = () => 'zh'} = {}) {
  if (typeof document === 'undefined') return {refresh() {}};
  injectStyle();

  const T = key => window.ui?.[getLang()]?.[key] ?? window.ui?.zh?.[key] ?? key;
  const linkLabels = () => ({labelPrefix: T('wiki.readPrefix'), linkAria: window.ui?.[getLang()]?.['misc.wikiLinkAria']});
  let data, aliases;
  let dialog = null;
  let brand, closeBtn, switchBtn, eyebrow, note;
  let scroller = null;
  let titleEl = null;
  let metaEl = null;
  let bodyEl = null;
  let prevBtn = null;
  let nextBtn = null;
  let posEl = null;
  let backBtn = null;
  let activeKey = null;
  let historyKeys = [];
  let modalState = null;

  function resolveKey() {
    let key = null;
    if (typeof getKey === 'function') {
      try { key = getKey(); } catch {}
    }
    if (typeof key === 'string' && getEntry(key, data)) return key;
    const courtKeys = Object.keys(data.court);
    if (courtKeys.length === 1) return courtKeys[0];
    const pick = document.getElementById('pick');
    if (pick && typeof pick.value === 'string' && getEntry(pick.value, data)) return pick.value;
    const emperor = document.getElementById('emperor');
    if (emperor) {
      const text = emperor.textContent || '';
      const keys = [...new Set([...Object.keys(data.court), ...Object.keys(data.annals)])];
      for (const k of keys) {
        const entry = getEntry(k, data);
        if (entry && entry.name && text.includes(entry.name)) return k;
      }
    }
    return courtKeys[0] || Object.keys(data.annals)[0] || null;
  }

  function getSequence() {
    const out = [];
    const seen = new Set();
    for (const key of Object.keys(data.annals)) {
      if (!seen.has(key)) { seen.add(key); out.push(key); }
    }
    for (const key of Object.keys(data.court)) {
      if (!seen.has(key)) { seen.add(key); out.push(key); }
    }
    return out;
  }

  function lockScroll() {
    const html = document.documentElement;
    const body = document.body;
    modalState.htmlOverflow = html.style.overflow;
    modalState.bodyOverflow = body.style.overflow;
    html.style.overflow = 'hidden';
    body.style.overflow = 'hidden';
    html.classList.add('wiki-modal-open');
  }

  function unlockScroll(ms) {
    document.documentElement.style.overflow = ms.htmlOverflow;
    document.body.style.overflow = ms.bodyOverflow;
    document.documentElement.classList.remove('wiki-modal-open');
  }

  function ensureDialog() {
    if (dialog) return dialog;

    dialog = el('dialog', 'wiki-dialog');
    dialog.id = 'wiki-dialog';
    dialog.setAttribute('aria-modal', 'true');
    dialog.setAttribute('aria-labelledby', 'wiki-article-title');
    dialog.setAttribute('aria-describedby', 'wiki-disclaimer');

    // A <header> inherits the fixed stage toolbar and obscures the tale.
    const bar = el('div', 'wiki-bar');
    backBtn = el('button', 'wiki-btn');
    backBtn.type = 'button';
    backBtn.addEventListener('click', goBack);
    brand = el('div', 'wiki-brand');
    closeBtn = el('button', 'wiki-btn wiki-close');
    closeBtn.type = 'button';
    closeBtn.addEventListener('click', closeDialog);
    bar.append(backBtn, brand, closeBtn);

    scroller = el('div', 'wiki-scroll');
    const article = el('article', 'wiki-article');
    eyebrow = el('p', 'wiki-eyebrow');
    article.append(eyebrow);
    titleEl = el('h1', 'wiki-title');
    titleEl.id = 'wiki-article-title';
    titleEl.tabIndex = -1;
    metaEl = el('p', 'wiki-meta');
    bodyEl = el('div', 'wiki-body');
    note = el('p', 'wiki-disclaimer');
    note.id = 'wiki-disclaimer';
    article.append(titleEl, metaEl, el('div', 'wiki-rule'), bodyEl, note);
    // showModal makes the stage header inert while a tale is open.
    const lang = document.getElementById('lang');
    if (lang) {
      switchBtn = el('button', 'wiki-lang');
      switchBtn.type = 'button';
      switchBtn.addEventListener('click', () => lang.click());
      article.append(switchBtn);
    }
    scroller.append(article);

    const nav = el('footer', 'wiki-nav');
    prevBtn = el('button', 'wiki-btn wiki-prev');
    prevBtn.type = 'button';
    prevBtn.addEventListener('click', goPrev);
    posEl = el('span', 'wiki-pos');
    nextBtn = el('button', 'wiki-btn wiki-next');
    nextBtn.type = 'button';
    nextBtn.addEventListener('click', goNext);
    nav.append(prevBtn, posEl, nextBtn);

    dialog.append(bar, scroller, nav);
    document.body.append(dialog);

    dialog.addEventListener('cancel', (ev) => {
      ev.preventDefault();
      closeDialog();
    });
    dialog.addEventListener('keydown', (ev) => {
      // Keep viewer's global arrow/Escape shortcuts from acting behind the modal.
      ev.stopPropagation();
      if (ev.key === 'Escape') {
        ev.preventDefault();
        closeDialog();
      } else if (ev.key === 'ArrowLeft') {
        ev.preventDefault();
        goPrev();
      } else if (ev.key === 'ArrowRight') {
        ev.preventDefault();
        goNext();
      }
    });
    dialog.addEventListener('click', (ev) => {
      if (ev.target === dialog) closeDialog();
    });
    dialog.addEventListener('close', finalizeClose);
    return dialog;
  }

  function renderArticle(key, opts) {
    brand.replaceChildren(T('wiki.brand'), el('span', 'wiki-badge', T('wiki.badge')));
    closeBtn.textContent = T('wiki.close');
    closeBtn.setAttribute('aria-label', T('wiki.closeAria'));
    if (switchBtn) switchBtn.textContent = T('langSwitchAria');
    eyebrow.textContent = T('wiki.eyebrow');
    note.textContent = T('wiki.disclaimer');
    prevBtn.textContent = T('wiki.prev');
    nextBtn.textContent = T('wiki.next');
    const entry = getEntry(key, data);
    if (!entry) return;
    activeKey = key;
    const row = entry.row;

    const accent = row ? safeColor(row[3]) : null;
    if (accent) dialog.style.setProperty('--wiki-accent', accent);
    else dialog.style.removeProperty('--wiki-accent');

    titleEl.textContent = entry.title || T('wiki.captionFallback').replace('{name}', entry.name);
    metaEl.replaceChildren();
    const metaParts = [entry.name];
    if (entry.order) metaParts.push(entry.order);
    if (row && typeof row[1] === 'string' && row[1].trim()) metaParts.push(T('wiki.metaAlias') + row[1].trim());
    if (row && typeof row[4] === 'string' && row[4].trim()) metaParts.push(T('wiki.metaHonor') + row[4].trim());
    for (const text of metaParts) metaEl.append(el('span', '', text));

    bodyEl.replaceChildren();
    const lines = entry.body.split(/\r?\n+/).map(s => s.trim()).filter(Boolean);
    if (!lines.length) {
      bodyEl.append(el('p', 'wiki-empty', T('wiki.empty')));
    } else {
      for (const line of lines) {
        const p = document.createElement('p');
        appendLinkified(p, line, aliases, {
          ...linkLabels(), skipKey: key,
          onOpen: (target) => navigateTo(target)
        });
        bodyEl.append(p);
      }
    }

    const seq = getSequence();
    const index = seq.indexOf(key);
    if (index >= 0) {
      const prev = index > 0 ? getEntry(seq[index - 1], data) : null;
      const next = index < seq.length - 1 ? getEntry(seq[index + 1], data) : null;
      prevBtn.disabled = !prev;
      nextBtn.disabled = !next;
      prevBtn.setAttribute('aria-label', prev ? T('wiki.prevAria').replace('{name}', prev.name) : T('wiki.first'));
      nextBtn.setAttribute('aria-label', next ? T('wiki.nextAria').replace('{name}', next.name) : T('wiki.last'));
      prevBtn.title = prev ? prev.name : '';
      nextBtn.title = next ? next.name : '';
      posEl.textContent = (index + 1) + ' / ' + seq.length;
    } else {
      prevBtn.disabled = true;
      nextBtn.disabled = true;
      posEl.textContent = '';
    }
    backBtn.textContent = T(historyKeys.length ? 'wiki.back' : 'wiki.backStage');
    backBtn.setAttribute('aria-label', T(historyKeys.length ? 'wiki.backPrevAria' : 'wiki.backStageAria'));

    if (scroller) scroller.scrollTop = opts?.scrollTop || 0;
    if (opts && opts.focus) {
      try { titleEl.focus({preventScroll: true}); }
      catch { titleEl.focus(); }
    }
  }

  function openWiki(key, trigger) {
    if (!getEntry(key, data)) return;
    const d = ensureDialog();
    if (!d.open) {
      const opener = (trigger instanceof HTMLElement) ? trigger
        : (document.activeElement instanceof HTMLElement ? document.activeElement : null);
      modalState = {
        scrollX: window.scrollX || 0,
        scrollY: window.scrollY || 0,
        opener,
        htmlOverflow: '',
        bodyOverflow: ''
      };
      historyKeys = [];
      lockScroll();
      if (typeof d.showModal === 'function') {
        try { d.showModal(); }
        catch { d.setAttribute('open', ''); }
      } else {
        d.setAttribute('open', '');
      }
    }
    renderArticle(key, {focus: true});
  }

  function navigateTo(key) {
    if (!key || key === activeKey) return;
    if (!getEntry(key, data)) return;
    if (activeKey) historyKeys.push(activeKey);
    renderArticle(key, {focus: true});
  }

  function goPrev() {
    const seq = getSequence();
    const i = seq.indexOf(activeKey);
    if (i > 0) navigateTo(seq[i - 1]);
  }

  function goNext() {
    const seq = getSequence();
    const i = seq.indexOf(activeKey);
    if (i >= 0 && i < seq.length - 1) navigateTo(seq[i + 1]);
  }

  function goBack() {
    while (historyKeys.length) {
      const key = historyKeys.pop();
      if (getEntry(key, data)) {
        renderArticle(key, {focus: true});
        return;
      }
    }
    closeDialog();
  }

  function finalizeClose() {
    if (!modalState) return;
    const ms = modalState;
    modalState = null;
    historyKeys = [];
    activeKey = null;
    unlockScroll(ms);
    try { window.scrollTo(ms.scrollX, ms.scrollY); } catch {}
    const opener = ms.opener;
    if (opener && opener.isConnected && typeof opener.focus === 'function') {
      try { opener.focus({preventScroll: true}); }
      catch { opener.focus(); }
    }
    try { window.scrollTo(ms.scrollX, ms.scrollY); } catch {}
    if (typeof requestAnimationFrame === 'function') {
      requestAnimationFrame(() => {
        try { window.scrollTo(ms.scrollX, ms.scrollY); } catch {}
      });
    }
  }

  function closeDialog() {
    if (!dialog) return;
    if (dialog.open) {
      if (typeof dialog.close === 'function') {
        try { dialog.close(); }
        catch { dialog.removeAttribute('open'); }
      } else {
        dialog.removeAttribute('open');
      }
    }
    finalizeClose();
  }

  function enhanceEmperor(key, aliases) {
    const emperor = document.getElementById('emperor');
    if (!emperor) return;
    const raw = emperor.textContent || '';
    if (!raw.trim()) {
      delete emperor.dataset.wikiSignature;
      return;
    }
    const sig = (key || '') + '|' + raw;
    if (emperor.dataset.wikiSignature === sig && emperor.querySelector('.wiki-emperor-link')) return;
    emperor.dataset.wikiSignature = sig;
    emperor.replaceChildren();
    appendLinkified(emperor, raw, aliases, {
      ...linkLabels(), onlyKey: key,
      linkClass: 'wiki-emperor-link',
      onOpen: (k, btn) => openWiki(k, btn)
    });
  }

  function updateEntryButton(key) {
    const pub = document.getElementById('public');
    if (!pub) return;
    let btn = document.getElementById('wiki-current-entry');
    const entry = key ? getEntry(key, data) : null;
    if (!entry) {
      if (btn) btn.hidden = true;
      return;
    }
    if (!btn || !pub.contains(btn)) {
      btn = el('button', 'wiki-entry');
      btn.id = 'wiki-current-entry';
      btn.type = 'button';
      const honor = document.getElementById('honor');
      const emperor = document.getElementById('emperor');
      if (honor && honor.parentNode === pub) honor.after(btn);
      else if (emperor && emperor.parentNode === pub) emperor.after(btn);
      else pub.append(btn);
      btn.addEventListener('click', (ev) => {
        ev.preventDefault();
        const current = resolveKey();
        if (current) openWiki(current, btn);
      });
    }
    btn.hidden = false;
    btn.dataset.wikiKey = key;
    btn.textContent = T('wiki.entry');
    const label = T('wiki.entryAria').replace('{name}',entry.name);
    btn.setAttribute('aria-label', label);
    btn.title = label;
  }

  function refresh() {
    data = getData(getLang());
    aliases = buildAliases(data, getLang());
    const key = resolveKey();
    const options = {
      ...linkLabels(),
      onOpen: (k, btn) => openWiki(k, btn)
    };
    const analysis = document.getElementById('analysis');
    if (analysis) linkifyRoot(analysis, aliases, options);
    const profile = document.getElementById('profile');
    if (profile) linkifyRoot(profile, aliases, options);
    enhanceEmperor(key, aliases);
    updateEntryButton(key);
    if (dialog) {
      renderArticle(activeKey || key, {scrollTop: scroller.scrollTop});
      if (!dialog.open) activeKey = null;
    }
  }

  return {refresh};
}
