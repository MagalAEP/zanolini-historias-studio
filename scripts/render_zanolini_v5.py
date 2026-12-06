#!/usr/bin/env python3
"""
Zanolini Studio — V5 HIGH-RETENTION MASTER ("O Segredo do Roupão de ET")
Upgrades over V4:
- 25 dynamic rapid cuts (~2.0-2.6s/cut) matching @historiasdertr high-retention pacing!
- Fixed Scene 2 -> Split into 3 matched beats:
    * Scene 2 (Happy +1 gain in Zanolini's room)
    * Scene 3 (Cut to 3D Asylum: Seu Jair solid with counter ticking 3 -> 2 -> 1 -> 0)
    * Scene 4 (Close-up 3D armchair: Seu Jair dissolves into sparkles leaving empty wool coat)
- Dynamic engaging PT-BR storyteller voice: per-scene pitch & rate emotional acting
  + YouTube storyteller broadcast EQ/compression + subtle procedural SFX (pop, whoosh, bass impact).
- Sharp 2D flat cel-shaded articulated rigs over seamless 3D realistic background plates.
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
TMP_AUDIO = OUT_DIR / "_ep04_v5_audio"
OUT_DIR.mkdir(parents=True, exist_ok=True)
TMP_AUDIO.mkdir(parents=True, exist_ok=True)

# 25 rapid high-retention scenes with per-scene emotional voice prosody (rate & pitch) + SFX cues!
SCENES = [
    {"id": 1, "bg": "bg01_bedroom_3d.jpg", "vel": "VEL-01", "actor": "zanolini", "zoom": 1.04, "expr": "calm",
     "fx": "sparkles", "counter": "+1", "cStyle": "gold", "cap": "SÓ VIVE SE FALAM SEU NOME",
     "rate": "+22%", "pitch": "+4Hz", "sfx": "whoosh",
     "text": "Nesse mundo, você só vive enquanto alguém fala o seu nome!"},

    {"id": 2, "bg": "bg01_bedroom_3d.jpg", "vel": "VEL-02", "actor": "zanolini_happy_close", "zoom": 1.24, "expr": "warm",
     "fx": "sparkles", "counter": "+1", "cStyle": "gold", "cap": "CADA VEZ = MAIS 1 DIA!",
     "rate": "+24%", "pitch": "+6Hz", "sfx": "pop",
     "text": "Cada vez que falam, você ganha mais um dia de vida!"},

    {"id": 3, "bg": "bg05_asylum_3d.jpg", "vel": "VEL-04", "actor": "jair_countdown", "zoom": 1.02, "expr": "sad",
     "fx": "dust", "counter": "COUNTDOWN", "cStyle": "red_badge", "cap": "MAS QUANDO PARAM...",
     "rate": "+4%", "pitch": "-5Hz", "sfx": "whoosh",
     "text": "Mas quando param de falar..."},

    {"id": 4, "bg": "bg05_asylum_3d.jpg", "vel": "VEL-04", "actor": "jair_dissolve", "zoom": 1.18, "expr": "peaceful",
     "fx": "dust", "counter": "0", "cStyle": "red_badge", "cap": "SÓ SOBRA O CASACO!",
     "rate": "+2%", "pitch": "-6Hz", "sfx": "drop",
     "text": "só sobra o casaco vazio na cadeira."},

    {"id": 5, "bg": "bg03_stadium_3d.jpg", "vel": "VEL-01", "actor": "kaua_jump", "zoom": 1.00, "expr": "happy",
     "fx": "confetti", "counter": "182.500", "cStyle": "blue", "cap": "ATACANTE KAUÃ!",
     "rate": "+24%", "pitch": "+5Hz", "sfx": "whoosh",
     "text": "O atacante Kauã escuta um estádio inteiro gritar o nome dele!"},

    {"id": 6, "bg": "bg03_stadium_3d.jpg", "vel": "VEL-02", "actor": "kaua_close", "zoom": 1.28, "expr": "happy",
     "fx": "confetti", "counter": "500 ANOS", "cStyle": "blue", "cap": "500 ANOS GARANTIDOS!",
     "rate": "+26%", "pitch": "+7Hz", "sfx": "pop",
     "text": "Quinhentos anos garantidos!"},

    {"id": 7, "bg": "bg06_stage_3d.jpg", "vel": "VEL-05", "actor": "enzo_solo", "zoom": 1.18, "expr": "smug",
     "fx": "sparkles", "counter": "R$ 2M", "cStyle": "gold", "cap": "NOMES EM LEILÃO!",
     "rate": "+20%", "pitch": "+3Hz", "sfx": "drop",
     "text": "Por isso, os ricos compram os melhores nomes em leilão!"},

    {"id": 8, "bg": "bg06_stage_3d.jpg", "vel": "VEL-02", "actor": "enzo_choir", "zoom": 1.00, "expr": "smug",
     "fx": "notes", "counter": "42.000", "cStyle": "gold", "cap": "CORAL PRO ENZO!",
     "rate": "+22%", "pitch": "+4Hz", "sfx": "whoosh",
     "text": "O pai do Enzo pagava um coral inteiro pra cantar o nome dele o dia todo!"},

    {"id": 9, "bg": "bg02_school_3d.jpg", "vel": "VEL-01", "actor": "zanolini_school_solo", "zoom": 1.06, "expr": "deadpan",
     "fx": "none", "counter": "1", "cStyle": "red_badge", "cap": "E TINHA O ZANOLINI...",
     "rate": "+12%", "pitch": "-2Hz", "sfx": "whoosh",
     "text": "E lá no fundo da sala... tinha o Zanolini."},

    {"id": 10, "bg": "bg01_bedroom_3d.jpg", "vel": "VEL-02", "actor": "zanolini_close_robe", "zoom": 1.28, "expr": "deadpan",
     "fx": "robe_glow", "counter": "", "cStyle": "none", "cap": "O ROUPÃO DE ET!",
     "rate": "+22%", "pitch": "+5Hz", "sfx": "pop",
     "text": "Ele nunca tirava um roupão preto esquisito, cheio de ET verde!"},

    {"id": 11, "bg": "bg02_school_3d.jpg", "vel": "VEL-01", "actor": "enzo_mock_close", "zoom": 1.24, "expr": "mock",
     "fx": "none", "counter": "", "cStyle": "none", "cap": "'ESQUISITO DO ROUPÃO DE ET!'",
     "rate": "+26%", "pitch": "+8Hz", "sfx": "whoosh",
     "text": "O Enzo zoava todo dia: sai daqui, esquisito do roupão de ET!"},

    {"id": 12, "bg": "bg02_school_3d.jpg", "vel": "VEL-02", "actor": "bully_duo", "zoom": 1.02, "expr": "deadpan",
     "fx": "sparkles", "counter": "+1", "cStyle": "gold", "cap": "NINGUÉM VAI LEMBRAR!",
     "rate": "+20%", "pitch": "+2Hz", "sfx": "pop",
     "text": "Ninguém nunca vai lembrar de você!"},

    {"id": 13, "bg": "bg01_bedroom_3d.jpg", "vel": "VEL-04", "actor": "zanolini_dark", "zoom": 1.08, "expr": "deadpan",
     "fx": "dark_mood", "counter": "1", "cStyle": "red_badge", "cap": "DEVIA TER SUMIDO...",
     "rate": "+8%", "pitch": "-4Hz", "sfx": "none",
     "text": "Pela regra, o Zanolini devia ter sumido no primeiro mês."},

    {"id": 14, "bg": "bg01_bedroom_3d.jpg", "vel": "VEL-03", "actor": "zanolini_shock", "zoom": 1.18, "expr": "shock",
     "fx": "power_lightning", "counter": "RISING1", "cStyle": "neon", "cap": "MAS NÃO PARAVA DE SUBIR!",
     "rate": "+24%", "pitch": "+6Hz", "sfx": "drop",
     "text": "Só que o número em cima da cabeça dele não parava de subir!"},

    {"id": 15, "bg": "bg03_stadium_3d.jpg", "vel": "VEL-05", "actor": "zanolini_shock_super", "zoom": 1.28, "expr": "shock",
     "fx": "power_lightning", "counter": "RISING2", "cStyle": "neon", "cap": "PASSOU ENZO E KAUÃ!!",
     "rate": "+28%", "pitch": "+8Hz", "sfx": "drop",
     "text": "Passou o Enzo, passou o Kauã, e nenhum médico conseguia explicar!"},

    {"id": 16, "bg": "bg04_rainy_door_3d.jpg", "vel": "VEL-04", "actor": "clock80", "zoom": 1.04, "expr": "none",
     "fx": "rain", "counter": "80 ANOS", "cStyle": "gold", "cap": "80 ANOS DEPOIS...",
     "rate": "+4%", "pitch": "-6Hz", "sfx": "drop",
     "text": "Oitenta anos depois, a turma inteira já tinha sumido."},

    {"id": 17, "bg": "bg06_stage_3d.jpg", "vel": "VEL-04", "actor": "enzo_ghost_mid", "zoom": 1.06, "expr": "ghost_shock",
     "fx": "dark_mood", "counter": "1", "cStyle": "red_badge", "cap": "O CORAL PAROU...",
     "rate": "+8%", "pitch": "-5Hz", "sfx": "whoosh",
     "text": "O dinheiro acabou, e o coral do Enzo parou de cantar."},

    {"id": 18, "bg": "bg04_rainy_door_3d.jpg", "vel": "VEL-05", "actor": "enzo_ghost", "zoom": 1.18, "expr": "ghost_shock",
     "fx": "rain", "counter": "0", "cStyle": "red_badge", "cap": "BATEU NA ÚLTIMA PORTA!",
     "rate": "+18%", "pitch": "+2Hz", "sfx": "drop",
     "text": "Quase transparente, na chuva, ele bateu na porta do único colega vivo!"},

    {"id": 19, "bg": "bg04_rainy_door_3d.jpg", "vel": "VEL-01", "actor": "zanolini_door", "zoom": 1.04, "expr": "warm",
     "fx": "rain_green", "counter": "∞", "cStyle": "neon", "cap": "NÃO ENVELHECEU UM DIA!",
     "rate": "+20%", "pitch": "+4Hz", "sfx": "whoosh",
     "text": "A porta abriu... e o Zanolini não tinha envelhecido um único dia!"},

    {"id": 20, "bg": "bg04_rainy_door_3d.jpg", "vel": "VEL-02", "actor": "zanolini_close_robe", "zoom": 1.32, "expr": "warm",
     "fx": "rain_green", "counter": "∞", "cStyle": "neon", "cap": "O MESMO ROUPÃO DE ET!",
     "rate": "+22%", "pitch": "+5Hz", "sfx": "pop",
     "text": "Usando exatamente o mesmo roupão de ET!"},

    {"id": 21, "bg": "bg04_rainy_door_3d.jpg", "vel": "VEL-02", "actor": "enzo_ghost", "zoom": 1.32, "expr": "ghost_shock",
     "fx": "rain", "counter": "0", "cStyle": "red_badge", "cap": "'QUAL É O SEGREDO?!'",
     "rate": "+16%", "pitch": "+4Hz", "sfx": "whoosh",
     "text": "O Enzo gelou: por favor... qual é o seu segredo?!"},

    {"id": 22, "bg": "bg01_bedroom_3d.jpg", "vel": "VEL-03", "actor": "zanolini_put_glasses", "zoom": 1.24, "expr": "alien_reveal",
     "fx": "alien_aura", "counter": "∞", "cStyle": "neon", "cap": "BOTOU OS ÓCULOS DE ET!!",
     "rate": "+20%", "pitch": "+4Hz", "sfx": "drop",
     "text": "O Zanolini ajeitou o roupão, colocou os óculos verdes e sorriu..."},

    {"id": 23, "bg": "bg01_bedroom_3d.jpg", "vel": "VEL-05", "actor": "zanolini_glasses_close", "zoom": 1.36, "expr": "alien_reveal",
     "fx": "alien_aura", "counter": "∞", "cStyle": "neon", "cap": "É O MEU UNIFORME!!",
     "rate": "+18%", "pitch": "-2Hz", "sfx": "drop",
     "text": "Segredo? Isso não é fantasia... é o meu uniforme!"},

    {"id": 24, "bg": "bg04_rainy_door_3d.jpg", "vel": "VEL-05", "actor": "zanolini_abduct", "zoom": 1.00, "expr": "warm",
     "fx": "ufo_abduction", "counter": "∞", "cStyle": "neon", "cap": "O MUNDO TODO FALA ET!",
     "rate": "+24%", "pitch": "+6Hz", "sfx": "whoosh",
     "text": "Eu nunca fui desse planeta. E todo santo dia o mundo inteiro fala ET!"},

    {"id": 25, "bg": "bg04_rainy_door_3d.jpg", "vel": "VEL-02", "actor": "zanolini_abduct_end", "zoom": 1.08, "expr": "warm",
     "fx": "ufo_abduction", "counter": "∞", "cStyle": "neon", "cap": "ATÉ A PRÓXIMA GALÁXIA! 🛸",
     "rate": "+24%", "pitch": "+7Hz", "sfx": "pop",
     "text": "Menos foco, mais ansiedade... até a próxima galáxia!"},
]


# Reuse the proven V4 articulated stage and extend it with the new tight shots & Jair solid->dissolve sequence!
V4_SCRIPT = (STUDIO / "scripts" / "render_zanolini_animado_v4.py").read_text()
V4_HTML_START = V4_SCRIPT.index('STAGE_HTML = r"""') + len('STAGE_HTML = r"""')
V4_HTML_END = V4_SCRIPT.index('"""\n\n\nasync def gen_audio')
BASE_HTML = V4_SCRIPT[V4_HTML_START:V4_HTML_END]

V5_EXTENSION = r"""
// ===== V5 EXTENDED SHOTS (25 DYNAMIC CUTS + SOLID-TO-DISSOLVE SEU JAIR + CLOCK80) =====
window.renderV5Frame = function(sc, t, localT, sdur, vol) {
  const c = document.getElementById('c'), ctx = c.getContext('2d'), w = 768, h = 1376;
  const { p, speed, cfg } = evalVel(sc.vel, localT);

  const stretch = Math.min(0.15, speed * 0.040);
  const sx = 1 + stretch * (cfg.slideX ? 1 : -0.5);
  const sy = 1 / sx;
  const followLag = Math.min(14, speed * 3.8) * (cfg.slideX ? -1 : 1);
  const slideX = cfg.slideX ? cfg.slideX * (1 - p) : 0;

  const dec = Math.exp(-5.0 * localT);
  const shX = cfg.shake ? Math.sin(localT * 68) * cfg.shake * dec : 0;
  const shY = cfg.shake ? Math.cos(localT * 58) * cfg.shake * dec : 0;

  if (cfg.impact && localT < 0.07) {
    ctx.fillStyle='#050608'; ctx.fillRect(0,0,w,h);
    ctx.fillStyle='#66E800';
    for(let i=0;i<14;i++){
      ctx.save(); ctx.translate(w/2,h*0.48); ctx.rotate(i*Math.PI/7);
      ctx.beginPath(); ctx.moveTo(55,0); ctx.lineTo(540,-24); ctx.lineTo(540,24); ctx.closePath(); ctx.fill();
      ctx.restore();
    }
    return c.toDataURL('image/jpeg', 0.91).split(',')[1];
  }

  // Layer 1: Clean 3D Textured Background with 0.35x Camera Parallax + Shot Zoom!
  const shotZ = sc.zoom || 1.0;
  const bgZoom = 1.04 * (0.85 + 0.15 * shotZ) + (sc.vel === 'VEL-04' ? (localT / Math.max(0.6, sdur)) * 0.07 : (1 - p) * 0.04);
  const bgPanX = -slideX * 0.32 + Math.sin(t * 1.1) * 7;
  ctx.save();
  ctx.translate(w/2 + shX*0.5 + bgPanX, h/2 + shY*0.5);
  ctx.scale(bgZoom, bgZoom);
  const bgIm = BGS[sc.bg];
  if (bgIm) ctx.drawImage(bgIm, -w/2, -h/2, w, h);
  ctx.restore();

  if (sc.fx === 'dark_mood') { ctx.fillStyle='rgba(5, 8, 20, 0.45)'; ctx.fillRect(0,0,w,h); }
  if (sc.fx === 'rain_green' || sc.fx === 'ufo_abduction') { ctx.fillStyle='rgba(6, 28, 16, 0.38)'; ctx.fillRect(0,0,w,h); }
  if (sc.fx === 'alien_aura') { ctx.fillStyle='rgba(4, 12, 8, 0.56)'; ctx.fillRect(0,0,w,h); }

  // Layer 2: Articulated 2D Characters (Sharp Flat 2D vs 3D Background Contrast!)
  ctx.save();
  ctx.translate(shX, shY);

  const a = sc.actor;
  if (a === 'zanolini' || a === 'zanolini_dark' || a === 'zanolini_school_solo') {
    drawArticulatedZanolini(ctx, w*0.50 + slideX, h*0.64, 1.10 * Math.min(1.15, shotZ), {
      t, localT, vol, expr: sc.expr, lookX: Math.sin(t*1.4)*0.35, armL: 0.08, armR: -0.08,
      rimColor: '#FFE082', sx, sy, followLag
    });
  } else if (a === 'zanolini_happy_close') {
    drawArticulatedZanolini(ctx, w*0.50, h*0.68, 1.42, {
      t, localT, vol, expr: 'warm', lookX: 0, lookY: -0.3, armL: -0.2, armR: 0.2,
      rimColor: '#FFE082', sx, sy, followLag
    });
  } else if (a === 'jair_countdown') {
    // Scene 3: Seu Jair STILL SITTING SOLID inside the 3D armchair as counter ticks 3 -> 2 -> 1 -> 0!
    ctx.save(); ctx.translate(w*0.51, h*0.49); ctx.scale(0.95, 0.95);
    ctx.strokeStyle='#1E293B'; ctx.lineWidth=4.5;
    ctx.fillStyle='#E8D8C8'; ctx.beginPath(); ctx.arc(0,0,74,0,Math.PI*2); ctx.fill(); ctx.stroke();
    ctx.fillStyle='#94A3B8';
    ctx.beginPath(); ctx.arc(-70,-14,20,0,Math.PI*2); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.arc(70,-14,20,0,Math.PI*2); ctx.fill(); ctx.stroke();
    // Worried eyes looking UP at ticking counter!
    [-24,24].forEach(ex=>{
      ctx.fillStyle='#FFFFFF'; ctx.beginPath(); ctx.arc(ex,-6,15,0,Math.PI*2); ctx.fill(); ctx.stroke();
      ctx.fillStyle='#1E293B'; ctx.beginPath(); ctx.arc(ex,-12,4.5,0,Math.PI*2); ctx.fill();
    });
    ctx.beginPath(); ctx.moveTo(-16,32); ctx.quadraticCurveTo(0,22,16,32); ctx.stroke();
    ctx.restore();
  } else if (a === 'jair_dissolve') {
    // Scene 4: Full 2D body fading upward into sparkles out of the empty 3D wool coat!
    drawArticulatedJairGhost(ctx, w*0.51, h*0.48, 0.96, t, localT * 1.4);
  } else if (a === 'kaua_jump' || a === 'kaua_close') {
    drawArticulatedKaua(ctx, w*0.50 + slideX*0.4, a==='kaua_close' ? h*0.72 : h*0.65, a==='kaua_close' ? 1.32 : 0.98, t);
  } else if (a === 'enzo_solo') {
    drawArticulatedEnzo(ctx, w*0.50, h*0.66, 1.24, t, vol, false);
  } else if (a === 'enzo_choir') {
    drawArticulatedChoir(ctx, w, h, t);
    drawArticulatedEnzo(ctx, w*0.50, h*0.65, 1.02, t, vol, false);
  } else if (a === 'enzo_mock_close') {
    drawArticulatedEnzo(ctx, w*0.44 - slideX*0.3, h*0.70, 1.32, t, vol, true);
  } else if (a === 'bully_duo') {
    drawArticulatedEnzo(ctx, w*0.26, h*0.65, 0.92, t, vol, true);
    drawArticulatedZanolini(ctx, w*0.72, h*0.63, 0.98, {
      t, localT, vol: 0.02, expr: 'deadpan', lookX: -0.65, lookY: 0,
      rimColor: '#FFF3C4', sx, sy, followLag
    });
  } else if (a === 'zanolini_close_robe') {
    drawArticulatedZanolini(ctx, w*0.50, h*0.54, 1.45, {
      t, localT, vol, expr: sc.expr, lookX: 0, lookY: 0, robeGlow: true,
      rimColor: '#66E800', sx, sy, followLag
    });
  } else if (a === 'zanolini_shock' || a === 'zanolini_shock_super') {
    drawArticulatedZanolini(ctx, w*0.50, h*0.68, a==='zanolini_shock_super' ? 1.46 : 1.34, {
      t, localT, vol, expr: 'shock', lookX: Math.sin(t*18)*0.3, lookY: -0.85, robeGlow: true,
      armL: 0.48, armR: -0.48, rimColor: '#66E800', sx, sy, followLag
    });
    ctx.strokeStyle='#FFFFFF'; ctx.shadowColor='#66E800'; ctx.shadowBlur=16; ctx.lineWidth=5;
    const j = Math.sin(t*45)*18;
    ctx.beginPath(); ctx.moveTo(145,260); ctx.lineTo(235+j,410); ctx.lineTo(205,430); ctx.lineTo(270-j,560); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(615,250); ctx.lineTo(525-j,405); ctx.lineTo(555,425); ctx.lineTo(490+j,550); ctx.stroke();
    ctx.shadowBlur=0;
  } else if (a === 'clock80') {
    ctx.save(); ctx.translate(w/2, h*0.50);
    ctx.fillStyle='#141923'; ctx.strokeStyle='#FFE066'; ctx.lineWidth=10;
    ctx.beginPath(); ctx.arc(0,0,160,0,Math.PI*2); ctx.fill(); ctx.stroke();
    ctx.strokeStyle='#FFFFFF'; ctx.lineWidth=10; ctx.lineCap='round';
    ctx.beginPath(); ctx.moveTo(0,0); ctx.lineTo(Math.cos(t*18)*115, Math.sin(t*18)*115); ctx.stroke();
    ctx.strokeStyle='#66E800'; ctx.lineWidth=8;
    ctx.beginPath(); ctx.moveTo(0,0); ctx.lineTo(Math.cos(t*3)*80, Math.sin(t*3)*80); ctx.stroke();
    ctx.restore();
  } else if (a === 'enzo_ghost_mid' || a === 'enzo_ghost') {
    const gsc = a === 'enzo_ghost_mid' ? 1.02 : (sc.zoom > 1.25 ? 1.40 : 1.24);
    drawArticulatedGhostEnzo(ctx, w*0.49, h*0.65, gsc, t, vol);
  } else if (a === 'zanolini_door') {
    drawArticulatedZanolini(ctx, w*0.50 + slideX*0.5, h*0.64, 1.14, {
      t, localT, vol, expr: 'warm', lookX: 0, lookY: 0, robeGlow: true,
      rimColor: '#66E800', sx, sy, followLag
    });
  } else if (a === 'zanolini_put_glasses' || a === 'zanolini_glasses_close') {
    const gp = a === 'zanolini_glasses_close' ? 1.0 : Math.min(1, Math.max(0, (localT - 0.12) / 0.55));
    drawArticulatedZanolini(ctx, w*0.50, h*0.67, a==='zanolini_glasses_close' ? 1.48 : 1.34, {
      t, localT, vol, expr: 'alien_reveal', glassesProgress: gp, robeGlow: true,
      rimColor: '#66E800', sx, sy, followLag
    });
  } else if (a === 'zanolini_abduct' || a === 'zanolini_abduct_end') {
    const uy = 210 + Math.sin(t*5)*10;
    const bg = ctx.createLinearGradient(w/2, uy+35, w/2, h);
    bg.addColorStop(0,'rgba(102,232,0,0.58)'); bg.addColorStop(1,'rgba(102,232,0,0.06)');
    ctx.fillStyle=bg;
    ctx.beginPath(); ctx.moveTo(w/2-95,uy+32); ctx.lineTo(w/2+95,uy+32); ctx.lineTo(w/2+310,h); ctx.lineTo(w/2-310,h); ctx.closePath(); ctx.fill();
    ctx.save(); ctx.translate(w/2, uy);
    ctx.shadowColor='#66E800'; ctx.shadowBlur=32;
    ctx.fillStyle='#1E293B'; ctx.strokeStyle='#111116'; ctx.lineWidth=6;
    ctx.beginPath(); ctx.ellipse(0,20,210,52,0,0,Math.PI*2); ctx.fill(); ctx.stroke();
    ctx.fillStyle='#66E800'; ctx.beginPath(); ctx.arc(0,2,82,Math.PI,0); ctx.closePath(); ctx.fill(); ctx.stroke();
    for(let k=-3;k<=3;k++){
      ctx.fillStyle=((k+Math.floor(t*12))%2===0)?'#E2FFAE':'#66E800';
      ctx.beginPath(); ctx.arc(k*50,24,11,0,Math.PI*2); ctx.fill();
    }
    ctx.restore();
    const baseLift = a === 'zanolini_abduct_end' ? 110 : 0;
    const liftY = h*0.69 - baseLift - Math.min(120, localT * 36);
    drawArticulatedZanolini(ctx, w*0.50, liftY, 0.95, {
      t, localT, vol, expr: 'warm', glassesProgress: 1.0, thumbsUp: true, robeGlow: true,
      rimColor: '#66E800', sx, sy, followLag: Math.sin(t*4)*6, headTilt: Math.sin(t*3)*0.07
    });
  }
  ctx.restore();

  // Layer 3: Foreground Atmospheric FX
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
    ctx.font='bold 42px sans-serif'; ctx.fillStyle='#FFE066';
    for(let i=0;i<8;i++){
      const nx=90+i*85+Math.sin(t*3+i)*18, ny=(h*0.48-((t*85+i*70)%240));
      ctx.fillText(i%2===0?'♪':'♫', nx, ny);
    }
  }

  // Layer 4: Dynamic Life Counter (including 3->2->1->0 countdown & skyrocketing numbers!)
  if (sc.counter) {
    const cPop = cubicBezier(0.34, 1.56, 0.64, 1.0, Math.min(1, localT / 0.30));
    let txt = sc.counter;
    if (txt === 'COUNTDOWN') {
      const steps = ['3', '2', '1', '0'];
      txt = steps[Math.min(3, Math.floor((localT / Math.max(0.4, sdur)) * 4))];
    } else if (txt === 'RISING1') {
      txt = Math.floor(1200 + (localT / Math.max(0.5, sdur)) * 240000).toLocaleString('pt-BR');
    } else if (txt === 'RISING2') {
      txt = Math.floor(245000 + Math.pow(Math.min(1, localT / Math.max(0.5, sdur)), 1.4) * 754999).toLocaleString('pt-BR');
    }
    const cyC = (a === 'zanolini_abduct' || a === 'zanolini_abduct_end') ? 0.11 : 0.17;
    const cxC = a === 'bully_duo' ? 0.72 : 0.50;
    ctx.save(); ctx.translate(cxC*w, cyC*h - Math.sin(t*4)*8); ctx.scale(cPop, cPop);
    if (sc.cStyle === 'red_badge') {
      ctx.shadowColor='rgba(201,36,43,0.7)'; ctx.shadowBlur=20;
      ctx.fillStyle='#C9242B'; ctx.strokeStyle='#111116'; ctx.lineWidth=6;
      ctx.beginPath(); ctx.arc(0,0,50,0,Math.PI*2); ctx.fill(); ctx.stroke();
      ctx.shadowBlur=0;
      ctx.fillStyle='rgba(255,255,255,0.35)'; ctx.beginPath(); ctx.ellipse(-16,-18,12,6,-0.5,0,Math.PI*2); ctx.fill();
      ctx.font='900 54px Impact, Arial Black, sans-serif'; ctx.textAlign='center';
      ctx.fillStyle='#FFFFFF'; ctx.fillText(txt, 0, 20);
    } else {
      const col = sc.cStyle==='neon' ? '#66E800' : (sc.cStyle==='blue' ? '#60A5FA' : '#FFE066');
      ctx.shadowColor=col; ctx.shadowBlur=24;
      ctx.font='900 72px Impact, Arial Black, sans-serif'; ctx.textAlign='center';
      ctx.lineWidth=12; ctx.strokeStyle='#111116';
      ctx.strokeText(txt, 0, 0); ctx.fillStyle=col; ctx.fillText(txt, 0, 0);
    }
    ctx.restore();
  }

  const capPop = cubicBezier(0.22, 1.0, 0.36, 1.0, Math.min(1, localT / 0.18));
  ctx.save(); ctx.translate(w/2, h*0.80); ctx.scale(0.92 + 0.08*capPop, 0.92 + 0.08*capPop);
  ctx.font='900 40px Impact, Arial Black, sans-serif'; ctx.textAlign='center';
  ctx.lineWidth=11; ctx.strokeStyle='#000000';
  ctx.strokeText(sc.cap, 0, 0);
  ctx.fillStyle = sc.cStyle==='neon' ? '#B4FF66' : '#FFE600';
  ctx.fillText(sc.cap, 0, 0);
  ctx.restore();

  return c.toDataURL('image/jpeg', 0.91).split(',')[1];
};
"""

FULL_HTML = BASE_HTML.replace("</script>", V5_EXTENSION + "\n</script>")


async def gen_expressive_audio():
    for sc in SCENES:
        out_mp3 = TMP_AUDIO / f"sc_{sc['id']:02d}.mp3"
        comm = edge_tts.Communicate(
            sc["text"],
            voice="pt-BR-AntonioNeural",
            rate=sc["rate"],
            pitch=sc["pitch"],
        )
        await comm.save(str(out_mp3))


def probe_dur(p: Path) -> float:
    return float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(p),
    ], text=True).strip())


def compute_rms_envelope(mp3_path: Path, fps: int = 24) -> list[float]:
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
        rms = ((sum(s * s for s in chunk) / len(chunk)) ** 0.5) / 32768.0
        rms_list.append(min(1.0, rms * 4.5))
    return rms_list or [0.0]


def master_storyteller_audio(raw_concat_mp3: Path, durs: list[float], out_master_mp3: Path):
    """Apply punchy YouTube storyteller EQ + compression + subtle scene transition SFX pops/drops!"""
    # Generate 3 tiny procedural SFX wavs (pop, whoosh, bass drop)
    sfx_pop = TMP_AUDIO / "sfx_pop.wav"
    sfx_whoosh = TMP_AUDIO / "sfx_whoosh.wav"
    sfx_drop = TMP_AUDIO / "sfx_drop.wav"
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-f", "lavfi",
        "-i", "sine=frequency=680:duration=0.09,afade=t=out:st=0.02:d=0.07,volume=0.20",
        str(sfx_pop),
    ], check=True)
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-f", "lavfi",
        "-i", "anoisesrc=color=pink:duration=0.14,bandpass=f=900:width_type=h:w=700,afade=t=in:d=0.04,afade=t=out:st=0.06:d=0.08,volume=0.14",
        str(sfx_whoosh),
    ], check=True)
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-f", "lavfi",
        "-i", "sine=frequency=68:duration=0.32,afade=t=out:st=0.05:d=0.27,volume=0.30",
        str(sfx_drop),
    ], check=True)

    # First master the voice with broadcast storyteller warmth + clarity + punchy compression
    voice_master = TMP_AUDIO / "voice_master.wav"
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-i", str(raw_concat_mp3),
        "-af", (
            "highpass=f=85,"
            "equalizer=f=175:width_type=o:width=1.0:g=3.2,"
            "equalizer=f=3200:width_type=o:width=1.2:g=3.8,"
            "acompressor=threshold=-16dB:ratio=3.6:attack=8:release=110:makeup=3,"
            "loudnorm=I=-14:TP=-1.5:LRA=7"
        ),
        str(voice_master),
    ], check=True)

    # Mix subtle SFX at exact scene start timestamps
    inputs = ["-i", str(voice_master)]
    sfx_map = {"pop": sfx_pop, "whoosh": sfx_whoosh, "drop": sfx_drop}
    filters = ["[0:a]volume=1.0[v0]"]
    mix_labels = ["[v0]"]
    t_acc = 0.0
    in_idx = 1
    for sc, d in zip(SCENES, durs):
        s_kind = sc.get("sfx", "none")
        if s_kind in sfx_map and t_acc > 0.05:
            ms = int(t_acc * 1000)
            inputs += ["-i", str(sfx_map[s_kind])]
            lbl = f"[s{in_idx}]"
            filters.append(f"[{in_idx}:a]adelay={ms}|{ms}{lbl}")
            mix_labels.append(lbl)
            in_idx += 1
        t_acc += d

    fcomplex = ";".join(filters) + f";{''.join(mix_labels)}amix=inputs={len(mix_labels)}:duration=first:normalize=0,alimiter=limit=0.95[out]"
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", *inputs,
        "-filter_complex", fcomplex, "-map", "[out]",
        "-c:a", "libmp3lame", "-b:a", "160k", str(out_master_mp3),
    ], check=True)


def main():
    asyncio.run(gen_expressive_audio())
    durs, rms_per_scene, lines = [], [], []
    fps = 24
    for sc in SCENES:
        mp3 = TMP_AUDIO / f"sc_{sc['id']:02d}.mp3"
        durs.append(probe_dur(mp3))
        rms_per_scene.append(compute_rms_envelope(mp3, fps=fps))
        lines.append(f"file '{mp3.as_posix()}'")

    concat_txt = TMP_AUDIO / "concat.txt"
    concat_txt.write_text("\n".join(lines))
    raw_mp3 = TMP_AUDIO / "raw_concat.mp3"
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
        "-i", str(concat_txt), "-c:a", "libmp3lame", "-b:a", "128k", str(raw_mp3),
    ], check=True)

    full_audio = OUT_DIR / "ep04_zanolini_animado_v5.mp3"
    master_storyteller_audio(raw_mp3, durs, full_audio)
    total_dur = sum(durs)
    print(f"V5 Engaging Storyteller Audio + SFX mastered: {total_dur:.2f}s across {len(SCENES)} cuts ({total_dur/len(SCENES):.2f}s/cut)!")

    bg_map = {}
    for jpg in sorted(BG_DIR.glob("*.jpg")):
        bg_map[jpg.name] = "data:image/jpeg;base64," + base64.b64encode(jpg.read_bytes()).decode("ascii")

    html_path = STUDIO / "scripts" / "_stage_v5.html"
    html_path.write_text(FULL_HTML)
    out_mp4 = OUT_DIR / "ep04_zanolini_animado_v5.mp4"

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 768, "height": 1376})
        page.goto(html_path.as_uri())
        page.evaluate("(m) => window.loadBgs(m)", bg_map)

        cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-f", "image2pipe", "-vcodec", "mjpeg", "-r", str(fps), "-i", "-",
            "-i", str(full_audio),
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast", "-crf", "19",
            "-c:a", "aac", "-b:a", "160k", "-shortest",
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
                    "([sc, t, lt, sd, v]) => window.renderV5Frame(sc, t, lt, sd, v)",
                    [sc, global_t, local_t, sdur, vol],
                )
                proc.stdin.write(base64.b64decode(b64))
                global_t += 1.0 / fps
        proc.stdin.close()
        proc.wait()
        if proc.returncode != 0:
            raise RuntimeError("ffmpeg V5 failed!")
        browser.close()

    html_path.unlink(missing_ok=True)
    print(f"RENDERED V5: {out_mp4} ({total_dur:.2f}s, {out_mp4.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
