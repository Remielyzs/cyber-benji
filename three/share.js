/* 赛博本纪 · 3D 公共卡分享图模块
 * 仅读取 window.court / window.courtEn、window.stills 与 window.ui，不读取个人卷或页面 DOM 内容。
 */

const STYLE_ID = 'cbs-share-style';
const CARD_W = 1200;
const SERIF = '"STKaiti","KaiTi","Kaiti SC","Songti SC","SimSun",serif';
const SANS = '"Microsoft YaHei","PingFang SC","Hiragino Sans GB","Noto Sans CJK SC","Songti SC",system-ui,sans-serif';
const EN_SERIF = '"Georgia","Times New Roman","STKaiti","KaiTi",serif';
const EN_SANS = '"Segoe UI","Helvetica Neue",Arial,"Microsoft YaHei",system-ui,sans-serif';

function fontFor(lang) {
  return lang === 'en' ? { serif: EN_SERIF, sans: EN_SANS } : { serif: SERIF, sans: SANS };
}

function readLang(getLang) {
  let v = '';
  try { v = typeof getLang === 'function' ? getLang() : ''; } catch (e) { v = ''; }
  return String(v == null ? '' : v).toLowerCase().slice(0, 2) === 'en' ? 'en' : 'zh';
}

function uiText(lang, key, vars) {
  const ui = window.ui;
  let s = null;
  if (ui && typeof ui === 'object') {
    const pack = ui[lang];
    if (pack && typeof pack === 'object' && typeof pack[key] === 'string') s = pack[key];
    else {
      const zhPack = ui.zh;
      if (zhPack && typeof zhPack === 'object' && typeof zhPack[key] === 'string') s = zhPack[key];
    }
  }
  if (s == null) return String(key);
  if (vars) s = s.replace(/\{(\w+)\}/g, (m, name) => (Object.prototype.hasOwnProperty.call(vars, name) ? String(vars[name]) : m));
  return s;
}

function errorMessage(lang, code) {
  const key = code === 'noArt' ? 'share.errNoArt' : code === 'noCard' ? 'share.errNoCard' : 'share.errGeneric';
  return uiText(lang, key);
}

const CSS = `
.cbs-root{display:flex;flex-direction:column;align-items:center;gap:8px;margin-top:16px}
.cbs-btn{appearance:none;-webkit-appearance:none;width:auto;display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:44px;padding:0 22px;border:1px solid #c9a672;border-radius:999px;background:linear-gradient(180deg,#211a3d,#120f27);color:#ffe1a9;font:600 15px/1.2 ${SANS};letter-spacing:.08em;cursor:pointer;transition:border-color .18s,color .18s,transform .18s,background .18s}
.cbs-btn:hover{border-color:#f1d39b;color:#fff0cf;background:linear-gradient(180deg,#2a214b,#17122f)}
.cbs-btn:active{transform:translateY(1px)}
.cbs-btn:focus-visible{outline:2px solid #b4ebff;outline-offset:3px}
.cbs-btn[disabled]{opacity:.6;cursor:progress;transform:none}
.cbs-msg{margin:0;color:#ffce97;font:14px/1.5 ${SANS};text-align:center;max-width:420px;overflow-wrap:anywhere}
.cbs-msg:empty{display:none}
body.cbs-modal-open{overflow:hidden}
.cbs-modal{position:fixed;inset:0;z-index:1000;display:flex;align-items:center;justify-content:center;padding:16px;box-sizing:border-box;background:rgba(5,4,16,.84);-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px);overscroll-behavior:contain}
.cbs-modal[hidden]{display:none!important}
.cbs-dialog{box-sizing:border-box;width:min(94vw,540px);max-height:94dvh;display:flex;flex-direction:column;gap:11px;padding:18px 18px 16px;border:1px solid #c49b62;border-radius:20px;background:radial-gradient(ellipse at 50% 0%,rgba(139,175,255,.15),transparent 56%),linear-gradient(180deg,#191633,#0b0a1c);box-shadow:0 24px 64px rgba(4,3,13,.85),inset 0 0 0 1px rgba(164,138,87,.37);color:#f6e8ce;font:15px/1.5 ${SANS};outline:none}
.cbs-dialog:focus{outline:none}
.cbs-head{display:flex;align-items:flex-start;justify-content:space-between;gap:12px;flex:0 0 auto}
.cbs-headtext{min-width:0}
.cbs-kicker{margin:0;color:#e9c588;font:13px/1.4 ${SERIF};letter-spacing:.2em}
.cbs-title{margin:3px 0 0;color:#fff0cf;font:700 20px/1.35 ${SERIF};letter-spacing:.06em;overflow-wrap:anywhere}
.cbs-x{flex:0 0 auto;width:42px;min-height:42px;height:42px;padding:0;border-radius:50%;border:1px solid #a98a5b;background:rgba(19,15,39,.82);color:#ffe1a9;font:22px/1 ${SANS};display:grid;place-items:center;cursor:pointer}
.cbs-x:hover{border-color:#f1d39b;color:#fff0cf}
.cbs-x:focus-visible{outline:2px solid #b4ebff;outline-offset:3px}
.cbs-stage{flex:1 1 auto;min-height:0;overflow:auto;display:flex;align-items:center;justify-content:center;padding:10px 12px;border:1px solid rgba(164,138,87,.37);border-radius:12px;background:radial-gradient(ellipse at 50% 25%,#1d1a38,#0a0818 72%);overscroll-behavior:contain}
.cbs-stage:focus-visible{outline:2px solid #b4ebff;outline-offset:2px}
.cbs-img{display:block;width:100%;max-width:400px;height:auto;margin:auto;border-radius:4px;box-shadow:0 10px 30px rgba(2,1,10,.6);-webkit-touch-callout:default;user-select:none}
.cbs-hint{margin:0;color:#cdbfae;font:13px/1.5 ${SANS};text-align:center;flex:0 0 auto}
.cbs-actions{display:flex;gap:10px;justify-content:center;flex-wrap:wrap;flex:0 0 auto}
.cbs-save,.cbs-close2{box-sizing:border-box;min-height:44px;padding:0 22px;border-radius:999px;display:inline-flex;align-items:center;justify-content:center;font:700 15px/1.2 ${SANS};letter-spacing:.06em;text-decoration:none;cursor:pointer;transition:border-color .18s,color .18s,background .18s,transform .18s}
.cbs-save{border:1px solid #ffe6b0;background:linear-gradient(180deg,#f7dca4,#d8ac68);color:#21122f}
.cbs-save:hover{background:linear-gradient(180deg,#ffebbf,#e2b875);color:#1b0f26}
.cbs-save:active,.cbs-close2:active{transform:translateY(1px)}
.cbs-save:focus-visible,.cbs-close2:focus-visible{outline:2px solid #b4ebff;outline-offset:3px}
.cbs-close2{border:1px solid #a98a5b;background:rgba(19,15,39,.82);color:#ffe1a9}
.cbs-close2:hover{border-color:#f1d39b;color:#fff0cf}
.cbs-status{margin:0;color:#ffce97;font:13px/1.45 ${SANS};text-align:center;flex:0 0 auto}
.cbs-status:empty{display:none}
@media (max-width:420px){
  .cbs-modal{padding:10px}
  .cbs-dialog{padding:14px 13px 13px;gap:9px;width:min(96vw,540px)}
  .cbs-title{font-size:18px}
  .cbs-save,.cbs-close2{flex:1 1 120px;padding:0 14px}
  .cbs-img{max-width:340px}
}
@media (prefers-reduced-motion:reduce){
  .cbs-btn,.cbs-save,.cbs-close2{transition:none}
}
`;

function injectStyle() {
  if (document.getElementById(STYLE_ID)) return;
  const style = document.createElement('style');
  style.id = STYLE_ID;
  style.textContent = CSS;
  (document.head || document.documentElement).append(style);
}

function makeEl(tag, cls, text) {
  const el = document.createElement(tag);
  if (cls) el.className = cls;
  if (text != null) el.textContent = text;
  return el;
}

function parseHex(hex) {
  let s = String(hex == null ? '' : hex).trim().replace(/^#/, '');
  if (/^[0-9a-f]{3}$/i.test(s)) s = s.split('').map(c => c + c).join('');
  if (!/^[0-9a-f]{6}$/i.test(s)) return [137, 195, 250];
  return [parseInt(s.slice(0, 2), 16), parseInt(s.slice(2, 4), 16), parseInt(s.slice(4, 6), 16)];
}

function rgba(c, a) {
  return 'rgba(' + c[0] + ',' + c[1] + ',' + c[2] + ',' + (a == null ? 1 : a) + ')';
}

function mix(a, b, t) {
  return [
    Math.round(a[0] + (b[0] - a[0]) * t),
    Math.round(a[1] + (b[1] - a[1]) * t),
    Math.round(a[2] + (b[2] - a[2]) * t)
  ];
}

function hashKey(s) {
  let h = 2166136261 >>> 0;
  const str = String(s || '');
  for (let i = 0; i < str.length; i++) {
    h ^= str.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return h >>> 0;
}

function makeRng(seed) {
  let a = seed >>> 0;
  return function () {
    a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function setFont(ctx, weight, size, family) {
  ctx.font = String(weight) + ' ' + size + 'px ' + family;
}

function wrapText(ctx, text, weight, size, family, maxWidth, lang) {
  const lines = [];
  const paragraphs = String(text == null ? '' : text).replace(/\r\n?/g, '\n').split('\n');
  setFont(ctx, weight, size, family);
  for (const para of paragraphs) {
    if (para === '') {
      lines.push('');
      continue;
    }
    if (lang === 'en') {
      const words = para.split(/\s+/).filter(Boolean);
      let line = '';
      for (const word of words) {
        const test = line ? line + ' ' + word : word;
        if (ctx.measureText(test).width <= maxWidth) {
          line = test;
          continue;
        }
        if (line) {
          lines.push(line);
          line = '';
        }
        if (ctx.measureText(word).width > maxWidth) {
          let chunk = '';
          for (const ch of Array.from(word)) {
            if (chunk && ctx.measureText(chunk + ch).width > maxWidth) {
              lines.push(chunk);
              chunk = ch;
            } else {
              chunk += ch;
            }
          }
          line = chunk;
        } else {
          line = word;
        }
      }
      if (line) lines.push(line);
      continue;
    }
    const chars = Array.from(para);
    let line = '';
    for (const ch of chars) {
      const test = line + ch;
      if (line !== '' && ctx.measureText(test).width > maxWidth) {
        lines.push(line);
        line = ch;
      } else {
        line = test;
      }
    }
    if (line !== '') lines.push(line);
  }
  if (!lines.length) lines.push('');
  return lines;
}

function fitLine(ctx, text, weight, maxSize, minSize, family, maxWidth) {
  const str = String(text == null ? '' : text);
  let size = maxSize;
  setFont(ctx, weight, size, family);
  let width = ctx.measureText(str).width;
  if (width > maxWidth && width > 0) {
    size = Math.max(minSize, Math.floor(maxSize * maxWidth / width));
    setFont(ctx, weight, size, family);
    width = ctx.measureText(str).width;
  }
  let scale = 1;
  if (width > maxWidth && width > 0) scale = maxWidth / width;
  return { text: str, weight, size, family, width, scale, lh: Math.ceil(size * 1.16) };
}

function fitAliasLines(ctx, text, family) {
  const str = String(text == null ? '' : text);
  if (!str.trim()) return [fitLine(ctx, str, '700', 56, 26, family, 960)];
  let lines = [str];
  let size = 56;
  for (; size >= 32; size -= 2) {
    lines = wrapText(ctx, str, '700', size, family, 960, 'en');
    if (lines.length <= 2) break;
  }
  if (size < 32) size = 32;
  lines = wrapText(ctx, str, '700', size, family, 960, 'en');
  if (lines.length > 2) return [fitLine(ctx, str, '700', 56, 26, family, 960)];
  return lines.map(line => fitLine(ctx, line, '700', size, 26, family, 960));
}

function loadImage(src, lang) {
  return new Promise((resolve, reject) => {
    const img = new Image();
    img.decoding = 'async';
    img.onload = () => resolve(img);
    img.onerror = () => {
      const err = new Error('share image unavailable');
      err.shareError = 'noArt';
      err.userMessage = uiText(lang === 'en' ? 'en' : 'zh', 'share.errNoArt');
      reject(err);
    };
    img.src = src;
  });
}

function roundRectPath(ctx, x, y, w, h, r) {
  const radius = Math.max(0, Math.min(r, w / 2, h / 2));
  ctx.beginPath();
  ctx.moveTo(x + radius, y);
  ctx.lineTo(x + w - radius, y);
  ctx.quadraticCurveTo(x + w, y, x + w, y + radius);
  ctx.lineTo(x + w, y + h - radius);
  ctx.quadraticCurveTo(x + w, y + h, x + w - radius, y + h);
  ctx.lineTo(x + radius, y + h);
  ctx.quadraticCurveTo(x, y + h, x, y + h - radius);
  ctx.lineTo(x, y + radius);
  ctx.quadraticCurveTo(x, y, x + radius, y);
  ctx.closePath();
}

function drawStar4(ctx, x, y, outer, color) {
  const inner = outer * 0.28;
  ctx.save();
  ctx.fillStyle = color;
  ctx.beginPath();
  for (let i = 0; i < 8; i++) {
    const r = i % 2 === 0 ? outer : inner;
    const a = -Math.PI / 2 + i * Math.PI / 4;
    const px = x + Math.cos(a) * r;
    const py = y + Math.sin(a) * r;
    if (i === 0) ctx.moveTo(px, py);
    else ctx.lineTo(px, py);
  }
  ctx.closePath();
  ctx.fill();
  ctx.restore();
}

function drawSpaced(ctx, text, cx, cy, weight, size, family, color, spacing, maxWidth) {
  const chars = Array.from(String(text));
  ctx.save();
  setFont(ctx, weight, size, family);
  let widths = chars.map(c => ctx.measureText(c).width);
  let total = widths.reduce((a, b) => a + b, 0) + spacing * Math.max(0, chars.length - 1);
  let sz = size;
  let sp = spacing;
  if (maxWidth && total > maxWidth && total > 0) {
    const k = maxWidth / total;
    sz = Math.max(16, Math.floor(size * k));
    sp = Math.max(1, spacing * k);
    setFont(ctx, weight, sz, family);
    widths = chars.map(c => ctx.measureText(c).width);
    total = widths.reduce((a, b) => a + b, 0) + sp * Math.max(0, chars.length - 1);
  }
  ctx.fillStyle = color;
  ctx.textAlign = 'left';
  ctx.textBaseline = 'middle';
  let x = cx - total / 2;
  for (let i = 0; i < chars.length; i++) {
    ctx.fillText(chars[i], x, cy);
    x += widths[i] + sp;
  }
  ctx.restore();
}

function drawCenteredFit(ctx, text, cx, cy, weight, size, family, color, maxWidth, minSize) {
  const str = String(text == null ? '' : text);
  let sz = size;
  setFont(ctx, weight, sz, family);
  let w = ctx.measureText(str).width;
  if (maxWidth && w > maxWidth && w > 0) {
    sz = Math.max(minSize || 14, Math.floor(size * maxWidth / w));
    setFont(ctx, weight, sz, family);
    w = ctx.measureText(str).width;
  }
  let scale = 1;
  if (maxWidth && w > maxWidth && w > 0) scale = maxWidth / w;
  ctx.save();
  ctx.fillStyle = color;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  if (scale !== 1) {
    ctx.translate(cx, cy);
    ctx.scale(scale, 1);
    ctx.fillText(str, 0, 0);
  } else {
    ctx.fillText(str, cx, cy);
  }
  ctx.restore();
  return w * scale;
}

function drawFittedLine(ctx, item, cx, cy, fill, shadow) {
  if (!item || !item.text) return;
  ctx.save();
  setFont(ctx, item.weight, item.size, item.family);
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  if (shadow) {
    ctx.shadowColor = shadow;
    ctx.shadowBlur = 18;
    ctx.shadowOffsetY = 5;
  }
  ctx.fillStyle = fill;
  if (item.scale !== 1) {
    ctx.translate(cx, cy);
    ctx.scale(item.scale, 1);
    ctx.fillText(item.text, 0, 0);
  } else {
    ctx.fillText(item.text, cx, cy);
  }
  ctx.restore();
}

function drawSectionLabel(ctx, text, x, cy, size, family) {
  ctx.save();
  ctx.fillStyle = '#e9c588';
  ctx.beginPath();
  ctx.moveTo(x + 7, cy - 7);
  ctx.lineTo(x + 14, cy);
  ctx.lineTo(x + 7, cy + 7);
  ctx.lineTo(x, cy);
  ctx.closePath();
  ctx.fill();
  ctx.textAlign = 'left';
  ctx.textBaseline = 'middle';
  setFont(ctx, '600', size || 21, family || SERIF);
  ctx.fillText(text, x + 24, cy);
  ctx.restore();
}

function layoutCard(model, measureCtx, lang, scaleIn) {
  const en = lang === 'en';
  const s = en ? (scaleIn == null ? 1 : scaleIn) : 1;
  const fonts = fontFor(lang);
  const serif = fonts.serif;
  const sans = fonts.sans;
  const blocks = { scale: s };
  const cx = CARD_W / 2;
  let y = 892;
  const rs = n => Math.round(n * s);

  blocks.ornamentY = 868;
  blocks.labelFontSize = Math.max(16, rs(21));
  blocks.title1 = fitLine(measureCtx, model.name, '700', 86, 36, serif, 940);
  blocks.title1.y = y;
  blocks.title1.cy = y + blocks.title1.lh / 2;
  y += blocks.title1.lh;

  if (en) {
    const lines = fitAliasLines(measureCtx, model.alias, serif);
    const lh = lines[0].lh;
    blocks.title2 = { lines, y, lh, cy: y + lh / 2 };
    for (let i = 0; i < lines.length; i++) lines[i].cy = y + i * lh + lh / 2;
    y += lines.length * lh + 4;
  } else {
    blocks.title2 = fitLine(measureCtx, model.alias, '700', 56, 26, serif, 960);
    blocks.title2.y = y;
    blocks.title2.cy = y + blocks.title2.lh / 2;
    y += blocks.title2.lh + 4;
  }

  if (model.honor) {
    const hSize = en ? Math.max(21, rs(31)) : 31;
    const hLh = en ? Math.max(30, rs(47)) : 47;
    const lines = wrapText(measureCtx, model.honor, '500', hSize, serif, 900, lang);
    blocks.honor = { y, lh: hLh, lines, size: hSize };
    y += lines.length * hLh;
  }

  y += rs(16);
  blocks.dividerY = y + rs(13);
  y += rs(28);

  if (model.profile) {
    const labelH = en ? Math.max(26, rs(32)) : 32;
    blocks.profileLabel = { y, lh: labelH };
    y += en ? labelH + 2 : 34;
    const pSize = en ? Math.max(22, rs(32)) : 32;
    const pLh = en ? Math.max(34, rs(56)) : 56;
    const lines = wrapText(measureCtx, model.profile, '400', pSize, sans, 940, lang);
    blocks.profile = { y, lh: pLh, lines, x: 130, width: 940, size: pSize };
    y += lines.length * pLh;
  }

  if (model.quote) {
    y += rs(22);
    const boxX = 130;
    const boxW = 940;
    const padX = 28;
    const padY = en ? Math.max(14, rs(22)) : 22;
    const labelH = en ? Math.max(24, rs(28)) : 28;
    const gap = 4;
    const qSize = en ? Math.max(27, rs(38)) : 38;
    const lh = en ? Math.max(38, rs(58)) : 58;
    const lines = wrapText(measureCtx, model.quote, '500', qSize, serif, boxW - padX * 2 - 4, lang);
    const boxH = padY + labelH + gap + lines.length * lh + padY;
    blocks.quote = {
      boxX, boxY: y, boxW, boxH, padX, padY, labelH, labelY: y + padY,
      lines, lh, linesY: y + padY + labelH + gap, textX: boxX + padX, size: qSize
    };
    y += boxH;
  }

  if (model.tags.length) {
    y += rs(24);
    const labelH = en ? Math.max(24, rs(28)) : 28;
    blocks.tagsLabel = { y, lh: labelH };
    y += labelH + (en ? Math.max(4, rs(8)) : 8);
    const tagFont = en ? Math.max(18, rs(24)) : 24;
    const padX = en ? Math.max(12, rs(18)) : 18;
    const chipH = en ? Math.max(34, rs(46)) : 46;
    const gap = en ? Math.max(8, rs(12)) : 12;
    const rowGap = en ? Math.max(6, rs(10)) : 10;
    const maxRow = 940;
    const rows = [];
    let row = [];
    let rowW = 0;
    for (const tag of model.tags) {
      setFont(measureCtx, '600', tagFont, sans);
      let tw = measureCtx.measureText(tag).width;
      let fs = tagFont;
      let scale = 1;
      let chipW = tw + padX * 2;
      if (chipW > maxRow) {
        const maxTextW = maxRow - padX * 2;
        fs = Math.max(12, Math.floor(tagFont * maxTextW / Math.max(1, tw)));
        setFont(measureCtx, '600', fs, sans);
        tw = measureCtx.measureText(tag).width;
        if (tw > maxTextW) scale = maxTextW / tw;
        chipW = Math.min(maxRow, Math.ceil(tw * scale + padX * 2));
      }
      const item = { text: tag, fs, scale, chipW, textW: tw * scale };
      if (row.length && rowW + gap + chipW > maxRow) {
        rows.push({ items: row, width: rowW });
        row = [];
        rowW = 0;
      }
      if (row.length) rowW += gap;
      row.push(item);
      rowW += chipW;
    }
    if (row.length) rows.push({ items: row, width: rowW });
    blocks.tags = { y, rows, rowH: chipH, gap, rowGap, padX };
    y += rows.length * chipH + Math.max(0, rows.length - 1) * rowGap;
  }

  blocks.contentBottom = y;
  blocks.H = Math.max(Math.ceil(CARD_W * 1.5), Math.ceil(y + 44 + 34 + 64));
  blocks.footerY = blocks.H - 64;
  blocks.footerLineY = blocks.H - 104;
  return blocks;
}

function drawStars(ctx, H, key) {
  const rng = makeRng(hashKey(key) || 31);
  for (let i = 0; i < 230; i++) {
    const x = 68 + rng() * (CARD_W - 136);
    const y = 68 + rng() * (H - 136);
    const rs = [0.8, 1.1, 1.5, 2, 2.7];
    const r = rs[Math.floor(rng() * rs.length)];
    const alpha = 0.16 + rng() * 0.58;
    ctx.fillStyle = rng() < 0.24
      ? 'rgba(247,217,154,' + alpha.toFixed(2) + ')'
      : 'rgba(255,246,220,' + alpha.toFixed(2) + ')';
    ctx.beginPath();
    ctx.arc(x, y, r, 0, Math.PI * 2);
    ctx.fill();
  }
  for (let i = 0; i < 9; i++) {
    const x = 90 + rng() * (CARD_W - 180);
    const y = 90 + rng() * (H - 180);
    const size = 7 + rng() * 8;
    const alpha = 0.45 + rng() * 0.35;
    drawStar4(ctx, x, y, size, 'rgba(247,217,154,' + alpha.toFixed(2) + ')');
  }
}

function drawFrame(ctx, H) {
  ctx.save();
  ctx.strokeStyle = '#dbb677';
  ctx.lineWidth = 3;
  ctx.strokeRect(36, 36, CARD_W - 72, H - 72);
  ctx.globalAlpha = 0.52;
  ctx.lineWidth = 1.5;
  ctx.strokeRect(54, 54, CARD_W - 108, H - 108);
  ctx.globalAlpha = 1;

  const corner = (x, y, sx, sy) => {
    ctx.save();
    ctx.translate(x, y);
    ctx.scale(sx, sy);
    ctx.strokeStyle = '#dbb677';
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.moveTo(0, 168);
    ctx.lineTo(0, 0);
    ctx.lineTo(168, 0);
    ctx.stroke();
    ctx.globalAlpha = 0.55;
    ctx.lineWidth = 1.6;
    ctx.beginPath();
    ctx.moveTo(20, 140);
    ctx.lineTo(20, 20);
    ctx.lineTo(140, 20);
    ctx.stroke();
    ctx.globalAlpha = 1;
    drawStar4(ctx, 44, 44, 15, '#f7d391');
    ctx.restore();
  };
  corner(36, 36, 1, 1);
  corner(CARD_W - 36, 36, -1, 1);
  corner(36, H - 36, 1, -1);
  corner(CARD_W - 36, H - 36, -1, -1);
  ctx.restore();
}

function drawDial(ctx, cx, cy) {
  ctx.save();
  ctx.translate(cx, cy);
  ctx.strokeStyle = 'rgba(231,194,133,.55)';
  ctx.lineWidth = 2;
  for (const deg of [-32, 32]) {
    ctx.save();
    ctx.rotate(deg * Math.PI / 180);
    ctx.beginPath();
    ctx.ellipse(0, 0, 328, 132, 0, 0, Math.PI * 2);
    ctx.stroke();
    ctx.restore();
  }
  ctx.strokeStyle = 'rgba(231,194,133,.22)';
  ctx.lineWidth = 1.5;
  for (let i = 0; i < 16; i++) {
    ctx.save();
    ctx.rotate(i * Math.PI / 8);
    ctx.beginPath();
    ctx.moveTo(0, -304);
    ctx.quadraticCurveTo(28, -190, 0, -96);
    ctx.quadraticCurveTo(-28, -190, 0, -304);
    ctx.stroke();
    ctx.restore();
  }
  ctx.strokeStyle = 'rgba(231,194,133,.65)';
  ctx.lineWidth = 2;
  ctx.beginPath(); ctx.arc(0, 0, 322, 0, Math.PI * 2); ctx.stroke();
  ctx.strokeStyle = 'rgba(231,194,133,.38)';
  ctx.lineWidth = 1.5;
  ctx.beginPath(); ctx.arc(0, 0, 296, 0, Math.PI * 2); ctx.stroke();
  ctx.strokeStyle = 'rgba(231,194,133,.55)';
  for (let i = 0; i < 72; i++) {
    const a = i * 5 * Math.PI / 180;
    const r1 = 322;
    const r2 = i % 6 === 0 ? 340 : 330;
    ctx.beginPath();
    ctx.moveTo(Math.sin(a) * r1, -Math.cos(a) * r1);
    ctx.lineTo(Math.sin(a) * r2, -Math.cos(a) * r2);
    ctx.stroke();
  }
  drawStar4(ctx, 0, -334, 13, 'rgba(247,211,145,.85)');
  ctx.restore();
}

function drawCard(ctx, model, blocks, H, sourceImg, lang, tx) {
  const fonts = fontFor(lang);
  const serif = fonts.serif;
  const sans = fonts.sans;
  const s = blocks.scale || 1;
  const labelSize = blocks.labelFontSize || 21;
  ctx.save();
  ctx.clearRect(0, 0, CARD_W, H);
  ctx.fillStyle = '#090817';
  ctx.fillRect(0, 0, CARD_W, H);

  const glow = mix(model.tint, [98, 67, 136], 0.42);
  const bg = ctx.createRadialGradient(600, 512, 30, 600, 512, 880);
  bg.addColorStop(0, rgba(glow, 1));
  bg.addColorStop(0.30, '#2c2049');
  bg.addColorStop(0.54, '#12132d');
  bg.addColorStop(0.87, '#090817');
  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, CARD_W, H);

  const bottom = ctx.createLinearGradient(0, Math.max(0, H - 640), 0, H);
  bottom.addColorStop(0, 'rgba(9,8,23,0)');
  bottom.addColorStop(1, 'rgba(9,8,23,.62)');
  ctx.fillStyle = bottom;
  ctx.fillRect(0, 0, CARD_W, H);

  drawStars(ctx, H, model.key);
  drawFrame(ctx, H);
  drawDial(ctx, 600, 512);

  const charGlow = ctx.createRadialGradient(600, 530, 20, 600, 530, 360);
  charGlow.addColorStop(0, 'rgba(255,224,166,.18)');
  charGlow.addColorStop(1, 'rgba(255,224,166,0)');
  ctx.fillStyle = charGlow;
  ctx.beginPath();
  ctx.arc(600, 530, 360, 0, Math.PI * 2);
  ctx.fill();

  ctx.save();
  ctx.shadowColor = 'rgba(5,3,18,.64)';
  ctx.shadowBlur = 36;
  ctx.shadowOffsetY = 18;
  ctx.drawImage(sourceImg, 240, 150, 720, 720);
  ctx.restore();

  ctx.save();
  const padGlow = ctx.createRadialGradient(600, 806, 10, 600, 806, 250);
  padGlow.addColorStop(0, 'rgba(255,220,156,.18)');
  padGlow.addColorStop(1, 'rgba(255,220,156,0)');
  ctx.fillStyle = padGlow;
  ctx.beginPath();
  ctx.ellipse(600, 806, 250, 36, 0, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();

  drawSpaced(ctx, tx.brand, 600, 119, '700', 38, serif, '#f7d99a', lang === 'en' ? 10 : 14, 880);

  const sep = lang === 'en' ? '  ✦  ' : '\u3000✦\u3000';
  const subParts = [tx.sub];
  if (model.rarity) subParts.push(model.rarity);
  const sub = subParts.filter(Boolean).join(sep);
  ctx.save();
  let subSize = 22;
  setFont(ctx, '500', subSize, serif);
  let sw = ctx.measureText(sub).width;
  if (sw > 820 && sw > 0) {
    subSize = Math.max(15, Math.floor(22 * 820 / sw));
    setFont(ctx, '500', subSize, serif);
    sw = ctx.measureText(sub).width;
  }
  let subScale = 1;
  if (sw > 820 && sw > 0) subScale = 820 / sw;
  const swDrawn = sw * subScale;
  ctx.fillStyle = '#d7b98a';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  if (subScale !== 1) {
    ctx.translate(600, 165);
    ctx.scale(subScale, 1);
    ctx.fillText(sub, 0, 0);
  } else {
    ctx.fillText(sub, 600, 165);
  }
  const gap = 24;
  const leftEnd = Math.min(560, 600 - swDrawn / 2 - gap);
  const rightStart = Math.max(640, 600 + swDrawn / 2 + gap);
  ctx.strokeStyle = 'rgba(231,194,133,.34)';
  ctx.lineWidth = 1.5;
  if (leftEnd > 96) {
    ctx.beginPath(); ctx.moveTo(96, 165); ctx.lineTo(leftEnd, 165); ctx.stroke();
  }
  if (rightStart < CARD_W - 96) {
    ctx.beginPath(); ctx.moveTo(rightStart, 165); ctx.lineTo(CARD_W - 96, 165); ctx.stroke();
  }
  ctx.restore();

  ctx.save();
  ctx.strokeStyle = 'rgba(231,194,133,.55)';
  ctx.lineWidth = 1.5;
  ctx.beginPath(); ctx.moveTo(466, blocks.ornamentY); ctx.lineTo(566, blocks.ornamentY); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(634, blocks.ornamentY); ctx.lineTo(734, blocks.ornamentY); ctx.stroke();
  ctx.restore();
  drawStar4(ctx, 600, blocks.ornamentY, 13, '#f7d391');

  const titleGrad = ctx.createLinearGradient(0, blocks.title1.y, 0, blocks.title1.y + blocks.title1.lh);
  titleGrad.addColorStop(0, '#fff5d8');
  titleGrad.addColorStop(1, '#efc57e');
  drawFittedLine(ctx, blocks.title1, 600, blocks.title1.cy, titleGrad, 'rgba(5,3,18,.72)');
  if (blocks.title2.lines) {
    for (const line of blocks.title2.lines) {
      drawFittedLine(ctx, line, 600, line.cy, '#ffe0a3', 'rgba(5,3,18,.6)');
    }
  } else {
    drawFittedLine(ctx, blocks.title2, 600, blocks.title2.cy, '#ffe0a3', 'rgba(5,3,18,.6)');
  }

  if (blocks.honor) {
    ctx.save();
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    setFont(ctx, '500', blocks.honor.size || 31, serif);
    ctx.fillStyle = '#e9c588';
    for (let i = 0; i < blocks.honor.lines.length; i++) {
      const cy = blocks.honor.y + i * blocks.honor.lh + blocks.honor.lh / 2;
      ctx.fillText(blocks.honor.lines[i], 600, cy);
    }
    ctx.restore();
  }

  ctx.save();
  ctx.strokeStyle = 'rgba(231,194,133,.46)';
  ctx.lineWidth = 1.5;
  ctx.beginPath(); ctx.moveTo(420, blocks.dividerY); ctx.lineTo(570, blocks.dividerY); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(630, blocks.dividerY); ctx.lineTo(780, blocks.dividerY); ctx.stroke();
  ctx.restore();
  drawStar4(ctx, 600, blocks.dividerY, 10, 'rgba(247,211,145,.9)');

  if (blocks.profileLabel) {
    drawSectionLabel(ctx, tx.sProfile, 130, blocks.profileLabel.y + blocks.profileLabel.lh / 2, labelSize, serif);
  }
  if (blocks.profile) {
    ctx.save();
    ctx.textAlign = 'left';
    ctx.textBaseline = 'middle';
    setFont(ctx, '400', blocks.profile.size || 32, sans);
    ctx.fillStyle = '#ece5f4';
    for (let i = 0; i < blocks.profile.lines.length; i++) {
      const cy = blocks.profile.y + i * blocks.profile.lh + blocks.profile.lh / 2;
      ctx.fillText(blocks.profile.lines[i], blocks.profile.x, cy);
    }
    ctx.restore();
  }

  if (blocks.quote) {
    const q = blocks.quote;
    ctx.save();
    roundRectPath(ctx, q.boxX, q.boxY, q.boxW, q.boxH, 18);
    ctx.fillStyle = 'rgba(233,197,136,.065)';
    ctx.fill();
    ctx.strokeStyle = 'rgba(233,197,136,.30)';
    ctx.lineWidth = 1.5;
    ctx.stroke();

    ctx.save();
    roundRectPath(ctx, q.boxX + 1, q.boxY + 16, 4, q.boxH - 32, 2);
    ctx.fillStyle = 'rgba(233,197,136,.9)';
    ctx.fill();
    ctx.restore();

    drawSectionLabel(ctx, tx.sQuote, q.boxX + q.padX, q.labelY + q.labelH / 2, labelSize, serif);

    ctx.textAlign = 'left';
    ctx.textBaseline = 'middle';
    setFont(ctx, '500', q.size || 38, serif);
    ctx.fillStyle = '#ffe1a9';
    for (let i = 0; i < q.lines.length; i++) {
      const cy = q.linesY + i * q.lh + q.lh / 2;
      ctx.fillText(q.lines[i], q.textX, cy);
    }
    ctx.restore();
  }

  if (blocks.tags) {
    const t = blocks.tags;
    drawSectionLabel(ctx, tx.sTags, 130, blocks.tagsLabel.y + blocks.tagsLabel.lh / 2, labelSize, serif);
    for (let ri = 0; ri < t.rows.length; ri++) {
      const row = t.rows[ri];
      const rowY = t.y + ri * (t.rowH + t.rowGap);
      let x = (CARD_W - row.width) / 2;
      for (const item of row.items) {
        ctx.save();
        roundRectPath(ctx, x, rowY, item.chipW, t.rowH, 23);
        ctx.fillStyle = 'rgba(175,215,225,.08)';
        ctx.fill();
        ctx.strokeStyle = 'rgba(175,215,225,.45)';
        ctx.lineWidth = 1.5;
        ctx.stroke();

        setFont(ctx, '600', item.fs, sans);
        ctx.fillStyle = '#afd7e1';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        const tx = x + item.chipW / 2;
        const ty = rowY + t.rowH / 2;
        if (item.scale !== 1) {
          ctx.translate(tx, ty);
          ctx.scale(item.scale, 1);
          ctx.fillText(item.text, 0, 0);
        } else {
          ctx.fillText(item.text, tx, ty);
        }
        ctx.restore();
        x += item.chipW + t.gap;
      }
    }
  }

  ctx.save();
  ctx.strokeStyle = 'rgba(231,194,133,.38)';
  ctx.lineWidth = 1.5;
  ctx.beginPath(); ctx.moveTo(440, blocks.footerLineY); ctx.lineTo(574, blocks.footerLineY); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(626, blocks.footerLineY); ctx.lineTo(760, blocks.footerLineY); ctx.stroke();
  ctx.restore();
  drawStar4(ctx, 600, blocks.footerLineY, 9, 'rgba(247,211,145,.8)');

  drawCenteredFit(ctx, tx.footer, 600, blocks.footerY, '500', 22, serif, '#cbb78e', 900, 15);

  ctx.restore();
}

function readPublicData(key, lang) {
  const L = lang === 'en' ? 'en' : 'zh';
  const primary = L === 'en' ? window.courtEn : window.court;
  let row = primary && Object.prototype.hasOwnProperty.call(primary, key) ? primary[key] : null;
  if (L === 'en' && (!Array.isArray(row) || row.length < 8)) {
    const zhCourt = window.court;
    row = zhCourt && Object.prototype.hasOwnProperty.call(zhCourt, key) ? zhCourt[key] : null;
  }
  if (!Array.isArray(row) || row.length < 8) {
    const err = new Error('public card data unavailable');
    err.shareError = 'noCard';
    err.userMessage = uiText(L, 'share.errNoCard');
    throw err;
  }
  const vals = row.slice(0, 8).map(v => (v == null ? '' : String(v)));
  const name = vals[0].trim();
  const alias = vals[1].trim();
  if (!name && !alias) {
    const err = new Error('public card title unavailable');
    err.shareError = 'noCard';
    err.userMessage = uiText(L, 'share.errNoCard');
    throw err;
  }
  const stills = window.stills;
  const still = stills && Object.prototype.hasOwnProperty.call(stills, key) ? stills[key] : '';
  if (typeof still !== 'string' || !/^data:image\//.test(still)) {
    const err = new Error('public card still unavailable');
    err.shareError = 'noArt';
    err.userMessage = uiText(L, 'share.errNoArt');
    throw err;
  }
  const tags = vals[7].split(/\s+/u).filter(Boolean).map(t => '#' + t.replace(/^#+/, '')).filter(t => t !== '#');
  return {
    key: String(key),
    lang: L,
    name,
    alias,
    rarity: vals[2].trim(),
    tint: parseHex(vals[3]),
    honor: vals[4].trim(),
    profile: vals[5].trim(),
    quote: vals[6].trim(),
    tags,
    still
  };
}

async function buildShareResult(key, lang) {
  const L = lang === 'en' ? 'en' : 'zh';
  const data = readPublicData(key, L);
  const source = await loadImage(data.still, L);
  const measureCtx = document.createElement('canvas').getContext('2d');
  if (!measureCtx) throw new Error('canvas unavailable');
  let blocks;
  if (L === 'en') {
    const fitLimit = Math.ceil(CARD_W * 1.5) - 142;
    blocks = layoutCard(data, measureCtx, L, 1);
    for (let i = 1; i <= 20; i++) {
      if (blocks.contentBottom <= fitLimit) break;
      const s = 1 - i * 0.02;
      blocks = layoutCard(data, measureCtx, L, s);
    }
  } else {
    blocks = layoutCard(data, measureCtx, L, 1);
  }
  const tx = {
    brand: uiText(L, 'share.canvasBrand'),
    sub: uiText(L, 'share.canvasSub'),
    footer: uiText(L, 'share.canvasFooter'),
    sProfile: uiText(L, 'share.sectionProfile'),
    sQuote: uiText(L, 'share.sectionQuote'),
    sTags: uiText(L, 'share.sectionTags')
  };
  const canvas = document.createElement('canvas');
  canvas.width = CARD_W;
  canvas.height = blocks.H;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('canvas unavailable');
  drawCard(ctx, data, blocks, blocks.H, source, L, tx);
  const dataUrl = canvas.toDataURL('image/png');
  return {
    key: data.key,
    lang: L,
    name: data.name,
    alias: data.alias,
    width: CARD_W,
    height: blocks.H,
    dataUrl
  };
}

function safeFilePart(s, fallback) {
  return String(s || '').replace(/[\\/:*?"<>|\r\n\t]+/g, '_').trim() || String(fallback || '');
}

export function mountShare({ root, getKey, getLang } = {}) {
  if (!root) {
    return { open() {}, close() {}, destroy() {}, refresh() {} };
  }
  injectStyle();

  if (typeof root.__cbsShareDestroy === 'function') {
    try { root.__cbsShareDestroy(); } catch (e) {}
  }

  let lang = readLang(getLang);
  root.classList.add('cbs-root');
  const button = makeEl('button', 'cbs-btn', uiText(lang, 'share.generate'));
  button.type = 'button';
  button.setAttribute('aria-haspopup', 'dialog');
  const msg = makeEl('p', 'cbs-msg', '');
  msg.setAttribute('role', 'status');
  msg.setAttribute('aria-live', 'polite');
  root.append(button, msg);

  const uid = 'cbs-' + Math.random().toString(36).slice(2, 9);
  const titleId = uid + '-title';

  const modal = makeEl('div', 'cbs-modal');
  modal.hidden = true;
  const dialog = makeEl('div', 'cbs-dialog');
  dialog.tabIndex = -1;
  dialog.setAttribute('role', 'dialog');
  dialog.setAttribute('aria-modal', 'true');
  dialog.setAttribute('aria-labelledby', titleId);

  const head = makeEl('div', 'cbs-head');
  const headText = makeEl('div', 'cbs-headtext');
  const kicker = makeEl('p', 'cbs-kicker', uiText(lang, 'share.preview'));
  const titleEl = makeEl('h2', 'cbs-title', uiText(lang, 'share.preview'));
  titleEl.id = titleId;
  headText.append(kicker, titleEl);
  const closeX = makeEl('button', 'cbs-x', '×');
  closeX.type = 'button';
  closeX.setAttribute('aria-label', uiText(lang, 'share.closeAria'));
  head.append(headText, closeX);

  const stage = makeEl('div', 'cbs-stage');
  stage.tabIndex = 0;
  stage.setAttribute('role', 'group');
  stage.setAttribute('aria-label', uiText(lang, 'share.stageAria'));
  const img = document.createElement('img');
  img.className = 'cbs-img';
  img.alt = '';
  img.decoding = 'async';
  img.draggable = false;
  stage.append(img);

  const hint = makeEl('p', 'cbs-hint', uiText(lang, 'share.hint'));

  const actions = makeEl('div', 'cbs-actions');
  const saveLink = document.createElement('a');
  saveLink.className = 'cbs-save';
  saveLink.textContent = uiText(lang, 'share.save');
  saveLink.setAttribute('download', uiText(lang, 'share.filename'));
  saveLink.href = '#';
  const closeBtn = makeEl('button', 'cbs-close2', uiText(lang, 'share.close'));
  closeBtn.type = 'button';
  actions.append(saveLink, closeBtn);

  const status = makeEl('p', 'cbs-status', '');
  status.setAttribute('role', 'status');
  status.setAttribute('aria-live', 'polite');

  dialog.append(head, stage, hint, actions, status);
  modal.append(dialog);
  (document.body || document.documentElement).append(modal);

  let isOpen = false;
  let busy = false;
  let lastFocus = null;
  let currentResult = null;
  let errorCode = '';
  let statusKey = '';
  let modalToken = 0;
  let destroyed = false;

  function modalTitle(result) {
    if (result.name && result.alias) return result.name + ' · ' + result.alias;
    return result.name || result.alias || uiText(result.lang || lang, 'brand');
  }

  function altFor(result, lg) {
    const altName = result.name && result.alias ? result.name + ' · ' + result.alias : (result.name || result.alias || uiText(lg, 'brand'));
    return uiText(lg, 'share.altSuffix', { name: altName });
  }

  function filenameFor(result, lg) {
    const prefix = uiText(lg, 'brand').replace(/\s+/g, '-');
    const fallback = uiText(lg, 'share.filenameStem');
    return prefix + '-' + safeFilePart(result.name, fallback) + '-' + safeFilePart(result.alias, fallback) + '.png';
  }

  function applyResult(result, lg) {
    titleEl.textContent = modalTitle(result);
    img.src = result.dataUrl;
    img.alt = altFor(result, lg);
    saveLink.href = result.dataUrl;
    saveLink.setAttribute('download', filenameFor(result, lg));
  }

  function applyStaticTexts(lg) {
    button.textContent = uiText(lg, busy ? 'share.generating' : 'share.generate');
    kicker.textContent = uiText(lg, 'share.preview');
    if (!isOpen || !currentResult) titleEl.textContent = uiText(lg, 'share.preview');
    closeX.setAttribute('aria-label', uiText(lg, 'share.closeAria'));
    stage.setAttribute('aria-label', uiText(lg, 'share.stageAria'));
    hint.textContent = uiText(lg, 'share.hint');
    saveLink.textContent = uiText(lg, 'share.save');
    closeBtn.textContent = uiText(lg, 'share.close');
    if (!isOpen || !currentResult) saveLink.setAttribute('download', uiText(lg, 'share.filename'));
    status.textContent = statusKey ? uiText(lg, 'share.' + statusKey) : '';
    msg.textContent = errorCode ? errorMessage(lg, errorCode) : '';
  }

  function focusables() {
    const nodes = dialog.querySelectorAll('button, a[href], [tabindex]:not([tabindex="-1"])');
    return Array.from(nodes).filter(el => {
      if (el.disabled) return false;
      if (el.getAttribute('aria-hidden') === 'true') return false;
      if (el === stage) return true;
      return !!(el.offsetWidth || el.offsetHeight || el.getClientRects().length);
    });
  }

  function onFocusIn(e) {
    if (!isOpen) return;
    if (dialog.contains(e.target)) return;
    closeX.focus();
  }

  function closeModal() {
    if (!isOpen) return;
    isOpen = false;
    modalToken++;
    modal.hidden = true;
    document.body.classList.remove('cbs-modal-open');
    document.removeEventListener('focusin', onFocusIn, true);
    img.removeAttribute('src');
    img.alt = '';
    saveLink.href = '#';
    saveLink.setAttribute('download', uiText(readLang(getLang), 'share.filename'));
    statusKey = '';
    status.textContent = '';
    currentResult = null;
    const target = lastFocus && lastFocus.isConnected ? lastFocus : button;
    lastFocus = null;
    if (target && typeof target.focus === 'function') {
      try { target.focus({ preventScroll: true }); } catch (e) { target.focus(); }
    }
  }

  function openModal(result, preserveFocus) {
    currentResult = result;
    if (!preserveFocus) {
      lastFocus = document.activeElement && document.activeElement !== document.body ? document.activeElement : button;
    }
    const rl = result.lang || lang;
    applyResult(result, rl);
    statusKey = '';
    status.textContent = '';
    modal.hidden = false;
    isOpen = true;
    document.body.classList.add('cbs-modal-open');
    document.addEventListener('focusin', onFocusIn, true);
    if (!preserveFocus) {
      try { closeX.focus({ preventScroll: true }); } catch (e) { closeX.focus(); }
    }
  }

  function onKeydown(e) {
    if (!isOpen) return;
    if (e.key === 'Escape') {
      e.preventDefault();
      e.stopPropagation();
      closeModal();
      return;
    }
    if (e.key === 'Tab') {
      e.stopPropagation();
      const list = focusables();
      if (!list.length) {
        e.preventDefault();
        dialog.focus();
        return;
      }
      const first = list[0];
      const last = list[list.length - 1];
      const active = document.activeElement;
      if (e.shiftKey) {
        if (active === first || active === dialog || !dialog.contains(active)) {
          e.preventDefault();
          last.focus();
        }
      } else {
        if (active === last || active === dialog || !dialog.contains(active)) {
          e.preventDefault();
          first.focus();
        }
      }
      return;
    }
    e.stopPropagation();
  }

  modal.addEventListener('keydown', onKeydown);
  modal.addEventListener('click', e => {
    if (e.target === modal) closeModal();
  });
  closeX.addEventListener('click', closeModal);
  closeBtn.addEventListener('click', closeModal);
  saveLink.addEventListener('click', e => {
    if (!saveLink.href || saveLink.getAttribute('href') === '#') {
      e.preventDefault();
      return;
    }
    statusKey = 'saving';
    status.textContent = uiText(readLang(getLang), 'share.' + statusKey);
  });

  async function handleGenerate() {
    if (busy || isOpen) return;
    lang = readLang(getLang);
    const genLang = lang;
    busy = true;
    errorCode = '';
    statusKey = '';
    button.disabled = true;
    button.setAttribute('aria-busy', 'true');
    applyStaticTexts(genLang);
    let failed = false;
    try {
      const key = typeof getKey === 'function' ? getKey() : '';
      let result = await buildShareResult(key, genLang);
      const nowLang = readLang(getLang);
      if (!destroyed && nowLang !== genLang) {
        lang = nowLang;
        result = await buildShareResult(key, nowLang);
      }
      if (destroyed) return;
      lang = result.lang || genLang;
      applyStaticTexts(lang);
      openModal(result, false);
    } catch (err) {
      if (destroyed) return;
      failed = true;
      lang = readLang(getLang);
      errorCode = err && err.shareError ? err.shareError : 'generic';
      applyStaticTexts(lang);
    } finally {
      busy = false;
      button.disabled = false;
      button.removeAttribute('aria-busy');
      if (!destroyed) button.textContent = uiText(readLang(getLang), 'share.generate');
      if (failed && !destroyed) {
        try { button.focus({ preventScroll: true }); } catch (e) {}
      }
    }
  }

  button.addEventListener('click', handleGenerate);

  async function rerenderIfOpen() {
    if (!isOpen || !currentResult) return;
    const token = ++modalToken;
    const key = currentResult.key;
    const lg = readLang(getLang);
    try {
      const result = await buildShareResult(key, lg);
      if (destroyed || token !== modalToken || !isOpen || !currentResult) return;
      openModal(result, true);
    } catch (e) {
      if (destroyed || token !== modalToken) return;
      closeModal();
    }
  }

  function refresh() {
    if (destroyed) return;
    lang = readLang(getLang);
    applyStaticTexts(lang);
    if (isOpen && currentResult) rerenderIfOpen();
  }

  function destroy() {
    destroyed = true;
    modalToken++;
    closeModal();
    button.removeEventListener('click', handleGenerate);
    modal.remove();
    if (msg.parentNode) msg.remove();
    if (button.parentNode) button.remove();
    root.classList.remove('cbs-root');
    if (root.__cbsShareDestroy === destroy) delete root.__cbsShareDestroy;
  }
  root.__cbsShareDestroy = destroy;

  return {
    open: handleGenerate,
    close: closeModal,
    destroy,
    refresh
  };
}
