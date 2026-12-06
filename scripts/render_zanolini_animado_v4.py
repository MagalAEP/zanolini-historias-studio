#!/usr/bin/env python3
"""
Zanolini Studio — V4 FULLY ANIMATED 2D-RIG-OVER-3D-WORLDS ("O Segredo do Roupão de ET")
NO STATIC SLIDESHOWS!
- Separate clean 3D textured background plates (bg01..bg06) with real 0.35x camera parallax.
- Fully articulated 2D character rigs matching the exact @historiasdertr / cena01 art quality:
  * Real per-frame audio RMS lip-sync (mouth opens/closes on every spoken syllable!)
  * Real eye blinks, pupil eye-tracking (looking at Enzo, looking up at counter, shock pinpoint)
  * Real head nods/tilts + mustache & hair spring follow-through (VEL-06)
  * Real articulated arms & 4-finger hands (Enzo pointing/laughing, Kauã pumping arms & jumping,
    Choir swaying & singing, Seu Jair floating upward & fading out of the real 3D armchair coat,
    Ghostly Old Enzo shivering in rain, Zanolini raising Neon Alien Glasses onto his face & thumbs-up!)
  * True Speed Graph cubic-bezier velocity physics (VEL-01..VEL-06) driving squash-and-stretch!
"""

import asyncio
import base64
import struct
import subprocess
from pathlib import Path

import edge_tts
from playwright.sync_api import sync_playwright

STUDIO = Path("/home/antigravity/zanolini_studio")
BG_DIR = STUDIO / "assets" / "backgrounds_3d_clean"
OUT_DIR = STUDIO / "output"
TMP_AUDIO = OUT_DIR / "_ep04_v4_audio"
OUT_DIR.mkdir(parents=True, exist_ok=True)
TMP_AUDIO.mkdir(parents=True, exist_ok=True)

SCENES = [
    {"id": 1, "bg": "bg01_bedroom_3d.jpg", "vel": "VEL-01", "actor": "zanolini", "action": "talk_idle", "expr": "calm",
     "fx": "sparkles", "counter": "+1", "cStyle": "gold", "cap": "SÓ VIVE SE FALAM SEU NOME",
     "text": "Nesse mundo, você só vive enquanto alguém fala o seu nome."},

    {"id": 2, "bg": "bg05_asylum_3d.jpg", "vel": "VEL-04", "actor": "jair_fade", "action": "float_fade", "expr": "peaceful",
     "fx": "dust", "counter": "0", "cStyle": "red_badge", "cap": "QUANDO PARAM... VOCÊ SOME",
     "text": "Cada vez que falam, mais um dia. Quando param... só sobra o casaco na cadeira."},

    {"id": 3, "bg": "bg03_stadium_3d.jpg", "vel": "VEL-01", "actor": "kaua_jump", "action": "celebrate", "expr": "happy",
     "fx": "confetti", "counter": "182.500", "cStyle": "blue", "cap": "500 ANOS GARANTIDOS!",
     "text": "O atacante Kauã escuta um estádio inteiro gritar seu nome. Vai viver quinhentos anos!"},

    {"id": 4, "bg": "bg06_stage_3d.jpg", "vel": "VEL-02", "actor": "enzo_choir", "action": "sing", "expr": "smug",
     "fx": "notes", "counter": "R$ 2M", "cStyle": "gold", "cap": "CORAL PRO ENZO",
     "text": "Os ricos compram nomes em leilão. O pai do Enzo pagava um coral pra cantar o nome dele o dia todo."},

    {"id": 5, "bg": "bg02_school_3d.jpg", "vel": "VEL-01", "actor": "bully_duo", "action": "mock", "expr": "deadpan",
     "fx": "none", "counter": "+1", "cStyle": "gold", "cap": "'ESQUISITO DO ROUPÃO DE ET!'",
     "text": "Na escola, o Enzo ria do Zanolini todo dia: sai daqui, esquisito do roupão de ET! Ninguém vai lembrar de você!"},

    {"id": 6, "bg": "bg01_bedroom_3d.jpg", "vel": "VEL-02", "actor": "zanolini_close_robe", "action": "show_robe", "expr": "deadpan",
     "fx": "robe_glow", "counter": "1", "cStyle": "red_badge", "cap": "NUNCA TIRAVA O ROUPÃO DE ET",
     "text": "Ele nunca tirava aquele roupão preto cheio de ET verde. Pela regra, devia ter sumido no primeiro mês."},

    {"id": 7, "bg": "bg01_bedroom_3d.jpg", "vel": "VEL-03", "actor": "zanolini_shock", "action": "look_up_shock", "expr": "shock",
     "fx": "power_lightning", "counter": "RISING", "cStyle": "neon", "cap": "NÃO PARAVA DE SUBIR!!",
     "text": "Só que o número em cima da cabeça dele não parava de subir! Passou o Enzo, passou o Kauã!"},

    {"id": 8, "bg": "bg04_rainy_door_3d.jpg", "vel": "VEL-04", "actor": "enzo_ghost", "action": "shiver_beg", "expr": "ghost_shock",
     "fx": "rain", "counter": "1", "cStyle": "red_badge", "cap": "80 ANOS DEPOIS...",
     "text": "Oitenta anos depois, o dinheiro acabou e o coral parou. Quase transparente, na chuva, o Enzo bateu na única porta."},

    {"id": 9, "bg": "bg04_rainy_door_3d.jpg", "vel": "VEL-01", "actor": "zanolini_door", "action": "talk_smirk", "expr": "warm",
     "fx": "rain_green", "counter": "∞", "cStyle": "neon", "cap": "NÃO ENVELHECEU UM DIA",
     "text": "A porta abriu... e o Zanolini estava idêntico, sem envelhecer um dia, usando o mesmo roupão de ET."},

    {"id": 10, "bg": "bg04_rainy_door_3d.jpg", "vel": "VEL-02", "actor": "enzo_ghost", "action": "shiver_beg", "expr": "ghost_shock",
     "fx": "rain", "counter": "0", "cStyle": "red_badge", "cap": "'QUAL É O SEGREDO?!'",
     "text": "O Enzo gelou: por favor... qual é o seu segredo?!"},

    {"id": 11, "bg": "bg01_bedroom_3d.jpg", "vel": "VEL-03", "actor": "zanolini_put_glasses", "action": "equip_glasses", "expr": "alien_reveal",
     "fx": "alien_aura", "counter": "∞", "cStyle": "neon", "cap": "É O MEU UNIFORME!!",
     "text": "O Zanolini ajeitou o roupão, colocou os óculos verdes e sorriu: isso não é fantasia... é o meu uniforme!"},

    {"id": 12, "bg": "bg04_rainy_door_3d.jpg", "vel": "VEL-05", "actor": "zanolini_abduct", "action": "beam_up", "expr": "happy_alien",
     "fx": "ufo_abduction", "counter": "∞", "cStyle": "neon", "cap": "ELE SEMPRE FOI UM ET!!",
     "text": "Eu nunca fui desse planeta. E todo dia o mundo inteiro fala ET! Menos foco, mais ansiedade... até a próxima galáxia!"},
]


STAGE_HTML = r"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8"><style>body{margin:0;background:#000;overflow:hidden;}</style></head>
<body>
<canvas id="c" width="768" height="1376"></canvas>
<script>
const BGS = {};
window.loadBgs = async function(map) {
  await Promise.all(Object.entries(map).map(([k, uri]) => new Promise((res, rej) => {
    const im = new Image(); im.onload = () => { BGS[k] = im; res(); }; im.onerror = rej; im.src = uri;
  })));
  return Object.keys(BGS).length;
};

// ===== SPEED GRAPH CUBIC BEZIER + DERIVATIVE =====
function bzAxis(t, p1, p2) { const u=1-t; return 3*u*u*t*p1 + 3*u*t*t*p2 + t*t*t; }
function cubicBezier(x1,y1,x2,y2,x) {
  if (x<=0) return 0; if (x>=1) return 1;
  let lo=0, hi=1, t=x;
  for (let i=0;i<14;i++) {
    const bx = bzAxis(t, x1, x2);
    if (Math.abs(bx-x)<1e-4) break;
    if (bx<x) lo=t; else hi=t;
    t=(lo+hi)*0.5;
  }
  return bzAxis(t, y1, y2);
}

const VEL = {
  'VEL-01': { bz:[0.08,0.92,0.18,1.0], dur:0.42, slideX:240, shake:0 },
  'VEL-02': { bz:[0.34,1.56,0.64,1.0], dur:0.46, slideX:0,   shake:0 },
  'VEL-03': { bz:[0.68,-0.55,0.27,1.55], dur:0.50, slideX:0, shake:14, impact:true },
  'VEL-04': { bz:[0.76,0.0,0.24,1.0],  dur:2.60, slideX:0,   shake:0 },
  'VEL-05': { bz:[0.70,0.0,0.84,0.0],  dur:0.28, slideX:0,   shake:18, impact:true },
};

function evalVel(k, lt) {
  const cfg = VEL[k] || VEL['VEL-01'];
  const u = Math.min(1, Math.max(0, lt / cfg.dur));
  const [x1,y1,x2,y2] = cfg.bz;
  const p = cubicBezier(x1,y1,x2,y2,u);
  const p2 = cubicBezier(x1,y1,x2,y2,Math.min(1, u+0.015));
  const speed = Math.abs(p2 - p) / 0.015;
  return { p, speed, cfg, u };
}

// Blink factor (0 = open, 1 = closed) every ~2.3s
function blinkAmount(t, offset = 0) {
  const cyc = (t + offset) % 2.35;
  if (cyc < 0.06) return cyc / 0.06;
  if (cyc < 0.13) return 1 - (cyc - 0.06) / 0.07;
  return 0;
}

// ===== ART-GRADE ARTICULATED ZANOLINI 2D RIG (MATCHING cena01 QUALITY + FULL BONE ANIMATION!) =====
function drawArticulatedZanolini(ctx, x, y, scScale, opts) {
  const {
    t, localT, vol = 0, expr = 'calm',
    lookX = 0, lookY = 0,
    armL = 0, armR = 0,
    glassesProgress = 0, // 0 = off, 0..1 = hand raising glasses onto eyes, 1 = locked on eyes!
    thumbsUp = false,
    robeGlow = false,
    rimColor = '#FFE082',
    sx = 1, sy = 1,
    followLag = 0,
    headTilt = 0,
  } = opts;

  const breath = Math.sin(t * 3.2) * 0.018;
  const talkBounce = vol * 8;

  ctx.save();
  ctx.translate(x, y - talkBounce);
  ctx.scale(scScale * sx * (1 - breath * 0.5), scScale * sy * (1 + breath));

  // Soft neon aura behind Zanolini when robe/alien powers up
  if (robeGlow || glassesProgress > 0.5) {
    const ag = ctx.createRadialGradient(0, -10, 45, 0, -10, 260);
    ag.addColorStop(0, `rgba(102,232,0,${0.36 + 0.12*Math.sin(t*10)})`);
    ag.addColorStop(1, 'rgba(102,232,0,0)');
    ctx.fillStyle = ag; ctx.beginPath(); ctx.arc(0, -10, 260, 0, Math.PI*2); ctx.fill();
  }

  // === LEGS (below bathrobe hem) ===
  ctx.fillStyle = '#E8B794'; ctx.strokeStyle = '#14141A'; ctx.lineWidth = 5;
  const legSway = Math.sin(t * 6) * (thumbsUp ? 10 : 0);
  ctx.beginPath(); ctx.roundRect(-52, 245, 34, 92, 12); ctx.fill(); ctx.stroke();
  ctx.beginPath(); ctx.roundRect(18, 245 + legSway*0.3, 34, 92, 12); ctx.fill(); ctx.stroke();

  // === LEFT ARM (Articulated from left shoulder -88, 38) ===
  ctx.save();
  ctx.translate(-86, 46);
  ctx.rotate(armL + Math.sin(t * 2.8) * 0.05);
  ctx.shadowColor = rimColor; ctx.shadowBlur = 10;
  ctx.fillStyle = '#181C24'; ctx.strokeStyle = '#14141A'; ctx.lineWidth = 5.5;
  ctx.beginPath(); ctx.roundRect(-24, -10, 48, 152, 22); ctx.fill(); ctx.stroke();
  ctx.shadowBlur = 0;
  // Sleeve cuff w/ golden rim highlight
  ctx.fillStyle = '#242A36'; ctx.beginPath(); ctx.roundRect(-27, 120, 54, 24, 10); ctx.fill(); ctx.stroke();
  // 4-finger hand
  ctx.fillStyle = '#EBB896';
  ctx.beginPath(); ctx.roundRect(-18, 142, 36, 48, 16); ctx.fill(); ctx.stroke();
  ctx.lineWidth = 3;
  ctx.beginPath(); ctx.moveTo(-6,166); ctx.lineTo(-6,188); ctx.moveTo(6,166); ctx.lineTo(6,188); ctx.stroke();
  ctx.restore();

  // === TORSO: ROUPÃO DE ET (Exact cena01 cozy bathrobe w/ shawl collar, belt sash & ET/UFO prints!) ===
  ctx.save();
  ctx.shadowColor = rimColor; ctx.shadowBlur = robeGlow ? 20 : 10;
  ctx.beginPath();
  ctx.moveTo(-92, 265);
  ctx.bezierCurveTo(-96, 120, -86, 26, -34, 12);
  ctx.lineTo(34, 12);
  ctx.bezierCurveTo(86, 26, 96, 120, 92, 265);
  ctx.closePath();
  const rg = ctx.createLinearGradient(0, 10, 0, 265);
  rg.addColorStop(0, '#1D222C'); rg.addColorStop(1, '#0F1218');
  ctx.fillStyle = rg; ctx.fill();

  // ET & UFO neon prints clipped inside bathrobe
  ctx.save(); ctx.clip();
  ctx.shadowColor = '#66E800'; ctx.shadowBlur = robeGlow ? 14 : 3;
  const aliens = [[-54,82,-0.15],[56,88,0.18],[-56,192,0.1],[48,205,-0.15],[-14,228,0.06]];
  aliens.forEach(([ax,ay,rot])=>{
    ctx.save(); ctx.translate(ax,ay); ctx.rotate(rot);
    ctx.fillStyle = '#182418'; ctx.strokeStyle = '#66E800'; ctx.lineWidth = 2.6;
    ctx.beginPath(); ctx.ellipse(0,0,14,18,0,0,Math.PI*2); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#66E800';
    ctx.beginPath(); ctx.ellipse(-5,-2,3.5,6,-0.3,0,Math.PI*2); ctx.fill();
    ctx.beginPath(); ctx.ellipse(5,-2,3.5,6,0.3,0,Math.PI*2); ctx.fill();
    ctx.restore();
  });
  [[58,146,-0.1],[-46,142,0.12]].forEach(([ux,uy,rot])=>{
    ctx.save(); ctx.translate(ux,uy); ctx.rotate(rot);
    ctx.strokeStyle = '#66E800'; ctx.fillStyle = '#162418'; ctx.lineWidth = 2.4;
    ctx.beginPath(); ctx.ellipse(0,4,22,8,0,0,Math.PI*2); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.arc(0,2,10,Math.PI,0); ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.restore();
  });
  ctx.restore();

  // Bathrobe crisp outline + rim light edge
  ctx.shadowBlur = 0; ctx.strokeStyle = '#14141A'; ctx.lineWidth = 5.5;
  ctx.beginPath();
  ctx.moveTo(-92, 265); ctx.bezierCurveTo(-96, 120, -86, 26, -34, 12);
  ctx.lineTo(34, 12); ctx.bezierCurveTo(86, 26, 96, 120, 92, 265); ctx.closePath(); ctx.stroke();
  // Warm/neon rim accent along left & right outer edge of bathrobe
  ctx.strokeStyle = rimColor; ctx.lineWidth = 3; ctx.globalAlpha = 0.72;
  ctx.beginPath(); ctx.moveTo(-88, 258); ctx.bezierCurveTo(-92, 120, -82, 30, -34, 16); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(88, 258); ctx.bezierCurveTo(92, 120, 82, 30, 34, 16); ctx.stroke();
  ctx.globalAlpha = 1;

  // Exposed chest V + cozy shawl collar
  ctx.fillStyle = '#EBB896'; ctx.strokeStyle = '#14141A'; ctx.lineWidth = 4.5;
  ctx.beginPath(); ctx.moveTo(-26, 8); ctx.lineTo(26, 8); ctx.lineTo(0, 92); ctx.closePath(); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#202632';
  ctx.beginPath(); ctx.moveTo(-48, 12); ctx.lineTo(-4, 128); ctx.lineTo(-22, 134); ctx.lineTo(-60, 26); ctx.closePath(); ctx.fill(); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(48, 12); ctx.lineTo(4, 128); ctx.lineTo(22, 134); ctx.lineTo(60, 26); ctx.closePath(); ctx.fill(); ctx.stroke();

  // Waist belt + tied sash hanging down
  ctx.fillStyle = '#252C3A';
  ctx.beginPath(); ctx.roundRect(-92, 146, 184, 24, 8); ctx.fill(); ctx.stroke();
  ctx.beginPath(); ctx.roundRect(-22, 162, 20, 74, 8); ctx.fill(); ctx.stroke();
  ctx.beginPath(); ctx.roundRect(2, 162, 20, 82, 8); ctx.fill(); ctx.stroke();
  ctx.beginPath(); ctx.roundRect(-20, 142, 40, 32, 10); ctx.fill(); ctx.stroke();
  ctx.restore();

  // === NECK ===
  ctx.fillStyle = '#DFA783'; ctx.strokeStyle = '#14141A'; ctx.lineWidth = 5;
  ctx.beginPath(); ctx.roundRect(-20, -36, 40, 56, 14); ctx.fill(); ctx.stroke();

  // === HEAD GROUP (Articulated pivot at neck! Nods, tilts, speaks!) ===
  const headNod = headTilt + Math.sin(t * 2.5) * 0.03 + vol * 0.06 * Math.sin(t * 14);
  ctx.save();
  ctx.translate(followLag * 0.35, -108);
  ctx.rotate(headNod);

  // Left Ear (right side on screen) + swinging silver hoop earring!
  ctx.fillStyle = '#EBB896'; ctx.strokeStyle = '#14141A'; ctx.lineWidth = 5;
  ctx.beginPath(); ctx.ellipse(98, 16, 18, 24, 0.15, 0, Math.PI*2); ctx.fill(); ctx.stroke();
  ctx.beginPath(); ctx.arc(96, 16, 8, -0.8, 1.4); ctx.stroke();
  // Silver hoop earring with secondary pendulum swing!
  ctx.save(); ctx.translate(98, 38); ctx.rotate(followLag * 0.03 + Math.sin(t * 5) * 0.08);
  ctx.strokeStyle = '#E2E8F0'; ctx.lineWidth = 4.5;
  ctx.beginPath(); ctx.arc(0, 6, 9, 0, Math.PI*2); ctx.stroke();
  ctx.strokeStyle = '#14141A'; ctx.lineWidth = 1.6;
  ctx.beginPath(); ctx.arc(0, 6, 11, 0, Math.PI*2); ctx.stroke();
  ctx.restore();

  // Main rounded head — CRISP 2D FLAT CEL-SHADED FILL for strong 2D-vs-3D contrast!
  ctx.fillStyle = '#F2C19E'; ctx.strokeStyle = '#111116'; ctx.lineWidth = 5.5;
  ctx.beginPath(); ctx.ellipse(0, 0, 100, 96, 0, 0, Math.PI*2); ctx.fill();
  // Clean 2D cel-shadow crescent on bottom-right edge (no muddy 3D gradient!)
  ctx.save(); ctx.clip();
  ctx.fillStyle = '#DFAA84';
  ctx.beginPath(); ctx.arc(16, 18, 98, 0, Math.PI*2); ctx.fill();
  ctx.fillStyle = '#F2C19E';
  ctx.beginPath(); ctx.arc(-6, -8, 92, 0, Math.PI*2); ctx.fill();
  ctx.restore();
  ctx.beginPath(); ctx.ellipse(0, 0, 100, 96, 0, 0, Math.PI*2); ctx.stroke();
  // Subtle crisp rim highlight line integrating 2D character into 3D lighting
  ctx.strokeStyle = rimColor; ctx.lineWidth = 3; ctx.globalAlpha = 0.65;
  ctx.beginPath(); ctx.arc(0, 0, 95, -0.45, 1.15); ctx.stroke();
  ctx.globalAlpha = 1;

  // === EYES (REAL BLINKING EYELIDS + PUPIL TRACKING + EXPRESSION STATES!) ===
  const blink = (expr === 'shock' || expr === 'alien_reveal') ? 0 : blinkAmount(t, 0.4);
  const eyeY = -6;
  const eyePositions = [-36, 36];

  eyePositions.forEach(ex => {
    ctx.save();
    ctx.translate(ex, eyeY);
    const isShock = expr === 'shock';
    const rx = isShock ? 24 : 21;
    const ry = isShock ? 24 : 19;

    // Eye white
    ctx.fillStyle = expr === 'alien_reveal' ? '#B4FF66' : '#FFFFFF';
    ctx.strokeStyle = '#14141A'; ctx.lineWidth = 4.5;
    ctx.beginPath(); ctx.ellipse(0, 0, rx, ry, 0, 0, Math.PI*2); ctx.fill();

    // Clip pupil & eyelid inside eye shape!
    ctx.save(); ctx.clip();
    const pr = isShock ? 5.2 : 9.2;
    const px = lookX * 7;
    const py = lookY * 7;
    ctx.fillStyle = expr === 'alien_reveal' ? '#FFFFFF' : '#14141A';
    ctx.beginPath(); ctx.arc(px, py, pr, 0, Math.PI*2); ctx.fill();
    if (!isShock && expr !== 'alien_reveal') {
      ctx.fillStyle = '#FFFFFF';
      ctx.beginPath(); ctx.arc(px + 3, py - 3.5, 3, 0, Math.PI*2); ctx.fill();
    }

    // Animated upper eyelid (handles deadpan half-lid + smooth natural blinks!)
    let lidClose = blink;
    if (expr === 'deadpan') lidClose = Math.max(0.46, blink);
    else if (expr === 'calm' || expr === 'warm') lidClose = Math.max(0.18, blink);
    if (lidClose > 0.01) {
      const lidY = -ry + (2 * ry * lidClose);
      ctx.fillStyle = '#EBB896';
      ctx.fillRect(-rx - 4, -ry - 4, rx * 2 + 8, lidY + ry + 4);
      ctx.strokeStyle = '#14141A'; ctx.lineWidth = 4;
      ctx.beginPath(); ctx.moveTo(-rx - 2, lidY); ctx.lineTo(rx + 2, lidY); ctx.stroke();
    }
    ctx.restore();

    // Crisp outer eye ring
    ctx.strokeStyle = '#14141A'; ctx.lineWidth = 4.5;
    ctx.beginPath(); ctx.ellipse(0, 0, rx, ry, 0, 0, Math.PI*2); ctx.stroke();
    ctx.restore();
  });

  // Animated Eyebrows
  const browLift = (expr === 'shock' ? -10 : 0) - vol * 4;
  ctx.strokeStyle = '#3B2518'; ctx.lineWidth = 6.5; ctx.lineCap = 'round';
  ctx.beginPath();
  ctx.moveTo(-60, -34 + browLift); ctx.quadraticCurveTo(-36, -42 + browLift, -14, -34 + browLift);
  ctx.moveTo(14, -34 + browLift); ctx.quadraticCurveTo(36, -42 + browLift, 60, -34 + browLift);
  ctx.stroke();

  // === SIGNATURE THIN DARK MUSTACHE (VEL-06 spring follow-through on speech!) ===
  ctx.save();
  ctx.translate(followLag * 0.25, 32 - vol * 3.5);
  ctx.fillStyle = '#2B1B14';
  // Left & right natural parted halves matching cena01!
  ctx.beginPath();
  ctx.moveTo(-4, -2); ctx.quadraticCurveTo(-24, -10, -40, 6); ctx.quadraticCurveTo(-22, 4, -4, 3); ctx.closePath(); ctx.fill();
  ctx.beginPath();
  ctx.moveTo(4, -2); ctx.quadraticCurveTo(24, -10, 40, 6); ctx.quadraticCurveTo(22, 4, 4, 3); ctx.closePath(); ctx.fill();
  ctx.restore();

  // === REAL AUDIO-DRIVEN LIP-SYNC MOUTH ===
  ctx.save();
  ctx.translate(0, 49);
  ctx.strokeStyle = '#14141A'; ctx.lineWidth = 4.5; ctx.lineCap = 'round';
  if (expr === 'shock') {
    const r = 13 + vol * 10;
    ctx.fillStyle = '#6E1D26';
    ctx.beginPath(); ctx.ellipse(0, 2, r * 0.85, r, 0, 0, Math.PI*2); ctx.fill(); ctx.stroke();
  } else if (expr === 'deadpan' && vol < 0.08) {
    ctx.beginPath(); ctx.moveTo(-18, 0); ctx.lineTo(18, 0); ctx.stroke();
  } else if (vol < 0.08) {
    // Calm slight smile matching cena01
    ctx.beginPath(); ctx.moveTo(-22, -2); ctx.quadraticCurveTo(0, 10, 24, -3); ctx.stroke();
  } else {
    // Active lip-sync speaking mouth opening dynamically with real MP3 volume!
    const openH = Math.min(28, 7 + vol * 44);
    const openW = 20 + vol * 16;
    ctx.fillStyle = '#5C1822';
    ctx.beginPath();
    ctx.moveTo(-openW, -4);
    ctx.quadraticCurveTo(0, openH + 10, openW, -4);
    ctx.quadraticCurveTo(0, -1, -openW, -4);
    ctx.closePath(); ctx.fill();
    // Top white teeth bar + pink tongue inside open mouth
    ctx.save(); ctx.clip();
    ctx.fillStyle = '#FFFFFF'; ctx.fillRect(-openW, -6, openW * 2, 8);
    ctx.fillStyle = '#E06C7E'; ctx.beginPath(); ctx.ellipse(0, openH, openW * 0.6, 10, 0, 0, Math.PI*2); ctx.fill();
    ctx.restore();
    ctx.stroke();
  }
  ctx.restore();

  // === EXACT cena01 MESSY SWEPT HAIR + NATURAL CURVED BLONDE HIGHLIGHTS ===
  ctx.save();
  ctx.translate(followLag * 0.25, 0);
  ctx.fillStyle = '#3F2A1D'; ctx.strokeStyle = '#14141A'; ctx.lineWidth = 5.5; ctx.lineJoin = 'round';
  ctx.beginPath();
  ctx.moveTo(-98, -12);
  ctx.lineTo(-112, -28); ctx.lineTo(-96, -38);
  ctx.lineTo(-110, -60); ctx.lineTo(-86, -68);
  ctx.quadraticCurveTo(-60, -112, 10, -110);
  ctx.lineTo(26, -122); ctx.lineTo(30, -104);
  ctx.quadraticCurveTo(86, -102, 106, -54);
  ctx.lineTo(116, -26); ctx.lineTo(96, -22);
  // Sideburn down toward ear
  ctx.lineTo(96, 2); ctx.lineTo(76, -6); ctx.lineTo(74, -44);
  // Natural swept fringe across forehead
  ctx.quadraticCurveTo(46, -56, 22, -46);
  ctx.quadraticCurveTo(2, -62, -18, -48);
  ctx.quadraticCurveTo(-52, -62, -80, -40);
  ctx.quadraticCurveTo(-92, -32, -98, -12);
  ctx.closePath(); ctx.fill(); ctx.stroke();

  // 3 sleek curved blonde highlight strands (EXACT cena01 style!)
  ctx.fillStyle = '#E6D08C'; ctx.lineWidth = 3.5;
  ctx.beginPath();
  ctx.moveTo(-26, -86); ctx.quadraticCurveTo(18, -80, 48, -50);
  ctx.quadraticCurveTo(22, -56, -8, -72); ctx.closePath(); ctx.fill(); ctx.stroke();
  ctx.beginPath();
  ctx.moveTo(14, -92); ctx.quadraticCurveTo(56, -82, 80, -46);
  ctx.quadraticCurveTo(56, -56, 22, -74); ctx.closePath(); ctx.fill(); ctx.stroke();
  // Golden rim light along hair crown
  ctx.strokeStyle = rimColor; ctx.lineWidth = 3.5; ctx.globalAlpha = 0.8;
  ctx.beginPath(); ctx.moveTo(-78, -76); ctx.quadraticCurveTo(-18, -114, 42, -104); ctx.stroke();
  ctx.globalAlpha = 1;
  ctx.restore();

  // === ANIMATED NEON ALIEN GLASSES (sliding down from hand onto eyes with VEL-02 overshoot!) ===
  if (glassesProgress > 0.01) {
    const gp = cubicBezier(0.34, 1.56, 0.64, 1.0, Math.min(1, glassesProgress));
    const gy = -6 + (1 - gp) * 145;
    const gScale = 0.8 + 0.2 * gp;
    ctx.save();
    ctx.translate(0, gy); ctx.scale(gScale, gScale);
    ctx.shadowColor = '#66E800'; ctx.shadowBlur = 22;
    ctx.strokeStyle = '#66E800'; ctx.fillStyle = 'rgba(8,28,6,0.92)'; ctx.lineWidth = 6.5;
    ctx.beginPath(); ctx.moveTo(-92,-18); ctx.lineTo(-8,-3); ctx.lineTo(-6,22); ctx.quadraticCurveTo(-52,36,-92,-18); ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(92,-18); ctx.lineTo(8,-3); ctx.lineTo(6,22); ctx.quadraticCurveTo(52,36,92,-18); ctx.closePath(); ctx.fill(); ctx.stroke();
    // Animated ECG heartbeat wave inside lenses!
    const pulse = Math.sin(t * 16) * 7;
    ctx.strokeStyle = '#B4FF66'; ctx.lineWidth = 3.5;
    ctx.beginPath(); ctx.moveTo(-76,3); ctx.lineTo(-58,3); ctx.lineTo(-48,-12-pulse); ctx.lineTo(-36,16+pulse); ctx.lineTo(-24,-5); ctx.lineTo(-14,3); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(14,3); ctx.lineTo(24,-5); ctx.lineTo(36,16+pulse); ctx.lineTo(48,-12-pulse); ctx.lineTo(58,3); ctx.lineTo(76,3); ctx.stroke();
    ctx.strokeStyle = '#66E800'; ctx.lineWidth = 6.5; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(-88,-18); ctx.lineTo(-114,-72); ctx.moveTo(88,-18); ctx.lineTo(114,-72); ctx.stroke();
    ctx.fillStyle = '#B4FF66'; ctx.beginPath(); ctx.arc(-114,-75,9,0,Math.PI*2); ctx.fill();
    ctx.beginPath(); ctx.arc(114,-75,9,0,Math.PI*2); ctx.fill();
    ctx.restore();
  }
  ctx.restore(); // end head

  // === RIGHT ARM (Articulated! Gestures, raises Alien Glasses, or gives animated Thumbs-Up!) ===
  ctx.save();
  ctx.translate(86, 46);
  const rAngle = thumbsUp ? (-2.1 + Math.sin(t*10)*0.12) : (glassesProgress > 0.05 && glassesProgress < 0.85 ? (-2.35 * Math.sin(glassesProgress * Math.PI)) : (armR - Math.sin(t*2.8)*0.05));
  ctx.rotate(rAngle);
  ctx.shadowColor = rimColor; ctx.shadowBlur = 10;
  ctx.fillStyle = '#181C24'; ctx.strokeStyle = '#14141A'; ctx.lineWidth = 5.5;
  ctx.beginPath(); ctx.roundRect(-24, -10, 48, 152, 22); ctx.fill(); ctx.stroke();
  ctx.shadowBlur = 0;
  ctx.fillStyle = '#242A36'; ctx.beginPath(); ctx.roundRect(-27, 120, 54, 24, 10); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#EBB896';
  if (thumbsUp) {
    // Thumb sticking out!
    ctx.beginPath(); ctx.roundRect(-18, 142, 38, 42, 14); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.roundRect(14, 150, 32, 16, 8); ctx.fill(); ctx.stroke();
  } else {
    ctx.beginPath(); ctx.roundRect(-18, 142, 36, 48, 16); ctx.fill(); ctx.stroke();
  }
  ctx.restore();

  ctx.restore();
}

// ===== ARTICULATED SUPPORTING CAST (CRISP 2D FLAT CONTRAST OVER 3D WORLDS!) =====
function drawArticulatedEnzo(ctx, x, y, sc, t, vol, mocking) {
  const bounce = mocking ? Math.abs(Math.sin(t * 14)) * 12 : Math.sin(t * 2.8) * 3;
  ctx.save(); ctx.translate(x, y - bounce); ctx.scale(sc, sc);
  // Soft floor contact shadow anchoring 2D character to 3D wood/tile floor!
  ctx.fillStyle = 'rgba(0,0,0,0.38)';
  ctx.beginPath(); ctx.ellipse(0, 278, 72, 16, 0, 0, Math.PI*2); ctx.fill();
  // Legs + shoes
  ctx.fillStyle = '#A6875B'; ctx.strokeStyle = '#111116'; ctx.lineWidth = 5;
  ctx.beginPath(); ctx.roundRect(-42, 146, 32, 126, 10); ctx.fill(); ctx.stroke();
  ctx.beginPath(); ctx.roundRect(10, 146, 32, 126, 10); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#1C1F26';
  ctx.beginPath(); ctx.ellipse(-28, 274, 22, 10, 0, 0, Math.PI*2); ctx.fill(); ctx.stroke();
  ctx.beginPath(); ctx.ellipse(28, 274, 22, 10, 0, 0, Math.PI*2); ctx.fill(); ctx.stroke();
  // Navy sweater torso + white collar + gold chain
  ctx.fillStyle = '#1E2D52';
  ctx.beginPath(); ctx.roundRect(-62, 10, 124, 148, 30); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#FFFFFF'; ctx.beginPath(); ctx.arc(0, 16, 22, 0, Math.PI); ctx.fill(); ctx.stroke();
  ctx.strokeStyle = '#F4D03F'; ctx.lineWidth = 6;
  ctx.beginPath(); ctx.arc(0, 34, 28, 0.12*Math.PI, 0.88*Math.PI); ctx.stroke();
  // Arms: pointing jabbing when mocking, ARMS CROSSED arrogantly on stage!
  ctx.strokeStyle = '#111116'; ctx.lineWidth = 5;
  if (mocking) {
    ctx.save(); ctx.translate(54, 46); ctx.rotate(-1.45 + Math.sin(t * 16) * 0.22);
    ctx.fillStyle = '#1E2D52'; ctx.beginPath(); ctx.roundRect(-18, -8, 36, 118, 16); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#F7CFB1'; ctx.beginPath(); ctx.roundRect(-12, 106, 26, 36, 10); ctx.fill(); ctx.stroke();
    ctx.restore();
  } else {
    // Arrogant crossed arms across chest!
    ctx.fillStyle = '#253763';
    ctx.beginPath(); ctx.roundRect(-68, 56, 114, 34, 16); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.roundRect(-46, 76, 114, 34, 16); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#F7CFB1';
    ctx.beginPath(); ctx.arc(-50, 92, 14, 0, Math.PI*2); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.arc(52, 72, 14, 0, Math.PI*2); ctx.fill(); ctx.stroke();
  }
  // Neck + Head
  ctx.fillStyle = '#E5B492'; ctx.beginPath(); ctx.roundRect(-18, -24, 36, 40, 10); ctx.fill(); ctx.stroke();
  ctx.save(); ctx.translate(0, -82); ctx.rotate(mocking ? Math.sin(t * 14) * 0.08 : Math.sin(t * 2.5) * 0.03);
  ctx.fillStyle = '#F7CFB1'; ctx.strokeStyle = '#111116'; ctx.lineWidth = 5.5;
  ctx.beginPath(); ctx.arc(0, 0, 82, 0, Math.PI*2); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#F2D35E';
  ctx.beginPath(); ctx.arc(0, -14, 82, Math.PI, 0); ctx.quadraticCurveTo(45,-28,0,-36); ctx.quadraticCurveTo(-45,-26,-82,-14); ctx.fill(); ctx.stroke();
  ctx.strokeStyle = '#111116'; ctx.lineWidth = 5; ctx.lineCap = 'round';
  if (mocking) {
    ctx.beginPath(); ctx.moveTo(-46,-4); ctx.lineTo(-28,-16); ctx.lineTo(-14,-4); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(14,-4); ctx.lineTo(28,-16); ctx.lineTo(46,-4); ctx.stroke();
    const mo = 16 + Math.abs(Math.sin(t * 18)) * 18;
    ctx.fillStyle = '#6E1D26';
    ctx.beginPath(); ctx.moveTo(-30,20); ctx.quadraticCurveTo(0,20+mo,30,20); ctx.closePath(); ctx.fill(); ctx.stroke();
  } else {
    const bl = blinkAmount(t, 0.7);
    [-26,26].forEach(ex=>{
      ctx.fillStyle='#FFFFFF'; ctx.beginPath(); ctx.arc(ex,-4,14,0,Math.PI*2); ctx.fill(); ctx.stroke();
      ctx.save(); ctx.beginPath(); ctx.arc(ex,-4,13,0,Math.PI*2); ctx.clip();
      ctx.fillStyle='#111116'; ctx.beginPath(); ctx.arc(ex+2,-4,6,0,Math.PI*2); ctx.fill();
      const lid = Math.max(0.42, bl);
      ctx.fillStyle='#F7CFB1'; ctx.fillRect(ex-16,-20,32,28*lid);
      ctx.beginPath(); ctx.moveTo(ex-14,-20+28*lid); ctx.lineTo(ex+14,-20+28*lid); ctx.stroke();
      ctx.restore();
      ctx.beginPath(); ctx.arc(ex,-4,14,0,Math.PI*2); ctx.stroke();
    });
    ctx.beginPath(); ctx.moveTo(-20,28); ctx.quadraticCurveTo(0,40,22,24); ctx.stroke();
  }
  ctx.restore();
  ctx.restore();
}

function drawArticulatedKaua(ctx, x, y, sc, t) {
  const jump = Math.abs(Math.sin(t * 7.5)) * 42;
  const pump = Math.sin(t * 15) * 0.22;
  ctx.save(); ctx.translate(x, y - jump); ctx.scale(sc, sc);
  ctx.strokeStyle='#8D5524'; ctx.lineWidth=18; ctx.lineCap='round';
  ctx.beginPath(); ctx.moveTo(-24,132); ctx.lineTo(-28,205); ctx.moveTo(24,132); ctx.lineTo(28,205); ctx.stroke();
  ctx.fillStyle='#2563EB'; ctx.strokeStyle='#111116'; ctx.lineWidth=5;
  ctx.beginPath(); ctx.roundRect(-54,104,108,52,12); ctx.fill(); ctx.stroke();
  [-1, 1].forEach(side => {
    ctx.save(); ctx.translate(side*50, 32); ctx.rotate(side * (-2.35 + pump));
    ctx.fillStyle='#8D5524'; ctx.strokeStyle='#111116'; ctx.lineWidth=5;
    ctx.beginPath(); ctx.roundRect(-14,-8,28,118,14); ctx.fill(); ctx.stroke();
    ctx.restore();
  });
  ctx.fillStyle='#FACC15'; ctx.strokeStyle='#111116'; ctx.lineWidth=5.5;
  ctx.beginPath(); ctx.roundRect(-56,8,112,108,24); ctx.fill(); ctx.stroke();
  ctx.save(); ctx.translate(0, -68); ctx.rotate(Math.sin(t*7.5)*0.08);
  ctx.fillStyle='#8D5524'; ctx.beginPath(); ctx.arc(0,0,70,0,Math.PI*2); ctx.fill(); ctx.stroke();
  ctx.fillStyle='#111116'; ctx.beginPath(); ctx.arc(0,-14,68,Math.PI,0); ctx.fill();
  const bl = blinkAmount(t, 1.1);
  [-22,22].forEach(ex=>{
    ctx.fillStyle='#111116'; ctx.beginPath(); ctx.ellipse(ex,-6,7.5,7.5*(1-bl*0.85),0,0,Math.PI*2); ctx.fill();
  });
  ctx.fillStyle='#6E1D26'; ctx.beginPath(); ctx.moveTo(-28,14); ctx.quadraticCurveTo(0,48,28,14); ctx.closePath(); ctx.fill(); ctx.stroke();
  ctx.restore();
  ctx.restore();
}

function drawArticulatedGhostEnzo(ctx, x, y, sc, t, vol) {
  const shivX = Math.sin(t * 36) * 3.5;
  const shivY = Math.cos(t * 28) * 2.5;
  ctx.save(); ctx.translate(x + shivX, y + shivY); ctx.scale(sc, sc);
  ctx.globalAlpha = 0.78 + Math.sin(t * 7) * 0.08;
  ctx.shadowColor = '#BFD8FF'; ctx.shadowBlur = 18;
  ctx.fillStyle='#24334C'; ctx.strokeStyle='#111116'; ctx.lineWidth=5.5;
  ctx.beginPath(); ctx.moveTo(-98,250); ctx.bezierCurveTo(-102,95,-68,26,0,26); ctx.bezierCurveTo(68,26,102,95,98,250); ctx.closePath(); ctx.fill(); ctx.stroke();
  ctx.fillStyle='#CBD5E1'; ctx.beginPath(); ctx.roundRect(-22,-32,44,64,12); ctx.fill(); ctx.stroke();
  ctx.save(); ctx.translate(0, -108); ctx.rotate(Math.sin(t * 12) * 0.04);
  ctx.fillStyle='#E8EEF5'; ctx.beginPath(); ctx.arc(0,0,98,0,Math.PI*2); ctx.fill(); ctx.stroke();
  ctx.fillStyle='#94A3B8';
  ctx.beginPath(); ctx.arc(-92,-24,24,0,Math.PI*2); ctx.fill(); ctx.stroke();
  ctx.beginPath(); ctx.arc(92,-24,24,0,Math.PI*2); ctx.fill(); ctx.stroke();
  const dx = Math.sin(t * 9) * 3;
  [-36, 36].forEach(ex=>{
    ctx.fillStyle='#FFFFFF'; ctx.beginPath(); ctx.arc(ex,-8,25,0,Math.PI*2); ctx.fill(); ctx.stroke();
    ctx.fillStyle='#111116'; ctx.beginPath(); ctx.arc(ex+dx,-8,4.8,0,Math.PI*2); ctx.fill();
  });
  const mh = 12 + vol * 24;
  ctx.fillStyle='#6E1D26'; ctx.beginPath(); ctx.ellipse(0, 44, 22, mh, 0, 0, Math.PI*2); ctx.fill(); ctx.stroke();
  ctx.restore();
  ctx.globalAlpha = 1;
  ctx.restore();
}

function drawArticulatedJairGhost(ctx, x, y, sc, t, localT) {
  // Full 2D upper-body ghost rising cleanly OUT of the real 3D wool coat on the leather armchair!
  const rise = Math.min(85, localT * 22);
  const fade = Math.max(0.18, 0.88 - localT * 0.14);
  ctx.save(); ctx.translate(x + Math.sin(t * 2.2) * 6, y - rise); ctx.scale(sc, sc);
  ctx.globalAlpha = fade;
  ctx.shadowColor = '#DBEAFE'; ctx.shadowBlur = 18;
  ctx.strokeStyle = '#1E293B'; ctx.lineWidth = 4.5;
  // Translucent 2D shoulders & cardigan fading softly at waist into the real 3D coat!
  const tg = ctx.createLinearGradient(0, 58, 0, 210);
  tg.addColorStop(0, 'rgba(148,163,184,0.88)'); tg.addColorStop(0.7, 'rgba(148,163,184,0.45)'); tg.addColorStop(1, 'rgba(148,163,184,0)');
  ctx.fillStyle = tg;
  ctx.beginPath(); ctx.moveTo(-78, 200); ctx.bezierCurveTo(-82, 102, -52, 62, 0, 62); ctx.bezierCurveTo(52, 62, 82, 102, 78, 200); ctx.closePath();
  ctx.fill(); ctx.stroke();
  // Gently waving ghostly goodbye arm!
  ctx.save(); ctx.translate(68, 92); ctx.rotate(-2.1 + Math.sin(t * 6) * 0.25);
  ctx.fillStyle = 'rgba(148,163,184,0.75)';
  ctx.beginPath(); ctx.roundRect(-14, -6, 28, 92, 14); ctx.fill(); ctx.stroke();
  ctx.fillStyle = 'rgba(226,232,240,0.88)';
  ctx.beginPath(); ctx.arc(0, 92, 16, 0, Math.PI*2); ctx.fill(); ctx.stroke();
  ctx.restore();
  // Elderly 2D head with gentle peaceful smile & blinking eyes
  ctx.fillStyle = '#E2EAF4';
  ctx.beginPath(); ctx.arc(0, 0, 74, 0, Math.PI*2); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#94A3B8';
  ctx.beginPath(); ctx.arc(-70, -14, 20, 0, Math.PI*2); ctx.fill(); ctx.stroke();
  ctx.beginPath(); ctx.arc(70, -14, 20, 0, Math.PI*2); ctx.fill(); ctx.stroke();
  [-24, 24].forEach(ex=>{
    ctx.fillStyle = '#FFFFFF'; ctx.beginPath(); ctx.arc(ex, -6, 15, 0, Math.PI*2); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#1E293B'; ctx.beginPath(); ctx.arc(ex, -6, 4.5, 0, Math.PI*2); ctx.fill();
  });
  ctx.beginPath(); ctx.moveTo(-18, 26); ctx.quadraticCurveTo(0, 38, 18, 26); ctx.stroke();
  ctx.globalAlpha = 1;
  ctx.restore();
}

function drawArticulatedChoir(ctx, w, h, t) {
  [-250, -140, 140, 250].forEach((ox, i) => {
    const sway = Math.sin(t * 4.5 + i * 0.85) * 0.06;
    const open = 10 + Math.abs(Math.sin(t * 10 + i * 1.4)) * 13;
    ctx.save(); ctx.translate(w/2 + ox, h*0.64); ctx.rotate(sway); ctx.scale(0.72, 0.72);
    // Floor contact shadow on 3D wood stage
    ctx.fillStyle = 'rgba(0,0,0,0.34)';
    ctx.beginPath(); ctx.ellipse(0, 224, 62, 14, 0, 0, Math.PI*2); ctx.fill();
    // Shoes
    ctx.fillStyle = '#1C1F26'; ctx.strokeStyle = '#111116'; ctx.lineWidth = 4.5;
    ctx.beginPath(); ctx.ellipse(-22, 222, 18, 9, 0, 0, Math.PI*2); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.ellipse(22, 222, 18, 9, 0, 0, Math.PI*2); ctx.fill(); ctx.stroke();
    // Rounded natural choir robe with shoulders & sleeves!
    ctx.fillStyle = '#9E1B24'; ctx.strokeStyle = '#111116'; ctx.lineWidth = 5;
    ctx.beginPath(); ctx.moveTo(-64, 218); ctx.bezierCurveTo(-68, 90, -56, 12, 0, 12); ctx.bezierCurveTo(56, 12, 68, 90, 64, 218); ctx.closePath(); ctx.fill(); ctx.stroke();
    // White choir collar
    ctx.fillStyle = '#F8FAFC'; ctx.beginPath(); ctx.moveTo(-26, 14); ctx.lineTo(0, 44); ctx.lineTo(26, 14); ctx.closePath(); ctx.fill(); ctx.stroke();
    // Bent arms + hands holding open songbook!
    ctx.fillStyle = '#8A161E';
    ctx.beginPath(); ctx.roundRect(-72, 46, 36, 76, 16); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.roundRect(36, 46, 36, 76, 16); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#F2E7CE';
    ctx.beginPath(); ctx.moveTo(-48, 86); ctx.lineTo(0, 96); ctx.lineTo(48, 86); ctx.lineTo(44, 152); ctx.lineTo(0, 160); ctx.lineTo(-44, 152); ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(0, 96); ctx.lineTo(0, 160); ctx.stroke();
    ctx.fillStyle = '#F7CFB1';
    ctx.beginPath(); ctx.arc(-46, 118, 12, 0, Math.PI*2); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.arc(46, 118, 12, 0, Math.PI*2); ctx.fill(); ctx.stroke();
    // Head + hair + singing mouth!
    ctx.fillStyle = '#F7CFB1'; ctx.beginPath(); ctx.arc(0, -58, 64, 0, Math.PI*2); ctx.fill(); ctx.stroke();
    ctx.fillStyle = ['#5C3A21','#2B1B14','#D4A017','#3E2723'][i];
    ctx.beginPath(); ctx.arc(0, -70, 64, Math.PI, 0); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.arc(-20, -60, 10, 0.15*Math.PI, 0.85*Math.PI); ctx.stroke();
    ctx.beginPath(); ctx.arc(20, -60, 10, 0.15*Math.PI, 0.85*Math.PI); ctx.stroke();
    ctx.fillStyle = '#6E1D26'; ctx.beginPath(); ctx.ellipse(0, -24, 14, open, 0, 0, Math.PI*2); ctx.fill(); ctx.stroke();
    ctx.restore();
  });
}

window.renderV4Frame = function(sc, t, localT, sdur, vol) {
  const c = document.getElementById('c'), ctx = c.getContext('2d'), w = 768, h = 1376;
  const { p, speed, cfg } = evalVel(sc.vel, localT);

  // Velocity-driven squash & stretch (conserving volume!)
  const stretch = Math.min(0.16, speed * 0.042);
  const sx = 1 + stretch * (cfg.slideX ? 1 : -0.5);
  const sy = 1 / sx;
  const followLag = Math.min(16, speed * 4.2) * (cfg.slideX ? -1 : 1);
  const slideX = cfg.slideX ? cfg.slideX * (1 - p) : 0;

  const dec = Math.exp(-4.8 * localT);
  const shX = cfg.shake ? Math.sin(localT * 68) * cfg.shake * dec : 0;
  const shY = cfg.shake ? Math.cos(localT * 58) * cfg.shake * dec : 0;

  // 2-frame Impact Frame
  if (cfg.impact && localT < 0.075) {
    ctx.fillStyle='#050608'; ctx.fillRect(0,0,w,h);
    ctx.fillStyle='#66E800';
    for(let i=0;i<14;i++){
      ctx.save(); ctx.translate(w/2,h*0.48); ctx.rotate(i*Math.PI/7);
      ctx.beginPath(); ctx.moveTo(55,0); ctx.lineTo(540,-24); ctx.lineTo(540,24); ctx.closePath(); ctx.fill();
      ctx.restore();
    }
    return c.toDataURL('image/jpeg', 0.91).split(',')[1];
  }

  // ===== LAYER 1: REAL 3D TEXTURED EMPTY BACKGROUND WITH 0.35x CAMERA PARALLAX! =====
  const bgZoom = 1.06 + (sc.vel === 'VEL-04' ? (localT / Math.max(1, sdur)) * 0.08 : (1 - p) * 0.05);
  const bgPanX = -slideX * 0.32 + Math.sin(t * 0.9) * 8;
  ctx.save();
  ctx.translate(w/2 + shX*0.5 + bgPanX, h/2 + shY*0.5);
  ctx.scale(bgZoom, bgZoom);
  const bgIm = BGS[sc.bg];
  if (bgIm) ctx.drawImage(bgIm, -w/2, -h/2, w, h);
  ctx.restore();

  if (sc.fx === 'rain_green' || sc.fx === 'ufo_abduction') {
    ctx.fillStyle='rgba(6, 28, 16, 0.38)'; ctx.fillRect(0,0,w,h);
  }
  if (sc.fx === 'alien_aura') {
    ctx.fillStyle='rgba(4, 12, 8, 0.52)'; ctx.fillRect(0,0,w,h);
  }

  // ===== LAYER 2: REAL ARTICULATED 2D ANIMATED CHARACTER RIGS AT 1.0x PARALLAX! =====
  ctx.save();
  ctx.translate(shX, shY);

  if (sc.actor === 'zanolini') {
    drawArticulatedZanolini(ctx, w*0.50 + slideX, h*0.64, 1.12, {
      t, localT, vol, expr: 'calm', lookX: Math.sin(t*1.3)*0.4, armL: 0.08, armR: -0.08,
      rimColor: '#FFE082', sx, sy, followLag
    });
  } else if (sc.actor === 'jair_fade') {
    drawArticulatedJairGhost(ctx, w*0.51, h*0.44, 0.92, t, localT);
  } else if (sc.actor === 'kaua_jump') {
    drawArticulatedKaua(ctx, w*0.50 + slideX*0.5, h*0.65, 0.98, t);
  } else if (sc.actor === 'enzo_choir') {
    drawArticulatedChoir(ctx, w, h, t);
    drawArticulatedEnzo(ctx, w*0.50, h*0.64, 1.02, t, vol, false);
  } else if (sc.actor === 'bully_duo') {
    drawArticulatedEnzo(ctx, w*0.26 - slideX*0.35, h*0.65, 0.92, t, vol, true);
    drawArticulatedZanolini(ctx, w*0.72 + slideX*0.5, h*0.63, 0.98, {
      t, localT, vol: 0.02, expr: 'deadpan', lookX: -0.65, lookY: 0,
      rimColor: '#FFF3C4', sx, sy, followLag
    });
  } else if (sc.actor === 'zanolini_close_robe') {
    drawArticulatedZanolini(ctx, w*0.50, h*0.58, 1.38, {
      t, localT, vol, expr: 'deadpan', lookX: 0, lookY: 0, robeGlow: true,
      rimColor: '#66E800', sx, sy, followLag
    });
  } else if (sc.actor === 'zanolini_shock') {
    drawArticulatedZanolini(ctx, w*0.50, h*0.68, 1.38, {
      t, localT, vol, expr: 'shock', lookX: Math.sin(t*18)*0.3, lookY: -0.85, robeGlow: true,
      armL: 0.45, armR: -0.45, rimColor: '#66E800', sx, sy, followLag
    });
    // Crackling white anime lightning!
    ctx.strokeStyle='#FFFFFF'; ctx.shadowColor='#66E800'; ctx.shadowBlur=16; ctx.lineWidth=5;
    const j = Math.sin(t*45)*18;
    ctx.beginPath(); ctx.moveTo(150,260); ctx.lineTo(235+j,410); ctx.lineTo(205,430); ctx.lineTo(270-j,560); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(610,250); ctx.lineTo(525-j,405); ctx.lineTo(555,425); ctx.lineTo(490+j,550); ctx.stroke();
    ctx.shadowBlur=0;
  } else if (sc.actor === 'enzo_ghost') {
    drawArticulatedGhostEnzo(ctx, w*0.49, h*0.64, 1.24, t, vol);
  } else if (sc.actor === 'zanolini_door') {
    drawArticulatedZanolini(ctx, w*0.50 + slideX*0.6, h*0.64, 1.16, {
      t, localT, vol, expr: 'warm', lookX: 0, lookY: 0, robeGlow: true,
      rimColor: '#66E800', sx, sy, followLag
    });
  } else if (sc.actor === 'zanolini_put_glasses') {
    // Hand literally raises the Neon Alien Glasses onto Zanolini's face smoothly!
    const gp = Math.min(1, Math.max(0, (localT - 0.18) / 0.55));
    drawArticulatedZanolini(ctx, w*0.50, h*0.66, 1.36, {
      t, localT, vol, expr: 'alien_reveal', glassesProgress: gp, robeGlow: true,
      rimColor: '#66E800', sx, sy, followLag
    });
  } else if (sc.actor === 'zanolini_abduct') {
    // UFO + volumetric tractor beam lifting Zanolini upward while giving animated thumbs-up!
    const uy = 210 + Math.sin(t*5)*10;
    const bg = ctx.createLinearGradient(w/2, uy+35, w/2, h);
    bg.addColorStop(0,'rgba(102,232,0,0.58)'); bg.addColorStop(1,'rgba(102,232,0,0.06)');
    ctx.fillStyle=bg;
    ctx.beginPath(); ctx.moveTo(w/2-95,uy+32); ctx.lineTo(w/2+95,uy+32); ctx.lineTo(w/2+310,h); ctx.lineTo(w/2-310,h); ctx.closePath(); ctx.fill();
    // Hovering UFO
    ctx.save(); ctx.translate(w/2, uy);
    ctx.shadowColor='#66E800'; ctx.shadowBlur=32;
    ctx.fillStyle='#1E293B'; ctx.strokeStyle='#14141A'; ctx.lineWidth=6;
    ctx.beginPath(); ctx.ellipse(0,20,210,52,0,0,Math.PI*2); ctx.fill(); ctx.stroke();
    ctx.fillStyle='#66E800'; ctx.beginPath(); ctx.arc(0,2,82,Math.PI,0); ctx.closePath(); ctx.fill(); ctx.stroke();
    for(let k=-3;k<=3;k++){
      ctx.fillStyle=((k+Math.floor(t*12))%2===0)?'#E2FFAE':'#66E800';
      ctx.beginPath(); ctx.arc(k*50,24,11,0,Math.PI*2); ctx.fill();
    }
    ctx.restore();

    const liftY = h*0.69 - Math.min(180, localT * 32);
    drawArticulatedZanolini(ctx, w*0.50, liftY, 0.96, {
      t, localT, vol, expr: 'warm', glassesProgress: 1.0, thumbsUp: true, robeGlow: true,
      rimColor: '#66E800', sx, sy, followLag: Math.sin(t*4)*6, headTilt: Math.sin(t*3)*0.07
    });
  }
  ctx.restore();

  // ===== LAYER 3: FOREGROUND ATMOSPHERIC FX (RAIN / CONFETTI / NOTES / SPARKLES) =====
  if (sc.fx === 'rain' || sc.fx === 'rain_green' || sc.fx === 'ufo_abduction') {
    ctx.strokeStyle = sc.fx==='rain' ? 'rgba(200,230,255,0.44)' : 'rgba(170,255,195,0.38)';
    ctx.lineWidth = 2.6;
    for(let i=0;i<110;i++){
      const rx=(i*83+t*145)%(w+120)-60, ry=(i*137+t*880)%(h+120)-60;
      ctx.beginPath(); ctx.moveTo(rx,ry); ctx.lineTo(rx-14,ry+48); ctx.stroke();
    }
  }
  if (sc.fx === 'confetti' || sc.fx === 'sparkles' || sc.fx === 'dust') {
    for(let i=0;i<36;i++){
      ctx.fillStyle = sc.fx==='dust' ? 'rgba(255,248,220,0.5)' : ['#FFE600','#FFFFFF','#66E800','#60A5FA'][i%4];
      const px=(i*71+t*(sc.fx==='dust'?12:35))%w, py=(i*119+t*(sc.fx==='dust'?-24:140)+h)%h;
      ctx.beginPath(); ctx.arc(px,py,sc.fx==='dust'?3:4.5,0,Math.PI*2); ctx.fill();
    }
  }
  if (sc.fx === 'notes') {
    ctx.font = 'bold 42px sans-serif'; ctx.fillStyle = '#FFE066';
    for(let i=0;i<8;i++){
      const nx = 90 + i*85 + Math.sin(t*3+i)*18;
      const ny = (h*0.48 - ((t*85 + i*70)%240));
      ctx.fillText(i%2===0 ? '♪' : '♫', nx, ny);
    }
  }

  // ===== LAYER 4: FLOATING ANIMATED LIFE COUNTER + COMPACT @historiasdertr CAPTION =====
  if (sc.counter) {
    const cPop = cubicBezier(0.34, 1.56, 0.64, 1.0, Math.min(1, localT / 0.34));
    let txt = sc.counter;
    if (txt === 'RISING') {
      const val = Math.floor(42000 + Math.pow(Math.min(1, localT / Math.max(1, sdur)), 1.5) * 957999);
      txt = val.toLocaleString('pt-BR');
    }
    const cyC = sc.actor === 'zanolini_abduct' ? 0.11 : 0.17;
    const cxC = sc.actor === 'bully_duo' ? 0.72 : 0.50;
    ctx.save(); ctx.translate(cxC*w, cyC*h - Math.sin(t*4)*8); ctx.scale(cPop, cPop);
    if (sc.cStyle === 'red_badge') {
      ctx.shadowColor='rgba(201,36,43,0.7)'; ctx.shadowBlur=20;
      ctx.fillStyle='#C9242B'; ctx.strokeStyle='#14141A'; ctx.lineWidth=6;
      ctx.beginPath(); ctx.arc(0,0,50,0,Math.PI*2); ctx.fill(); ctx.stroke();
      ctx.shadowBlur=0;
      ctx.fillStyle='rgba(255,255,255,0.35)'; ctx.beginPath(); ctx.ellipse(-16,-18,12,6,-0.5,0,Math.PI*2); ctx.fill();
      ctx.font='900 54px Impact, Arial Black, sans-serif'; ctx.textAlign='center';
      ctx.fillStyle='#FFFFFF'; ctx.fillText(txt, 0, 20);
    } else {
      const col = sc.cStyle==='neon' ? '#66E800' : (sc.cStyle==='blue' ? '#60A5FA' : '#FFE066');
      ctx.shadowColor=col; ctx.shadowBlur=24;
      ctx.font='900 72px Impact, Arial Black, sans-serif'; ctx.textAlign='center';
      ctx.lineWidth=12; ctx.strokeStyle='#14141A';
      ctx.strokeText(txt, 0, 0); ctx.fillStyle=col; ctx.fillText(txt, 0, 0);
    }
    ctx.restore();
  }

  // Compact centered caption
  const capPop = cubicBezier(0.22, 1.0, 0.36, 1.0, Math.min(1, localT / 0.20));
  ctx.save(); ctx.translate(w/2, h*0.80); ctx.scale(0.92 + 0.08*capPop, 0.92 + 0.08*capPop);
  ctx.font='900 40px Impact, Arial Black, sans-serif'; ctx.textAlign='center';
  ctx.lineWidth=11; ctx.strokeStyle='#000000';
  ctx.strokeText(sc.cap, 0, 0);
  ctx.fillStyle = sc.cStyle==='neon' ? '#B4FF66' : '#FFE600';
  ctx.fillText(sc.cap, 0, 0);
  ctx.restore();

  return c.toDataURL('image/jpeg', 0.91).split(',')[1];
};
</script>
</body>
</html>"""


async def gen_audio():
    for sc in SCENES:
        out_mp3 = TMP_AUDIO / f"sc_{sc['id']:02d}.mp3"
        comm = edge_tts.Communicate(sc["text"], voice="pt-BR-AntonioNeural", rate="+18%")
        await comm.save(str(out_mp3))


def probe_dur(p: Path) -> float:
    return float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(p),
    ], text=True).strip())


def compute_rms_envelope(mp3_path: Path, fps: int = 24) -> list[float]:
    """Decode MP3 to 8kHz mono s16le PCM and compute normalized per-frame RMS loudness for real lip-sync!"""
    sr = 8000
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(mp3_path),
        "-f", "s16le", "-ac", "1", "-ar", str(sr), "-",
    ])
    n_samples = len(raw) // 2
    samples = struct.unpack(f"<{n_samples}h", raw)
    spf = sr // fps
    rms_list = []
    for i in range(0, n_samples, spf):
        chunk = samples[i : i + spf]
        if not chunk:
            break
        mean_sq = sum(s * s for s in chunk) / len(chunk)
        rms = (mean_sq ** 0.5) / 32768.0
        rms_list.append(min(1.0, rms * 4.2))
    return rms_list or [0.0]


def main():
    asyncio.run(gen_audio())
    durs, rms_per_scene, lines = [], [], []
    fps = 24
    for sc in SCENES:
        mp3 = TMP_AUDIO / f"sc_{sc['id']:02d}.mp3"
        durs.append(probe_dur(mp3))
        rms_per_scene.append(compute_rms_envelope(mp3, fps=fps))
        lines.append(f"file '{mp3.as_posix()}'")

    concat_txt = TMP_AUDIO / "concat.txt"
    concat_txt.write_text("\n".join(lines))
    full_audio = OUT_DIR / "ep04_zanolini_animado_v4.mp3"
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
        "-i", str(concat_txt), "-c:a", "libmp3lame", "-b:a", "128k", str(full_audio),
    ], check=True)
    total_dur = sum(durs)
    print(f"V4 Synced audio + lip-sync RMS computed: {total_dur:.2f}s across {len(SCENES)} scenes.")

    bg_map = {}
    for jpg in sorted(BG_DIR.glob("*.jpg")):
        bg_map[jpg.name] = "data:image/jpeg;base64," + base64.b64encode(jpg.read_bytes()).decode("ascii")

    html_path = STUDIO / "scripts" / "_stage_v4.html"
    html_path.write_text(STAGE_HTML)
    out_mp4 = OUT_DIR / "ep04_zanolini_animado_v4.mp4"

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 768, "height": 1376})
        page.goto(html_path.as_uri())
        loaded = page.evaluate("(m) => window.loadBgs(m)", bg_map)
        print(f"Loaded {loaded} clean 3D textured backgrounds.")

        cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-f", "image2pipe", "-vcodec", "mjpeg", "-r", str(fps), "-i", "-",
            "-i", str(full_audio),
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast", "-crf", "19",
            "-c:a", "aac", "-b:a", "128k", "-shortest",
            str(out_mp4),
        ]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        global_t = 0.0
        for sc, sdur, rms_env in zip(SCENES, durs, rms_per_scene):
            n_frames = max(1, round(sdur * fps))
            for f in range(n_frames):
                local_t = f / fps
                vol = rms_env[min(f, len(rms_env) - 1)]
                b64 = page.evaluate(
                    "([sc, t, lt, sd, v]) => window.renderV4Frame(sc, t, lt, sd, v)",
                    [sc, global_t, local_t, sdur, vol],
                )
                proc.stdin.write(base64.b64decode(b64))
                global_t += 1.0 / fps
        proc.stdin.close()
        proc.wait()
        if proc.returncode != 0:
            raise RuntimeError("ffmpeg V4 failed!")
        browser.close()

    html_path.unlink(missing_ok=True)
    print(f"RENDERED V4 ANIMATED: {out_mp4} ({total_dur:.2f}s, {out_mp4.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
