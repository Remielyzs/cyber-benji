const MAX_FILE_BYTES = 250000;
const SCHEMA = 'cyber-benji/private-volume';
const VERSION = 1;
const AXIS_NAMES = ['ming', 'cong', 'zhi', 'qin'];
const OPTIONAL_TEXT_FIELDS = ['honor', 'architecture', 'history', 'boundary'];
const LEGACY_KEY_ALIASES = { mingtaizong: 'zhaotaizong', taizu: 'xiangtaizu' };
const PUBLIC_FIELDS = [
  'alias', 'profile', 'quote', 'tags', 'rar', 'rarity', 'tone',
  'name', 'title', 'emperor', 'share', 'public', 'court', 'stills', 'models'
];

const STYLES = `
.cb-import{display:inline-flex;align-items:center;justify-content:center;flex-wrap:wrap;gap:6px;position:relative;left:auto;top:auto;width:max-content;max-width:min(92%,270px);margin:0 auto;padding:4px 7px;border:1px solid #e9c5885c;border-radius:999px;background:#0c0a1fb8;color:#f6e8ce;font:12px/1.35 system-ui,sans-serif;text-align:center;box-sizing:border-box;z-index:1}
.cb-import *{box-sizing:border-box}
.cb-import .cb-import-btn{display:inline-flex;align-items:center;min-height:26px;margin:0;padding:3px 10px;border:1px solid #e9c5888c;border-radius:999px;background:#17132ee6;color:#ffe2a9;font:600 12px/1.3 system-ui,sans-serif;letter-spacing:.02em;white-space:nowrap;cursor:pointer}
.cb-import .cb-import-btn:hover{border-color:#ffe2a9;color:#fff4d8}
.cb-import .cb-import-btn:focus-visible{outline:2px solid #b4ebff;outline-offset:2px}
.cb-import .cb-import-status{font-size:11px;line-height:1.3;color:#cfc6e2;overflow-wrap:anywhere}
.cb-import .cb-import-status[data-tone="ready"]{color:#a8e3b8}
.cb-import .cb-import-status[data-tone="error"]{color:#ffc48a}
.cb-import .cb-import-input{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0 0 0 0);clip-path:inset(50%);white-space:nowrap;border:0;opacity:0;pointer-events:none}
`;

function hasOwn(value, key) {
  return Object.prototype.hasOwnProperty.call(value, key);
}

function isRecord(value) {
  return typeof value === 'object' && value !== null && !Array.isArray(value);
}

function validateVolume(raw, allowedKeys, T) {
  const invalid = code => Object.assign(new Error(T(code)), {code});
  if (!isRecord(raw)) throw invalid('import.errNotObject');
  if (hasOwn(raw, 'schema') && raw.schema !== SCHEMA) throw invalid('import.errVersion');
  if (hasOwn(raw, 'version') && raw.version !== VERSION) throw invalid('import.errVersion');
  for (const field of PUBLIC_FIELDS) {
    if (hasOwn(raw, field)) throw invalid('import.errPublicField');
  }
  if (hasOwn(raw, '__proto__') || hasOwn(raw, 'constructor') || hasOwn(raw, 'prototype')) {
    throw invalid('import.errUnknownField');
  }
  if (typeof raw.key !== 'string' || !raw.key) throw invalid('import.errMissingKey');
  let key = raw.key;
  if (!allowedKeys.has(key)) {
    const alias = LEGACY_KEY_ALIASES[key];
    if (alias && allowedKeys.has(alias)) key = alias;
    else throw invalid('import.errKeyMismatch');
  }
  if (typeof raw.desc !== 'string' || !raw.desc.trim()) throw invalid('import.errMissingDesc');

  const clean = { key, desc: raw.desc };
  if (hasOwn(raw, 'schema')) clean.schema = SCHEMA;
  if (hasOwn(raw, 'version')) clean.version = VERSION;
  for (const field of OPTIONAL_TEXT_FIELDS) {
    if (!hasOwn(raw, field)) continue;
    if (typeof raw[field] !== 'string') throw invalid('import.errBadField');
    clean[field] = raw[field];
  }
  if (hasOwn(raw, 'variant')) {
    if (raw.variant !== 'delegate') throw invalid('import.errBadVariant');
    clean.variant = 'delegate';
  }
  if (!isRecord(raw.axis_notes)) throw invalid('import.errMissingAxis');
  const notes = {};
  for (const axis of AXIS_NAMES) {
    if (!hasOwn(raw.axis_notes, axis)) continue;
    const record = raw.axis_notes[axis];
    if (!isRecord(record)) throw invalid('import.errBadAxis');
    const item = {};
    for (const field of ['quote', 'note']) {
      if (!hasOwn(record, field)) continue;
      if (typeof record[field] !== 'string') throw invalid('import.errBadAxis');
      item[field] = record[field];
    }
    notes[axis] = item;
  }
  clean.axis_notes = notes;
  return clean;
}

function readText(file, view, T) {
  if (typeof file.text === 'function') return file.text();
  const Reader = view && view.FileReader;
  if (typeof Reader !== 'function') return Promise.reject(new Error(T('misc.importReadFail')));
  return new Promise((resolve, reject) => {
    const reader = new Reader();
    reader.onload = () => resolve(String(reader.result == null ? '' : reader.result));
    reader.onerror = () => reject(new Error(T('misc.importReadFail')));
    reader.readAsText(file);
  });
}

export function mountImport({ root, keys, onImport, getLang = () => 'zh' } = {}) {
  const T = key => window.ui?.[getLang()]?.[key] ?? window.ui?.zh?.[key] ?? key;
  if (!root || typeof root.appendChild !== 'function') throw new TypeError(T('misc.importNoRoot'));
  if (!Array.isArray(keys) || keys.some(key => typeof key !== 'string')) throw new TypeError(T('misc.importBadKeys'));
  if (typeof onImport !== 'function') throw new TypeError(T('misc.importBadCallback'));

  const doc = root.ownerDocument || document;
  const allowedKeys = new Set(keys);
  let request = 0;

  const style = doc.createElement('style');
  style.textContent = STYLES;

  const wrap = doc.createElement('div');
  wrap.className = 'cb-import';

  const button = doc.createElement('button');
  button.type = 'button';
  button.className = 'cb-import-btn';
  let buttonKey = 'import.choose';

  const input = doc.createElement('input');
  input.type = 'file';
  input.className = 'cb-import-input';
  input.accept = '.json,application/json';
  input.tabIndex = -1;
  input.setAttribute('aria-hidden', 'true');

  const status = doc.createElement('span');
  status.className = 'cb-import-status';
  status.setAttribute('role', 'status');
  status.setAttribute('aria-live', 'polite');
  let statusKey = 'import.localOnly';

  wrap.refresh = () => {
    button.textContent = T(buttonKey);
    button.setAttribute('aria-label', T('import.chooseAria'));
    status.textContent = T(statusKey);
  };
  wrap.refresh();

  wrap.append(button, input, status);

  const swallow = event => event.stopPropagation();
  for (const type of ['click', 'dblclick', 'pointerdown', 'mousedown', 'touchstart']) {
    wrap.addEventListener(type, swallow, type === 'touchstart' ? { passive: true } : undefined);
  }
  wrap.addEventListener('keydown', swallow);
  wrap.addEventListener('keyup', swallow);

  function update(messageKey, state) {
    statusKey = messageKey;
    status.dataset.tone = state;
    wrap.dataset.state = state;
    wrap.refresh();
  }

  function fail(messageKey) {
    buttonKey = 'import.rechoose';
    update(messageKey || 'import.failed', 'error');
  }

  async function handleFile(file, token) {
    if (typeof file.size === 'number' && file.size > MAX_FILE_BYTES) {
      fail('import.tooBig');
      return;
    }
    if (typeof file.size === 'number' && file.size === 0) {
      fail('import.empty');
      return;
    }
    let text;
    try {
      text = await readText(file, doc.defaultView, T);
    } catch {
      if (token === request) fail('import.unreadable');
      return;
    }
    if (token !== request) return;
    let parsed;
    try {
      parsed = JSON.parse(text.replace(/^\uFEFF/, ''));
    } catch {
      fail('import.badJson');
      return;
    }
    let clean;
    try {
      clean = validateVolume(parsed, allowedKeys, T);
    } catch (error) {
      fail(error?.code);
      return;
    }
    if (token !== request) return;
    try {
      onImport(clean);
    } catch {
      fail('import.failedLoad');
      return;
    }
    if (token !== request) return;
    buttonKey = 'import.replace';
    update('import.ready', 'ready');
  }

  button.addEventListener('click', event => {
    event.preventDefault();
    event.stopPropagation();
    input.value = '';
    input.click();
  });

  input.addEventListener('change', event => {
    event.stopPropagation();
    const file = input.files && input.files[0];
    input.value = '';
    if (!file) return;
    const token = ++request;
    update('import.pending', 'pending');
    handleFile(file, token);
  });

  root.appendChild(style);
  root.appendChild(wrap);
  return wrap;
}
