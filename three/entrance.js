/* entrance.js — 点击开卷后的登场编排（只负责观看层，不碰按钮/交互）
   时序（秒，t=点击后）：
   0.00–0.46  真实牌背按角色主色高亮，斜向流光单次扫过（待机不扫）
   0.36–0.64  牌背翻转淡出隐藏
   0.30–0.94  短暗场（暗幕在 back 层压暗星幕，随后揭开）
   0.48–1.66  超大近景角色缩小入场 → 轻微回弹 → 小抖一下稳住（按道具性格分 7 种）
   1.66–2.10  收尾定格：pitch .178 / yaw 传入值 / scale 1 / pos.y 0 / band -8
   减少动态：只做主色高亮 + 0.46s 淡入，无扫光/暗场/弹跳/星屑
   WebGL 回退(still)：保留牌背扫光与暗场，模型不做 3D 动作，纯淡入 */

const TAU = Math.PI * 2;
const T_MODEL = 0.48, T_END = 2.1, T_REDUCED = 0.46;
const T_FLIP0 = 0.36, T_FLIP1 = 0.64;
const WHITE = [255, 255, 255], GOLD = [255, 226, 160];

const clamp = (n, a, b) => Math.max(a, Math.min(b, n));
const mix = (a, b, p) => a + (b - a) * p;
const smooth = x => { x = clamp(x, 0, 1); return x * x * (3 - 2 * x) };
const easeOut = x => 1 - Math.pow(1 - clamp(x, 0, 1), 3);
const EASE = { io: smooth, out: easeOut, in: x => { x = clamp(x, 0, 1); return x * x * x }, lin: x => clamp(x, 0, 1) };

function track(u, keys) {
  const f = keys[0];
  if (u <= f[0]) return f[1];
  for (let i = 1; i < keys.length; i++) {
    const k = keys[i];
    if (u <= k[0]) {
      const p = clamp((u - keys[i - 1][0]) / (k[0] - keys[i - 1][0]), 0, 1);
      return mix(keys[i - 1][1], k[1], (EASE[k[2]] || EASE.io)(p));
    }
  }
  return keys[keys.length - 1][1];
}

const parseHex = h => { const n = parseInt(String(h || '89c3fa').replace('#', ''), 16) || 0; return [(n >> 16) & 255, (n >> 8) & 255, n & 255] };
const rgba = (c, a) => `rgba(${c[0] | 0},${c[1] | 0},${c[2] | 0},${clamp(a, 0, 1).toFixed(3)})`;
const hexOf = c => '#' + c.map(v => clamp(Math.round(v), 0, 255).toString(16).padStart(2, '0')).join('');
const lighten = (c, p) => c.map(v => v + (255 - v) * p);
const mixRgb = (a, b, p) => a.map((v, i) => v + (b[i] - v) * p);

function hash(s) { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619) } return h >>> 0 }
function rng(seed) { let a = seed >>> 0; return () => { a = (a + 0x6D2B79F5) >>> 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296 } }

/* ── 七种道具性格入场 ──
   每个 profile 的轨道都以 u = t - T_MODEL（秒）计，末键即定格值。
   scale/pos/rotation 均以模型空间计（正交相机半高 2.45，模型半高约 1.9）。 */
const STYLES = {
  /* 冕 / 玺 / 山：自上方压下的威仪，落地一次低频回震，余波最小 */
  throne: {
    sweep: -1,
    scale: [[0, 1.22], [0.16, 1.22], [0.50, 0.944], [0.72, 1.014, 'out'], [0.90, 0.996], [1.06, 1]],
    x: [[0, 0], [1.06, 0]],
    y: [[0, 0.09], [0.16, 0.09], [0.50, -0.014], [0.72, 0.004], [0.90, 0], [1.06, 0]],
    spin: [[0, -0.36], [0.58, 0.025, 'out'], [0.86, 0]],
    roll: [[0, 0.016], [0.52, 0]],
    tilt: [[0, -0.045], [0.55, 0.012], [0.86, 0]],
    shake: { axis: 'y', amp: 0.014, freq: 9.5, decay: 7.5, at: 0.46 },
    band: [[0, 3.6], [1.20, -8, 'out']],
    ribbon: 0.85,
    streak: { deg: 68, at: 0.50, dur: 0.56, alpha: 0.30 },
    dust: { n: 10, ox: [-0.26, 0.26], oy: [-0.46, -0.22], vx: [-0.015, 0.015], vy: [0.05, 0.14], g: 0.08, k: 1.4, life: [0.7, 1.15], delay: [0.05, 0.30], size: [1.1, 2.6], sway: 0.012, wf: 5 }
  },
  /* 戈 / 盾：正面逼近后弹回，横向轻抖，扫光最快 */
  guard: {
    sweep: 1,
    scale: [[0, 1.19], [0.10, 1.19], [0.40, 0.928, 'out'], [0.58, 1.02, 'out'], [0.76, 0.995], [0.92, 1]],
    x: [[0, 0], [0.40, 0.012], [0.58, -0.006], [0.78, 0]],
    y: [[0, 0], [0.40, 0.006], [0.58, -0.004], [0.80, 0]],
    spin: [[0, 0.22], [0.42, 0]],
    roll: [[0, 0.032], [0.42, -0.012], [0.68, 0]],
    tilt: [[0, 0.03], [0.44, -0.01], [0.72, 0]],
    shake: { axis: 'x', amp: 0.015, freq: 13, decay: 9, at: 0.40 },
    band: [[0, 4.8], [0.86, -8, 'out']],
    ribbon: 0.95,
    streak: { deg: 112, at: 0.44, dur: 0.42, alpha: 0.32 },
    dust: { n: 12, mode: 'burst', ox: [0.10, 0.20], oy: [-0.18, 0.20], vx: [0.42, 0.72], vy: [-0.10, 0.10], g: 0.02, k: 2.4, life: [0.35, 0.60], delay: [0.02, 0.10], size: [1.2, 3.0] }
  },
  /* 镜 / 衡 / 鉴 / 灯 / 月：侧身旋入显形，环状星屑 */
  mirror: {
    sweep: 1,
    scale: [[0, 1.15], [0.12, 1.15], [0.46, 0.958], [0.64, 1.008], [0.82, 0.999], [0.96, 1]],
    x: [[0, 0], [0.96, 0]],
    y: [[0, 0], [0.46, 0.006], [0.64, -0.003], [0.86, 0]],
    spin: [[0, -1.85], [0.46, 0.10, 'out'], [0.72, -0.02], [0.92, 0]],
    roll: [[0, 0.06], [0.50, -0.008], [0.80, 0]],
    tilt: [[0, -0.02], [0.54, 0.01], [0.84, 0]],
    shake: { axis: 'rz', amp: 0.007, freq: 12, decay: 8.5, at: 0.44 },
    band: [[0, 4.2], [0.95, -8, 'out']],
    ribbon: 0.80,
    streak: { deg: 24, at: 0.46, dur: 0.58, alpha: 0.28 },
    dust: { n: 14, mode: 'ring', r0: [0.14, 0.20], spd: [0.34, 0.56], g: 0, k: 2.0, life: [0.45, 0.72], delay: [0.03, 0.14], size: [1.0, 2.4] }
  },
  /* 竹 / 笔 / 书 / 花：斜向飘入，笔锋轻倾后回正，斜向星屑拖尾 */
  brush: {
    sweep: -1,
    scale: [[0, 1.19], [0.10, 1.19], [0.48, 0.952], [0.66, 1.010], [0.84, 0.998], [1.00, 1]],
    x: [[0, -0.12], [0.48, 0.006], [0.68, -0.002], [0.86, 0]],
    y: [[0, 0.10], [0.48, -0.008], [0.68, 0.002], [0.86, 0]],
    spin: [[0, 0.50], [0.50, -0.04], [0.78, 0]],
    roll: [[0, 0.16], [0.44, -0.03, 'io'], [0.68, 0.012], [0.90, 0]],
    tilt: [[0, 0.05], [0.50, -0.01], [0.80, 0]],
    shake: { axis: 'x', amp: 0.008, freq: 11, decay: 8, at: 0.44 },
    band: [[0, 4.0], [1.00, -8, 'out']],
    ribbon: 0.78,
    streak: { deg: 138, at: 0.48, dur: 0.52, alpha: 0.26 },
    dust: { n: 12, ox: [-0.46, -0.12], oy: [-0.34, -0.06], vx: [0.16, 0.30], vy: [0.10, 0.22], g: 0.02, k: 1.6, life: [0.45, 0.80], delay: [0.0, 0.16], size: [1.0, 2.8] }
  },
  /* 莲 / 苗 / 云：自下而上浮起舒展，柔和慢回弹，星屑上升 */
  bloom: {
    sweep: -1,
    scale: [[0, 1.16], [0.12, 1.16], [0.50, 0.962], [0.70, 1.016, 'out'], [0.88, 0.998], [1.04, 1]],
    x: [[0, 0], [1.04, 0]],
    y: [[0, -0.10], [0.12, -0.10], [0.52, 0.008], [0.74, -0.003], [0.94, 0]],
    spin: [[0, 0.42], [0.56, -0.02], [0.84, 0]],
    roll: [[0, -0.05], [0.50, 0.014], [0.72, -0.006], [0.92, 0]],
    tilt: [[0, 0.03], [0.54, -0.01], [0.84, 0]],
    shake: { axis: 'y', amp: 0.008, freq: 10, decay: 8, at: 0.50 },
    band: [[0, 3.4], [1.10, -8, 'out']],
    ribbon: 0.82,
    streak: { deg: 90, at: 0.52, dur: 0.60, alpha: 0.26 },
    dust: { n: 10, ox: [-0.24, 0.24], oy: [0.22, 0.46], vx: [-0.04, 0.04], vy: [-0.30, -0.14], g: -0.03, k: 1.2, life: [0.60, 1.00], delay: [0.08, 0.30], size: [1.1, 2.6], sway: 0.02, wf: 6 }
  },
  /* 枢 / 棋 / 结：棘轮两段式转向，卡位清脆 */
  cog: {
    sweep: 1,
    scale: [[0, 1.21], [0.12, 1.21], [0.38, 0.964], [0.50, 0.978], [0.66, 1.012, 'out'], [0.84, 0.998], [0.98, 1]],
    x: [[0, 0], [0.38, 0], [0.50, 0.006], [0.66, 0], [0.98, 0]],
    y: [[0, 0], [0.38, 0.012], [0.50, 0.004], [0.66, -0.004], [0.86, 0]],
    spin: [[0, 1.5], [0.32, 0.5, 'out'], [0.42, 0.52, 'lin'], [0.60, -0.06, 'out'], [0.82, 0]],
    roll: [[0, -0.04], [0.40, 0.01], [0.62, 0]],
    tilt: [[0, 0.03], [0.44, -0.01], [0.74, 0]],
    shake: { axis: 'x', amp: 0.009, freq: 14, decay: 10, at: 0.38 },
    band: [[0, 4.4], [0.90, -8, 'out']],
    ribbon: 0.78,
    streak: { deg: 46, at: 0.42, dur: 0.44, alpha: 0.28 },
    dust: { n: 10, mode: 'ring', r0: [0.24, 0.30], spd: [0.18, 0.28], g: 0, k: 3.0, life: [0.24, 0.40], delay: [0.02, 0.14], size: [1.0, 2.0] }
  },
  /* 舟 / 火：自下涌起，阻尼摇摆两下稳住 */
  surge: {
    sweep: -1,
    scale: [[0, 1.19], [0.10, 1.19], [0.44, 0.946], [0.64, 1.018, 'out'], [0.84, 0.996], [1.00, 1]],
    x: [[0, 0], [1.00, 0]],
    y: [[0, -0.09], [0.10, -0.09], [0.46, 0.012], [0.66, -0.004], [0.88, 0]],
    spin: [[0, -0.70], [0.50, 0.06], [0.80, 0]],
    roll: [[0, 0.11], [0.30, -0.06], [0.50, 0.035], [0.70, -0.018], [0.90, 0]],
    tilt: [[0, 0.06], [0.46, -0.015], [0.78, 0]],
    shake: { axis: 'y', amp: 0.010, freq: 11, decay: 7.5, at: 0.44 },
    band: [[0, 5.0], [0.82, -8, 'out']],
    ribbon: 0.92,
    streak: { deg: 80, at: 0.44, dur: 0.50, alpha: 0.30 },
    dust: { n: 12, ox: [-0.28, 0.28], oy: [0.30, 0.50], vx: [-0.18, 0.18], vy: [-0.55, -0.25], g: 0.35, k: 1.6, life: [0.50, 0.85], delay: [0.04, 0.18], size: [1.1, 2.8] }
  }
};

/* 22 型 → 道具性格 */
const STYLE_OF = {
  zhaotaizong: 'throne', xiangtaizu: 'throne', lidi: 'throne',
  wuzong: 'guard', anzong: 'guard',
  gongjingzong: 'mirror', xuanzong: 'mirror', suzong: 'mirror', ruizong: 'mirror', youdi: 'mirror',
  wendi: 'brush', wensizong: 'brush', xiaozong: 'brush', huizong: 'brush',
  huirenzong: 'bloom', jingzong_pilot: 'bloom', huangdi: 'bloom',
  shizong: 'cog', xiandi: 'cog', hezong: 'cog',
  yangdi: 'surge', shenzong: 'surge'
};
const STYLE_ORDER = ['throne', 'guard', 'mirror', 'brush', 'bloom', 'cog', 'surge'];

const STYLE_ID = 'entrance-ink-style';
function ensureStyle() {
  if (typeof document === 'undefined' || document.getElementById(STYLE_ID)) return;
  const s = document.createElement('style');
  s.id = STYLE_ID;
  s.textContent =
    // 待机不自动扫：关掉 CSS 自带的 sheen 自动扫光
    '#seal:enabled:after{animation:none!important;background:none!important;opacity:0!important}' +
    // 点背后的主色流光：单次斜扫由 --sc-x / --sc-op 驱动
    '#seal[data-ink]:after{content:\'\'!important;display:block!important;position:absolute!important;inset:0!important;border-radius:4%!important;pointer-events:none!important;animation:none!important;opacity:var(--sc-op,0)!important;background-image:linear-gradient(114deg,transparent 31%,var(--sc-mid,rgba(255,255,255,0)) 45%,var(--sc-core,rgba(255,255,255,0)) 50%,var(--sc-mid,rgba(255,255,255,0)) 55%,transparent 69%)!important;background-size:320% 100%!important;background-repeat:no-repeat!important;background-position:var(--sc-x,120%) 0!important;mix-blend-mode:screen!important}' +
    // 主色描边 + 外发光（.face 自带 overflow:hidden，流光不会溢出牌面）
    '#seal[data-ink] .face{border-color:var(--sc-edge,#e7bf83)!important;box-shadow:var(--sc-shadow,0 0 0 transparent)!important}';
  (document.head || document.documentElement).append(s);
}

const SEAL_PROPS = ['--sc-x', '--sc-op', '--sc-mid', '--sc-core', '--sc-edge', '--sc-shadow'];

function makeDust(cfg, ink, key, thin) {
  if (!cfg) return [];
  const r = rng(hash(key + ':' + cfg.n));
  const n = Math.max(0, Math.round(cfg.n * (thin ? 0.4 : 1)));
  const list = [];
  for (let i = 0; i < n; i++) {
    const q = r(), w1 = r(), w2 = r(), w3 = r();
    let ox, oy, vx, vy;
    if (cfg.mode === 'ring') {
      const a = (i + (q - 0.5) * 0.5) * TAU / n, rad = mix(cfg.r0[0], cfg.r0[1], w1), spd = mix(cfg.spd[0], cfg.spd[1], r());
      ox = Math.cos(a) * rad; oy = Math.sin(a) * rad; vx = Math.cos(a) * spd; vy = Math.sin(a) * spd;
    } else if (cfg.mode === 'burst') {
      const side = q < 0.5 ? -1 : 1;
      ox = side * mix(cfg.ox[0], cfg.ox[1], r()); oy = mix(cfg.oy[0], cfg.oy[1], w1);
      vx = side * mix(cfg.vx[0], cfg.vx[1], r()); vy = mix(cfg.vy[0], cfg.vy[1], w2);
    } else {
      ox = mix(cfg.ox[0], cfg.ox[1], q); oy = mix(cfg.oy[0], cfg.oy[1], w1);
      vx = mix(cfg.vx[0], cfg.vx[1], w2); vy = mix(cfg.vy[0], cfg.vy[1], w3);
    }
    const c = r();
    list.push({
      ox, oy, vx, vy, g: cfg.g || 0, k: cfg.k || 1.5,
      life: mix(cfg.life[0], cfg.life[1], r()), delay: mix(cfg.delay[0], cfg.delay[1], r()),
      size: mix(cfg.size[0], cfg.size[1], r()), sway: (cfg.sway || 0) * (0.5 + r()), wf: cfg.wf || 5, ph: r() * TAU,
      color: c < 0.42 ? rgba(ink, 1) : c < 0.70 ? rgba(lighten(ink, 0.55), 1) : c < 0.90 ? rgba(GOLD, 1) : rgba(WHITE, 1)
    });
  }
  return list;
}

export function createEntrance({ seal, field, front, back, fx, stars, band, pivot }) {
  ensureStyle();
  const face = seal && seal.querySelector ? seal.querySelector('.face') : null;
  let active = false, S = null, dust = [];

  function paintBack(t, w, h, cy, span, ink, cfg) {
    const veil = smooth((t - 0.28) / 0.16) * (1 - smooth((t - 0.52) / 0.42));
    if (veil > 0.003) { back.fillStyle = `rgba(7,6,18,${(veil * 0.92).toFixed(3)})`; back.fillRect(0, 0, w, h); }
    // 角色主色在像后晕开（克制）
    const bloom = smooth((t - 0.34) / 0.30) * (1 - smooth((t - 0.95) / 0.55));
    if (bloom > 0.004) {
      const R = span * 0.74, cxx = w / 2;
      const g = back.createRadialGradient(cxx, cy, 0, cxx, cy, R);
      g.addColorStop(0, rgba(ink, 0.40 * bloom)); g.addColorStop(0.55, rgba(ink, 0.14 * bloom)); g.addColorStop(1, rgba(ink, 0));
      back.save(); back.globalCompositeOperation = 'lighter'; back.fillStyle = g; back.fillRect(cxx - R, cy - R, R * 2, R * 2); back.restore();
    }
    // 落地扩环
    const rp = (t - (T_MODEL + 0.40)) / 0.75;
    if (rp > 0 && rp < 1) {
      back.save(); back.globalCompositeOperation = 'lighter';
      back.strokeStyle = rgba(ink, 0.28 * (1 - rp)); back.lineWidth = 1.4;
      back.beginPath(); back.arc(w / 2, cy, span * (0.24 + 0.40 * easeOut(rp)), 0, TAU); back.stroke();
      back.restore();
    }
  }

  function paintStreak(t, w, h, cy, span, ink, cfg) {
    const s = cfg.streak; if (!s) return;
    const p = (t - s.at) / s.dur; if (p <= 0 || p >= 1) return;
    const a = Math.sin(Math.PI * p) * s.alpha, L = Math.hypot(w, h) * 0.7, cx = w / 2;
    const bandW = Math.max(2.5, span * 0.016);
    const off = mix(-span * 0.58, span * 0.58, smooth(p));
    front.save(); front.translate(cx, cy); front.rotate(s.deg * Math.PI / 180);
    front.globalCompositeOperation = 'lighter';
    const g = front.createLinearGradient(0, off - bandW, 0, off + bandW);
    g.addColorStop(0, rgba(ink, 0)); g.addColorStop(0.30, rgba(ink, a * 0.6)); g.addColorStop(0.5, rgba(WHITE, a * 0.9));
    g.addColorStop(0.70, rgba(ink, a * 0.6)); g.addColorStop(1, rgba(ink, 0));
    front.fillStyle = g; front.fillRect(-L, -L, L * 2, L * 2);
    front.restore();
  }

  function paintDust(t, w, h, cy, span, list) {
    if (!list.length) return;
    const cx = w / 2, k = clamp(span / 520, 0.7, 1.35);
    front.save(); front.globalCompositeOperation = 'lighter';
    for (const p of list) {
      const a = t - p.delay; if (a <= 0 || a >= p.life) continue;
      const f = (1 - Math.exp(-p.k * a)) / p.k;
      const x = cx + (p.ox + p.vx * f + Math.sin(a * p.wf + p.ph) * p.sway * a) * span;
      const y = cy + (p.oy + p.vy * f + 0.5 * p.g * a * a) * span;
      const env = Math.sin(Math.PI * clamp(a / p.life, 0, 1));
      const r = p.size * k * (0.7 + 0.5 * env);
      front.globalAlpha = 0.9 * Math.pow(env, 0.8);
      front.fillStyle = p.color;
      front.beginPath();
      front.moveTo(x - r * 1.6, y); front.lineTo(x - r * 0.22, y - r * 0.22); front.lineTo(x, y - r * 1.6); front.lineTo(x + r * 0.22, y - r * 0.22);
      front.lineTo(x + r * 1.6, y); front.lineTo(x + r * 0.22, y + r * 0.22); front.lineTo(x, y + r * 1.6); front.lineTo(x - r * 0.22, y + r * 0.22);
      front.closePath(); front.fill();
      if (r > 1.8) { front.globalAlpha *= 0.5; front.beginPath(); front.arc(x, y, r * 0.55, 0, TAU); front.fill(); }
    }
    front.restore();
  }

  function paintSeal(t, ink, cfg) {
    if (!seal) return;
    const g = smooth(t / 0.10) * (1 - smooth((t - 0.30) / 0.26));
    const sw = clamp((t - 0.04) / 0.40, 0, 1);
    const swOp = smooth((t - 0.03) / 0.05) * (1 - smooth((t - 0.385) / 0.07));
    const pos = cfg.sweep > 0 ? mix(-18, 118, smooth(sw)) : mix(118, -18, smooth(sw));
    seal.style.setProperty('--sc-x', pos.toFixed(2) + '%');
    seal.style.setProperty('--sc-op', swOp.toFixed(3));
    seal.style.setProperty('--sc-edge', hexOf(mixRgb([231, 191, 131], lighten(ink, 0.2), clamp(g, 0, 1))));
    const halo = (20 * g).toFixed(1), halo2 = (52 * g).toFixed(1), inner = (16 * g).toFixed(1);
    seal.style.setProperty('--sc-shadow', `0 0 ${halo}px ${rgba(ink, 0.62 * g)},0 0 ${halo2}px ${rgba(ink, 0.30 * g)},inset 0 0 ${inner}px ${rgba(ink, 0.30 * g)}`);
    if (face) face.style.setProperty('--glow', hexOf(mixRgb([103, 76, 147], ink, clamp(g * 0.92, 0, 1))));
    const lift = 1 + 0.045 * smooth(t / 0.26) * (1 - smooth((t - 0.34) / 0.24));
    const flip = smooth((t - T_FLIP0) / (T_FLIP1 - T_FLIP0)) * 98;
    const op = 1 - smooth((t - 0.44) / 0.20);
    seal.style.opacity = op <= 0 ? '0' : op.toFixed(3);
    seal.style.transform = `translate(-50%,-50%) perspective(900px) rotateY(${flip.toFixed(2)}deg) scale(${lift.toFixed(4)})`;
  }

  function clearSeal() {
    if (!seal) return;
    seal.hidden = true;
    seal.style.opacity = '0';
    seal.removeAttribute('data-ink');
    for (const p of SEAL_PROPS) seal.style.removeProperty(p);
    if (face) face.style.removeProperty('--glow');
  }

  function shake(u, sh) {
    if (!sh) return 0;
    const a = u - sh.at; if (a <= 0 || a > 0.62) return 0;
    return sh.amp * Math.exp(-sh.decay * a) * Math.sin(a * sh.freq * TAU);
  }

  function poseModel(t, yaw, pitch, layer, cfg, still, done) {
    if (!pivot) return;
    if (still || done) {
      pivot.rotation.set(0.178, yaw, 0, 'YXZ'); pivot.position.set(0, 0, 0); pivot.scale.setScalar(1);
      if (band) band.value = -8;
      return;
    }
    const u = t - T_MODEL;
    const s = track(u, cfg.scale), x = track(u, cfg.x), y = track(u, cfg.y);
    const spin = track(u, cfg.spin), roll = track(u, cfg.roll), tilt = track(u, cfg.tilt);
    const sh = shake(u, cfg.shake), ax = cfg.shake && cfg.shake.axis;
    pivot.rotation.set(
      0.178 + pitch * (1 - layer) + tilt,
      yaw * (1 - layer) + spin + (ax === 'ry' ? sh : 0),
      roll + (ax === 'rz' ? sh : 0), 'YXZ');
    pivot.position.set(x + (ax === 'x' ? sh : 0), y + (ax === 'y' ? sh : 0), 0);
    pivot.scale.setScalar(Math.max(0.001, s));
    if (band) band.value = track(u, cfg.band);
  }

  function finalize(st) {
    if (pivot) { pivot.rotation.set(0.178, st && typeof st.yaw === 'number' ? st.yaw : 0, 0, 'YXZ'); pivot.position.set(0, 0, 0); pivot.scale.setScalar(1); }
    if (band) band.value = -8;
    if (seal) { seal.hidden = true; seal.style.opacity = '0'; seal.removeAttribute('data-ink'); for (const p of SEAL_PROPS) seal.style.removeProperty(p); if (face) face.style.removeProperty('--glow'); }
    if (field) field.style.opacity = '1';
    active = false; dust = [];
  }

  function start({ key = '', tone = '89c3fa', reduced = false } = {}) {
    ensureStyle();
    reset();
    const name = STYLES[STYLE_OF[key]] ? STYLE_OF[key] : STYLE_ORDER[hash(String(key)) % STYLE_ORDER.length];
    const cfg = STYLES[name];
    const ink = parseHex(tone);
    S = { key, tone, reduced: !!reduced, name, cfg, ink };
    active = true;
    dust = reduced ? [] : makeDust(cfg.dust, ink, key, false);
    if (seal) {
      seal.hidden = false; seal.dataset.ink = '1';
      seal.style.setProperty('--sc-x', '120%'); seal.style.setProperty('--sc-op', '0');
      seal.style.setProperty('--sc-mid', rgba(lighten(ink, 0.35), 0.62));
      seal.style.setProperty('--sc-core', rgba(lighten(ink, 0.78), 0.92));
      seal.style.setProperty('--sc-edge', '#e7bf83'); seal.style.setProperty('--sc-shadow', '0 0 0 transparent');
    }
    if (field) field.style.opacity = '0';
  }

  function frame(st) {
    if (!active) return true;
    const t = Math.max(0, +st.t || 0), w = +st.w || 0, h = +st.h || 0, cy = +st.cy || 0;
    const span = +st.span || Math.min(h * 0.6, w * 0.795), layer = +st.layer || 0;
    const yaw = +st.yaw || 0, pitch = +st.pitch || 0, still = !!st.still;
    const { ink, cfg, reduced } = S;

    /* 减少动态：主色亮一下 → 直接淡入，无扫光/暗场/弹跳/星屑 */
    if (reduced) {
      if (seal) {
        const g = smooth(t / 0.05) * (1 - smooth((t - 0.08) / 0.14));
        seal.style.setProperty('--sc-op', '0');
        seal.style.setProperty('--sc-edge', hexOf(mixRgb([231, 191, 131], lighten(ink, 0.2), clamp(g, 0, 1))));
        seal.style.setProperty('--sc-shadow', `0 0 ${(14 * g).toFixed(1)}px ${rgba(ink, 0.5 * g)}`);
        if (face) face.style.setProperty('--glow', hexOf(mixRgb([103, 76, 147], ink, clamp(g * 0.9, 0, 1))));
        seal.style.opacity = (1 - smooth((t - 0.06) / 0.16)).toFixed(3);
        seal.style.transform = 'translate(-50%,-50%)';
        if (t >= 0.26) { seal.hidden = true; seal.removeAttribute('data-ink'); }
      }
      if (field) field.style.opacity = smooth((t - 0.08) / 0.22).toFixed(3);
      poseModel(t, yaw, pitch, layer, cfg, still, true);
      if (t >= T_REDUCED) { finalize(st); return true; }
      return false;
    }

    /* 牌背：高亮 + 斜扫 → 翻转 → 隐藏 */
    if (t < T_FLIP1) paintSeal(t, ink, cfg);
    else if (seal && !seal.hidden) clearSeal();

    /* 场景：暗场 → 主色晕 → 扩环（back），光带/斜掠/星屑（front） */
    if (field) field.style.opacity = smooth((t - 0.44) / 0.24).toFixed(3);
    if (back) paintBack(t, w, h, cy, span, ink, cfg);
    if (front) {
      const renv = smooth((t - 0.24) / 0.40) * (1 - smooth((t - 0.95) / 0.45));
      if (renv > 0.004 && fx && typeof fx.ribbon === 'function') {
        try { fx.ribbon(t, renv * cfg.ribbon * (still ? 0.5 : 1)); } catch (e) { /* 光带非关键路径 */ }
      }
      if (!still) paintStreak(t, w, h, cy, span, ink, cfg);
      paintDust(t, w, h, cy, span, dust);
    }

    poseModel(t, yaw, pitch, layer, cfg, still, false);
    if (t >= T_END) { finalize(st); return true; }
    return false;
  }

  function reset() {
    active = false; S = null; dust = [];
    if (seal) {
      seal.hidden = false;
      seal.removeAttribute('data-ink');
      for (const p of SEAL_PROPS) seal.style.removeProperty(p);
      seal.style.removeProperty('opacity');
      seal.style.removeProperty('transform');
      if (face) face.style.removeProperty('--glow');
    }
    if (field) field.style.removeProperty('opacity');
    if (pivot) { pivot.rotation.set(0.178, 0, 0, 'YXZ'); pivot.position.set(0, 0, 0); pivot.scale.setScalar(1); }
    if (band) band.value = -8;
    if (front && front.canvas) front.clearRect(0, 0, front.canvas.width, front.canvas.height);
  }

  void stars;
  return { start, frame, reset };
}
