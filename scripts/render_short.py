#!/usr/bin/env python3
"""
Zanolini Studio — Automated 2D-over-3D Short Video Renderer (9:16 MP4 + PT-BR Voiceover)
Uses headless Chromium Canvas + professional motion curves + edge-tts + ffmpeg.
"""

import asyncio
import base64
import json
import subprocess
import sys
from pathlib import Path

import edge_tts
from playwright.sync_api import sync_playwright

STUDIO = Path("/home/antigravity/zanolini_studio")
OUTPUT = STUDIO / "output"
OUTPUT.mkdir(parents=True, exist_ok=True)

RENDER_HTML = r"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8"><style>body{margin:0;background:#000;overflow:hidden;}</style></head>
<body>
<canvas id="c" width="720" height="1280"></canvas>
<script>
const EASINGS = {
  easeOutBack: (t, s = 1.70158) => 1 + (s + 1) * Math.pow(t - 1, 3) + s * Math.pow(t - 1, 2),
  easeOutExpo: (t) => (t >= 1 ? 1 : 1 - Math.pow(2, -10 * t)),
  easeInOutQuart: (t) => (t < 0.5 ? 8 * t * t * t * t : 1 - Math.pow(-2 * t + 2, 4) / 2),
};

const OUTFITS = {
  yellow: { c1: '#F7D633', c2: '#C49B0B' },
  stripe: { c1: '#F07C19', c2: '#161319', stripe: true },
  teal:   { c1: '#248F9E', c2: '#145863' },
  brown:  { c1: '#6B4229', c2: '#422616' },
  alien:  { c1: '#14161D', c2: '#090A0E', alienPrint: true },
};

const ENV_RIM = {
  cosmic3d: '#66E800',
  sunburst3d: '#FF9E2C',
  night3d: '#FDEA9D',
  runway3d: '#4DC3FF',
  desert3d: '#FFD166',
};

function draw3DEnv(ctx, w, h, envId, t) {
  if (envId === 'cosmic3d') {
    const g = ctx.createLinearGradient(0, 0, 0, h);
    g.addColorStop(0, '#040412'); g.addColorStop(0.55, '#1B1938'); g.addColorStop(1, '#2B3A5C');
    ctx.fillStyle = g; ctx.fillRect(0, 0, w, h);
    const mg = ctx.createRadialGradient(w*0.5, h*0.43, 20, w*0.5, h*0.43, 270);
    mg.addColorStop(0, '#FFFCE6'); mg.addColorStop(0.55, 'rgba(252,246,216,0.5)'); mg.addColorStop(1, 'rgba(252,246,216,0)');
    ctx.fillStyle = mg; ctx.beginPath(); ctx.arc(w*0.5, h*0.43, 270, 0, Math.PI*2); ctx.fill();
    ctx.strokeStyle = 'rgba(102,232,0,0.24)'; ctx.lineWidth = 2.4;
    const horizon = h * 0.66;
    for (let i = -6; i <= 6; i++) {
      ctx.beginPath(); ctx.moveTo(w/2 + i*36, horizon); ctx.lineTo(w/2 + i*190, h); ctx.stroke();
    }
    for (let r = 0; r < 6; r++) {
      const y = horizon + Math.pow(r/5, 1.8) * (h - horizon);
      ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(w, y); ctx.stroke();
    }
  } else if (envId === 'sunburst3d') {
    const g = ctx.createRadialGradient(w/2, h*0.5, 40, w/2, h*0.5, h*0.7);
    g.addColorStop(0, '#E39D43'); g.addColorStop(0.55, '#7A461C'); g.addColorStop(1, '#1F0E08');
    ctx.fillStyle = g; ctx.fillRect(0, 0, w, h);
    ctx.save(); ctx.translate(w/2, h*0.52); ctx.rotate(t * 0.28);
    for (let i = 0; i < 16; i++) {
      ctx.rotate(Math.PI / 8);
      ctx.fillStyle = 'rgba(255,215,120,0.12)';
      ctx.beginPath(); ctx.moveTo(0,0); ctx.lineTo(-46, -900); ctx.lineTo(46, -900); ctx.closePath(); ctx.fill();
    }
    ctx.restore();
  } else if (envId === 'desert3d') {
    const g = ctx.createLinearGradient(0, 0, 0, h);
    g.addColorStop(0, '#2A629A'); g.addColorStop(0.54, '#E89B48'); g.addColorStop(0.54, '#B55B24'); g.addColorStop(1, '#5A280E');
    ctx.fillStyle = g; ctx.fillRect(0, 0, w, h);
    ctx.fillStyle = 'rgba(255,235,160,0.55)'; ctx.beginPath(); ctx.arc(w*0.75, h*0.24, 95, 0, Math.PI*2); ctx.fill();
    ctx.strokeStyle = 'rgba(255,220,160,0.22)'; ctx.lineWidth = 2;
    const hz = h * 0.54;
    for (let i = -5; i <= 5; i++) {
      ctx.beginPath(); ctx.moveTo(w/2 + i*40, hz); ctx.lineTo(w/2 + i*220, h); ctx.stroke();
    }
  } else if (envId === 'night3d') {
    const g = ctx.createLinearGradient(0, 0, 0, h);
    g.addColorStop(0, '#070712'); g.addColorStop(1, '#201833');
    ctx.fillStyle = g; ctx.fillRect(0, 0, w, h);
    ctx.fillStyle = 'rgba(217,75,114,0.25)'; ctx.fillRect(84, 210, 170, 340);
    ctx.fillStyle = 'rgba(43,179,192,0.25)'; ctx.fillRect(464, 240, 170, 310);
    const lg = ctx.createRadialGradient(w*0.5, h*0.5, 20, w*0.5, h*0.5, 340);
    lg.addColorStop(0, 'rgba(253,234,157,0.35)'); lg.addColorStop(1, 'rgba(253,234,157,0)');
    ctx.fillStyle = lg; ctx.fillRect(0, 0, w, h);
  } else {
    const g = ctx.createLinearGradient(0, 0, 0, h);
    g.addColorStop(0, '#081326'); g.addColorStop(0.58, '#1B365D'); g.addColorStop(0.58, '#191D26'); g.addColorStop(1, '#0C0E14');
    ctx.fillStyle = g; ctx.fillRect(0, 0, w, h);
    ctx.strokeStyle = 'rgba(255,230,0,0.5)'; ctx.lineWidth = 6;
    ctx.setLineDash([28, 28]);
    ctx.beginPath(); ctx.moveTo(w/2, h*0.58); ctx.lineTo(w/2, h); ctx.stroke();
    ctx.setLineDash([]);
    for (let i = 1; i <= 5; i++) {
      const f = i / 5, y = h*0.58 + f*f*(h*0.42), dx = 70 + f*290;
      ctx.fillStyle = '#4DC3FF';
      ctx.beginPath(); ctx.arc(w/2 - dx, y, 4 + f*6, 0, Math.PI*2); ctx.fill();
      ctx.beginPath(); ctx.arc(w/2 + dx, y, 4 + f*6, 0, Math.PI*2); ctx.fill();
    }
  }
  // Film grain + cinematic vignette
  ctx.fillStyle = 'rgba(255,255,255,0.032)';
  const seed = Math.floor(t * 24);
  for (let i = 0; i < 220; i++) {
    ctx.fillRect((i * 193 + seed * 47) % w, (i * 107 + seed * 29) % h, 3, 3);
  }
  const vg = ctx.createRadialGradient(w/2, h/2, w*0.35, w/2, h/2, h*0.65);
  vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(4,5,10,0.48)');
  ctx.fillStyle = vg; ctx.fillRect(0, 0, w, h);
}

function drawZanolini(ctx, cx, cy, sc, t, localT) {
  const outfit = OUTFITS[sc.outfit] || OUTFITS.yellow;
  const pop = EASINGS.easeOutBack(Math.min(1, localT / 0.28));
  const talkS = 1 + Math.sin(t * 18) * 0.025;
  const sx = (0.88 + 0.12 * pop) / talkS;
  const sy = (0.88 + 0.12 * pop) * talkS;

  ctx.save();
  ctx.translate(cx, cy);
  ctx.scale(sx * 1.95, sy * 1.95);

  ctx.fillStyle = 'rgba(0,0,0,0.4)';
  ctx.beginPath(); ctx.ellipse(0, 175, 86, 18, 0, 0, Math.PI*2); ctx.fill();

  if (sc.expr === 'EXP-05' || sc.expr === 'EXP-06') {
    const ag = ctx.createRadialGradient(0, 0, 45, 0, 0, 155);
    ag.addColorStop(0, sc.expr === 'EXP-05' ? 'rgba(255,30,30,0.48)' : 'rgba(102,232,0,0.42)');
    ag.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = ag; ctx.beginPath(); ctx.arc(0, 0, 155, 0, Math.PI*2); ctx.fill();
  }

  ctx.shadowColor = ENV_RIM[sc.env] || '#66E800';
  ctx.shadowBlur = 16;

  // Torso dome
  ctx.beginPath();
  ctx.moveTo(-78, 172); ctx.bezierCurveTo(-78, 76, -50, 44, 0, 44);
  ctx.bezierCurveTo(50, 44, 78, 76, 78, 172); ctx.closePath();
  const tg = ctx.createLinearGradient(0, 44, 0, 172);
  tg.addColorStop(0, outfit.c1); tg.addColorStop(1, outfit.c2);
  ctx.fillStyle = tg; ctx.fill();
  if (outfit.stripe) {
    ctx.save(); ctx.clip(); ctx.fillStyle = '#161319';
    for (let y = 58; y < 175; y += 26) ctx.fillRect(-90, y, 180, 12);
    ctx.restore();
  }
  ctx.shadowBlur = 0; ctx.lineWidth = 5; ctx.strokeStyle = '#0D0D12'; ctx.stroke();
  ctx.beginPath(); ctx.moveTo(-36, 52); ctx.quadraticCurveTo(0, 76, 36, 52); ctx.stroke();

  // Head
  ctx.save(); ctx.translate(0, -32 + Math.sin(t * 4) * 3);
  ctx.beginPath(); ctx.arc(72, 16, 7.5, 0, Math.PI*2); ctx.strokeStyle = '#D8DEE9'; ctx.lineWidth = 3.5; ctx.stroke();

  const fg = ctx.createRadialGradient(-18, -18, 12, 0, 0, 78);
  fg.addColorStop(0, '#F8D4B7'); fg.addColorStop(0.75, '#F2C4A2'); fg.addColorStop(1, '#D19773');
  ctx.fillStyle = fg; ctx.strokeStyle = '#0D0D12'; ctx.lineWidth = 5.5;
  ctx.beginPath(); ctx.arc(0, 0, 72, 0, Math.PI*2); ctx.fill(); ctx.stroke();

  // Hair + blonde highlights
  ctx.fillStyle = '#3A281E';
  ctx.beginPath();
  ctx.moveTo(-71, -8); ctx.bezierCurveTo(-76, -58, -36, -84, 6, -81);
  ctx.bezierCurveTo(50, -78, 77, -48, 72, -6);
  ctx.bezierCurveTo(58, -24, 40, -28, 22, -21);
  ctx.bezierCurveTo(10, -33, -10, -31, -24, -20);
  ctx.bezierCurveTo(-44, -27, -58, -22, -71, -8); ctx.closePath(); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#E6D29B'; ctx.lineWidth = 2.5;
  ctx.beginPath();
  ctx.moveTo(-42,-64); ctx.lineTo(-22,-32); ctx.lineTo(-10,-68);
  ctx.lineTo(10,-30); ctx.lineTo(30,-63); ctx.lineTo(44,-33);
  ctx.quadraticCurveTo(8,-76,-42,-64); ctx.closePath(); ctx.fill(); ctx.stroke();

  // Eyes
  const expr = sc.expr, eyeY = -4;
  ctx.lineWidth = 4; ctx.strokeStyle = '#0D0D12';
  if (expr === 'EXP-06') {
    [-24, 24].forEach(ex => {
      const eg = ctx.createRadialGradient(ex, eyeY, 2, ex, eyeY, 20);
      eg.addColorStop(0, '#FFFFFF'); eg.addColorStop(0.45, '#66E800'); eg.addColorStop(1, 'rgba(102,232,0,0)');
      ctx.fillStyle = eg; ctx.beginPath(); ctx.arc(ex, eyeY, 20, 0, Math.PI*2); ctx.fill();
      ctx.beginPath(); ctx.arc(ex, eyeY, 13, 0, Math.PI*2); ctx.stroke();
    });
  } else {
    const isTiny = (expr === 'EXP-05' || expr === 'EXP-08' || expr === 'EXP-10');
    const pr = isTiny ? 3.8 : 6.8;
    [-24, 24].forEach(ex => {
      ctx.fillStyle = '#FFFFFF';
      ctx.beginPath(); ctx.ellipse(ex, eyeY, 13.5, expr==='EXP-07'?11:15, 0, 0, Math.PI*2); ctx.fill(); ctx.stroke();
      const px = ex + (expr === 'EXP-10' ? Math.sin(t*16)*3 : 2);
      ctx.fillStyle = '#141215'; ctx.beginPath(); ctx.arc(px, eyeY, pr, 0, Math.PI*2); ctx.fill();
      ctx.fillStyle = '#FFFFFF'; ctx.beginPath(); ctx.arc(px+2, eyeY-3, 2.2, 0, Math.PI*2); ctx.fill();
      if (expr === 'EXP-01') {
        ctx.fillStyle = '#F2C4A2'; ctx.fillRect(ex-15, eyeY-17, 30, 15);
        ctx.beginPath(); ctx.moveTo(ex-14, eyeY-2); ctx.lineTo(ex+14, eyeY-2); ctx.stroke();
      }
    });
  }
  // Brows
  ctx.strokeStyle = '#221916'; ctx.lineWidth = 5.5; ctx.lineCap = 'round';
  if (expr === 'EXP-04' || expr === 'EXP-05') {
    ctx.beginPath(); ctx.moveTo(-42,-26); ctx.lineTo(-10,-16); ctx.moveTo(42,-26); ctx.lineTo(10,-16); ctx.stroke();
  } else if (expr === 'EXP-10') {
    ctx.beginPath(); ctx.moveTo(-42,-32); ctx.quadraticCurveTo(-24,-40,-10,-26); ctx.moveTo(10,-20); ctx.lineTo(42,-24); ctx.stroke();
  } else if (expr !== 'EXP-07') {
    ctx.beginPath(); ctx.moveTo(-40,-24); ctx.quadraticCurveTo(-24,-30,-10,-23); ctx.moveTo(10,-23); ctx.quadraticCurveTo(24,-30,40,-24); ctx.stroke();
  }
  // Mustache with speech follow-through
  ctx.save(); ctx.translate(0, 24 + Math.sin(t * 24) * 2.5);
  ctx.fillStyle = '#221916'; ctx.strokeStyle = '#0D0D12'; ctx.lineWidth = 2;
  ctx.beginPath(); ctx.moveTo(-27,4); ctx.bezierCurveTo(-18,-9,-4,-8,0,-2); ctx.bezierCurveTo(4,-8,18,-9,27,4);
  ctx.bezierCurveTo(16,8,6,5,0,4); ctx.bezierCurveTo(-6,5,-16,8,-27,4); ctx.fill(); ctx.stroke();
  ctx.restore();

  // Mouth
  ctx.strokeStyle = '#0D0D12'; ctx.lineWidth = 4;
  if (expr === 'EXP-01') {
    ctx.beginPath(); ctx.moveTo(-14, 38); ctx.lineTo(14, 38); ctx.stroke();
  } else if (expr === 'EXP-05') {
    ctx.fillStyle = '#FFFFFF'; ctx.beginPath(); ctx.roundRect(-26,30,52,24,7); ctx.fill(); ctx.stroke();
    ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(-26,42); ctx.lineTo(26,42);
    [-12,0,12].forEach(tx => { ctx.moveTo(tx,30); ctx.lineTo(tx,54); }); ctx.stroke();
  } else if (expr === 'EXP-07') {
    ctx.fillStyle = '#180B0E'; ctx.beginPath(); ctx.roundRect(-28,30,56,145,22); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#FFFFFF'; ctx.fillRect(-24,32,48,14); ctx.fillRect(-24,158,48,14);
    ctx.fillStyle = '#D94B64'; ctx.beginPath(); ctx.ellipse(0,134,16,22,0,0,Math.PI*2); ctx.fill();
  } else if (expr === 'EXP-08') {
    ctx.fillStyle = '#7A1C24'; ctx.beginPath(); ctx.arc(0,40,12,0,Math.PI*2); ctx.fill(); ctx.stroke();
  } else {
    const open = 13 + Math.abs(Math.sin(t * 20)) * 12;
    ctx.fillStyle = '#FFFFFF'; ctx.beginPath(); ctx.moveTo(-22,34); ctx.quadraticCurveTo(0,34+open,22,34); ctx.closePath(); ctx.fill(); ctx.stroke();
  }

  if (sc.glasses) {
    ctx.save(); ctx.shadowColor = '#66E800'; ctx.shadowBlur = 14;
    ctx.strokeStyle = '#66E800'; ctx.fillStyle = 'rgba(11,31,6,0.9)'; ctx.lineWidth = 4;
    ctx.beginPath(); ctx.moveTo(-56,-10); ctx.lineTo(-5,-2); ctx.lineTo(-4,14); ctx.quadraticCurveTo(-30,22,-56,-10); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(56,-10); ctx.lineTo(5,-2); ctx.lineTo(4,14); ctx.quadraticCurveTo(30,22,56,-10); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(-54,-10); ctx.lineTo(-70,-40); ctx.moveTo(54,-10); ctx.lineTo(70,-40); ctx.stroke();
    ctx.fillStyle = '#66E800'; ctx.beginPath(); ctx.arc(-70,-42,5,0,Math.PI*2); ctx.arc(70,-42,5,0,Math.PI*2); ctx.fill();
    ctx.restore();
  }
  if (expr === 'EXP-05') {
    ctx.strokeStyle = '#FFFFFF'; ctx.lineWidth = 3;
    ctx.beginPath(); ctx.moveTo(-60,-90); ctx.lineTo(-32,-45); ctx.lineTo(-44,-40); ctx.lineTo(-18,-5); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(55,-85); ctx.lineTo(30,-40); ctx.lineTo(42,-35); ctx.lineTo(22,0); ctx.stroke();
  }
  ctx.restore();
  ctx.restore();
}

window.renderFrame = function(sc, t, localT) {
  const c = document.getElementById('c');
  const ctx = c.getContext('2d');
  const w = c.width, h = c.height;
  const punch = EASINGS.easeOutExpo(Math.min(1, localT / 0.35));
  const zoom = 1.13 - 0.13 * punch;
  const dec = Math.exp(-5 * localT);
  const shX = sc.shake ? Math.sin(localT * 60) * sc.shake * 2 * dec : 0;
  const shY = sc.shake ? Math.cos(localT * 52) * sc.shake * 2 * dec : 0;

  ctx.save();
  ctx.translate(w/2 + shX, h/2 + shY);
  ctx.scale(zoom, zoom);
  ctx.translate(-w/2, -h/2);

  draw3DEnv(ctx, w, h, sc.env, t);
  drawZanolini(ctx, w/2, h*0.60, sc, t, localT);

  // Top HUD badge
  const pop = EASINGS.easeOutBack(Math.min(1, localT / 0.32));
  ctx.save(); ctx.translate(w/2, 130); ctx.scale(pop, pop);
  ctx.fillStyle = '#0D0E14'; ctx.strokeStyle = '#66E800'; ctx.lineWidth = 6;
  ctx.beginPath(); ctx.roundRect(-230, -42, 460, 84, 24); ctx.fill(); ctx.stroke();
  ctx.font = '900 38px Impact, Arial Black, sans-serif'; ctx.textAlign = 'center';
  ctx.fillStyle = '#FFFFFF'; ctx.fillText(sc.hud, 0, 14);
  ctx.restore();

  // Bottom bold caption
  ctx.font = '900 46px Impact, Arial Black, sans-serif'; ctx.textAlign = 'center';
  ctx.lineWidth = 12; ctx.strokeStyle = '#000000';
  ctx.strokeText(sc.cap, w/2, h - 110);
  ctx.fillStyle = sc.expr === 'EXP-05' ? '#FF3B3B' : '#FFE600';
  ctx.fillText(sc.cap, w/2, h - 110);
  ctx.restore();

  return c.toDataURL('image/jpeg', 0.90).split(',')[1];
};
</script>
</body>
</html>"""


EPISODES = {
    "ep01_pepsi_caca": {
        "title": "O Caça Militar da Pepsi (1996)",
        "narration": (
            "Em 1996, a Pepsi prometeu um caça de guerra por pontos, e o Zanolini decidiu cobrar! "
            "Seattle, oito da noite. O comercial brincou: sete milhões de pontos valem um jato Harrier. "
            "Só que esqueceram de escrever que era piada! "
            "Nas letras miúdas, cada ponto custava dez centavos. "
            "Ele juntou investidores e mandou um cheque de setecentos mil dólares pra Pepsi! "
            "A empresa devolveu dois cupons de refrigerante grátis. "
            "Zanolini processou a empresa inteira, virou a maior aula de contrato do mundo. "
            "Sempre leia as letras miúdas: menos foco, mais ansiedade!"
        ),
        "scenes": [
            {"env": "runway3d", "expr": "EXP-06", "outfit": "alien", "glasses": True, "hud": "1996 · PEPSI", "cap": "UM CAÇA POR PONTOS?!", "shake": 6},
            {"env": "night3d", "expr": "EXP-01", "outfit": "brown", "glasses": False, "hud": "SEATTLE · 20H", "cap": "ZANOLINI DECIDIU COBRAR", "shake": 0},
            {"env": "sunburst3d", "expr": "EXP-10", "outfit": "yellow", "glasses": False, "hud": "7.000.000 PTS", "cap": "ESQUECERAM O 'É PIADA'", "shake": 8},
            {"env": "cosmic3d", "expr": "EXP-03", "outfit": "yellow", "glasses": False, "hud": "US$ 0,10 / PT", "cap": "BRECHA NAS LETRAS MIÚDAS!", "shake": 0},
            {"env": "sunburst3d", "expr": "EXP-03", "outfit": "brown", "glasses": True, "hud": "US$ 700.000", "cap": "MANDOU O CHEQUE PRA PEPSI!", "shake": 10},
            {"env": "night3d", "expr": "EXP-08", "outfit": "teal", "glasses": False, "hud": "2 CUPONS?!", "cap": "DEVOLVERAM 2 CUPONS...", "shake": 0},
            {"env": "sunburst3d", "expr": "EXP-05", "outfit": "alien", "glasses": False, "hud": "PROCESSO!", "cap": "PROCESSOU A EMPRESA!", "shake": 18},
            {"env": "runway3d", "expr": "EXP-07", "outfit": "yellow", "glasses": True, "hud": "-FOCO +ANSIEDADE", "cap": "LEIA AS LETRAS MIÚDAS!!", "shake": 12},
        ],
    },
    "ep02_guerra_emas": {
        "title": "A Guerra da Austrália contra Emas (1932)",
        "narration": (
            "Em 1932, um país inteiro declarou guerra contra vinte mil emas, e perdeu! "
            "Novembro, oeste da Austrália. As aves invadiram todas as fazendas. "
            "O governo mandou soldados com metralhadoras pesadas. "
            "Só que na primeira emboscada, as armas travaram e as emas correram a cinquenta por hora! "
            "Os soldados perseguiram de caminhão e bateram direto na cerca. "
            "As aves se dividiram em esquadrões táticos com vigias. "
            "O exército recuou derrotado! "
            "A Austrália tem canguru lutador e perdeu pra pássaro que nem voa!"
        ),
        "scenes": [
            {"env": "desert3d", "expr": "EXP-10", "outfit": "brown", "glasses": False, "hud": "AUSTRÁLIA · 1932", "cap": "GUERRA CONTRA EMAS?!", "shake": 8},
            {"env": "desert3d", "expr": "EXP-01", "outfit": "yellow", "glasses": False, "hud": "20.000 EMAS", "cap": "INVADIRAM AS FAZENDAS", "shake": 0},
            {"env": "sunburst3d", "expr": "EXP-04", "outfit": "stripe", "glasses": False, "hud": "EXÉRCITO ATIVADO", "cap": "MANDARAM METRALHADORAS!", "shake": 10},
            {"env": "desert3d", "expr": "EXP-08", "outfit": "yellow", "glasses": False, "hud": "50 KM/H!!", "cap": "A ARMA TRAVOU NA HORA!", "shake": 12},
            {"env": "sunburst3d", "expr": "EXP-07", "outfit": "brown", "glasses": False, "hud": "BATEU NA CERCA", "cap": "PERSEGUIÇÃO DEU ERRADO!", "shake": 16},
            {"env": "cosmic3d", "expr": "EXP-06", "outfit": "alien", "glasses": True, "hud": "TÁTICA DAS EMAS", "cap": "ELAS TINHAM VIGIAS!!", "shake": 0},
            {"env": "night3d", "expr": "EXP-05", "outfit": "stripe", "glasses": False, "hud": "DERROTA OFICIAL", "cap": "O EXÉRCITO RECUOU!", "shake": 14},
            {"env": "desert3d", "expr": "EXP-03", "outfit": "yellow", "glasses": True, "hud": "EMAS 1 × 0 PAÍS", "cap": "PÁSSARO QUE NEM VOA!!", "shake": 6},
        ],
    },
    "ep03_clipe_casa": {
        "title": "De 1 Clipe de Papel até uma Casa (2005)",
        "narration": (
            "Em 2005, um cara trocou um clipe de papel vermelho por uma casa inteira! "
            "Montreal, Canadá, julho de 2005. Ele olhou pro clipe na mesa e lançou o desafio online. "
            "Primeiro trocou por uma caneta de peixe, depois uma maçaneta, depois um gerador! "
            "Logo veio uma van, um contrato musical e uma tarde inteira com Alice Cooper. "
            "Até que conseguiu um papel real num filme de Hollywood! "
            "Uma cidade pequena quis tanto esse papel que ofereceu uma casa de dois andares. "
            "Um ano depois, sem gastar um centavo, ele entrou pela porta da própria casa!"
        ),
        "scenes": [
            {"env": "night3d", "expr": "EXP-03", "outfit": "teal", "glasses": False, "hud": "MONTREAL · 2005", "cap": "1 CLIPE POR UMA CASA?!", "shake": 0},
            {"env": "night3d", "expr": "EXP-01", "outfit": "brown", "glasses": False, "hud": "R$ 0,05", "cap": "LANÇOU O DESAFIO ONLINE", "shake": 0},
            {"env": "sunburst3d", "expr": "EXP-10", "outfit": "yellow", "glasses": False, "hud": "TROCA #4", "cap": "CANETA → GERADOR!!", "shake": 6},
            {"env": "cosmic3d", "expr": "EXP-03", "outfit": "yellow", "glasses": True, "hud": "TROCA #9", "cap": "VAN + CONTRATO MUSICAL!", "shake": 8},
            {"env": "sunburst3d", "expr": "EXP-06", "outfit": "alien", "glasses": True, "hud": "HOLLYWOOD!", "cap": "PAPEL EM FILME REAL!", "shake": 10},
            {"env": "cosmic3d", "expr": "EXP-05", "outfit": "yellow", "glasses": False, "hud": "OFERTA FINAL", "cap": "UMA CASA DE 2 ANDARES!", "shake": 16},
            {"env": "night3d", "expr": "EXP-03", "outfit": "teal", "glasses": True, "hud": "R$ 0 GASTOS", "cap": "ENTROU NA PRÓPRIA CASA!", "shake": 0},
        ],
    },
}


async def generate_tts(text: str, out_mp3: Path):
    comm = edge_tts.Communicate(text, voice="pt-BR-AntonioNeural", rate="+14%")
    await comm.save(str(out_mp3))


def audio_duration(path: Path) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path),
    ], text=True).strip()
    return float(out)


def render_episode(ep_key: str, ep_data: dict, page):
    mp3_path = OUTPUT / f"{ep_key}.mp3"
    mp4_path = OUTPUT / f"{ep_key}.mp4"
    dur = audio_duration(mp3_path)
    scenes = ep_data["scenes"]
    fps = 20
    total_frames = int(dur * fps)
    scene_dur = dur / len(scenes)

    # Pipe JPEG frames straight to ffmpeg for speed
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "image2pipe", "-vcodec", "mjpeg", "-r", str(fps), "-i", "-",
        "-i", str(mp3_path),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast", "-crf", "21",
        "-c:a", "aac", "-b:a", "128k", "-shortest",
        str(mp4_path),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(total_frames):
        t = f / fps
        idx = min(len(scenes) - 1, int(t / scene_dur))
        local_t = t - idx * scene_dur
        b64 = page.evaluate("([sc, t, lt]) => window.renderFrame(sc, t, lt)", [scenes[idx], t, local_t])
        proc.stdin.write(base64.b64decode(b64))
    proc.stdin.close()
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg failed for {ep_key}")
    print(f"Rendered {mp4_path.name}: {dur:.2f}s ({len(scenes)} scenes, {scene_dur:.2f}s/scene, {mp4_path.stat().st_size//1024} KB)")


async def generate_all_tts():
    for k, v in EPISODES.items():
        mp3_path = OUTPUT / f"{k}.mp3"
        await generate_tts(v["narration"], mp3_path)
        print(f"TTS generated: {mp3_path.name} ({mp3_path.stat().st_size//1024} KB)")


def main():
    # Save project JSONs for reuse
    for k, v in EPISODES.items():
        (STUDIO / "projects" / f"{k}.json").write_text(json.dumps(v, indent=2, ensure_ascii=False))

    # Generate all PT-BR voiceovers before starting Playwright
    asyncio.run(generate_all_tts())

    html_path = STUDIO / "scripts" / "_render_stage.html"
    html_path.write_text(RENDER_HTML)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 720, "height": 1280})
        page.goto(html_path.as_uri())
        for k, v in EPISODES.items():
            render_episode(k, v, page)
        browser.close()


if __name__ == "__main__":
    main()
