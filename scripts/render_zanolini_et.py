#!/usr/bin/env python3
"""
Zanolini Studio — Episode C Adaptation: "O Segredo do Roupão de ET"
Features:
- Real Speed Graph / Velocity-Based Animation (true Cubic-Bezier + velocity derivative -> squash/stretch + whip/brake)
- Exact per-scene PT-BR TTS sync (edge-tts pt-BR-AntonioNeural)
- 20 scenes, 2D bold-outlined characters (Zanolini in ET Bathrobe, Kauã, Seu Jair, Enzo young & ghost)
  over textured 3D/2.5D environments (stadium, asylum, auction, school, pouring rain, neon UFO tractor beam)
- Encodes 720x1280 24fps H.264/AAC MP4 + updates local library with roupa_07_roupao_et_zanolini.
"""

import asyncio
import base64
import json
import subprocess
from pathlib import Path

import edge_tts
from playwright.sync_api import sync_playwright

STUDIO = Path("/home/antigravity/zanolini_studio")
OUT_DIR = STUDIO / "output"
TMP_AUDIO = OUT_DIR / "_ep04_audio"
OUT_DIR.mkdir(parents=True, exist_ok=True)
TMP_AUDIO.mkdir(parents=True, exist_ok=True)

SCENES = [
    {"id": 1, "vel": "VEL-01", "env": "night3d", "actor": "zanolini", "expr": "EXP-03", "glasses": False, "robeGlow": False, "hud": "NESSE MUNDO · REGRA", "counter": "+1", "cap": "SÓ VIVE SE FALAM SEU NOME",
     "text": "Nesse mundo, você só vive enquanto alguém fala o seu nome."},
    {"id": 2, "vel": "VEL-02", "env": "night3d", "actor": "zanolini", "expr": "EXP-03", "glasses": False, "robeGlow": False, "hud": "+1 DIA DE VIDA", "counter": "+1", "cap": "CADA VEZ = MAIS 1 DIA!",
     "text": "Cada vez que falam, você ganha mais um dia de vida."},
    {"id": 3, "vel": "VEL-04", "env": "asylum3d", "actor": "jair", "expr": "EXP-09", "glasses": False, "robeGlow": False, "hud": "SEU JAIR · 0 DIAS", "counter": "0", "cap": "PAROU DE FALAR... SOME!",
     "text": "E quando param de falar... você some."},
    {"id": 4, "vel": "VEL-01", "env": "stadium3d", "actor": "kaua", "expr": "EXP-03", "glasses": False, "robeGlow": False, "hud": "ATACANTE KAUÃ", "counter": "182.500", "cap": "500 ANOS GARANTIDOS!",
     "text": "O atacante Kauã ouve um estádio inteiro gritar o nome dele: quinhentos anos garantidos!"},
    {"id": 5, "vel": "VEL-05", "env": "auction3d", "actor": "enzo_young", "expr": "EXP-04", "glasses": False, "robeGlow": False, "hud": "LEILÃO DE NOMES", "counter": "R$ 2M", "cap": "NOME VIROU FORTUNA!",
     "text": "Por isso, nome virou a coisa mais cara do planeta."},
    {"id": 6, "vel": "VEL-02", "env": "school3d", "actor": "enzo_choir", "expr": "EXP-04", "glasses": False, "robeGlow": False, "hud": "ENZO · CORAL PAGO", "counter": "42.000", "cap": "CORAL CANTANDO O DIA TODO!",
     "text": "Na escola tinha o Enzo. O pai pagava um coral inteiro pra cantar o nome dele o dia todo."},
    {"id": 7, "vel": "VEL-04", "env": "school3d", "actor": "zanolini", "expr": "EXP-01", "glasses": False, "robeGlow": False, "hud": "NO FUNDO DA SALA", "counter": "???", "cap": "TINHA O ZANOLINI...",
     "text": "E no fundo da sala... tinha o Zanolini."},
    {"id": 8, "vel": "VEL-02", "env": "night3d", "actor": "zanolini_robe_close", "expr": "EXP-10", "glasses": False, "robeGlow": True, "hud": "O ROUPÃO DE ET", "counter": "👽", "cap": "NUNCA TIRAVA O ROUPÃO DE ET!",
     "text": "Ele nunca tirava um roupão preto bizarro cheio de ET verde."},
    {"id": 9, "vel": "VEL-01", "env": "school3d", "actor": "bully_scene", "expr": "EXP-01", "glasses": False, "robeGlow": False, "hud": "ZOADO NA ESCOLA", "counter": "+1", "cap": "'ESQUISITO DO ROUPÃO DE ET!'",
     "text": "O Enzo ria toda hora: sai daqui, esquisito do roupão de ET! Ninguém vai lembrar de você!"},
    {"id": 10, "vel": "VEL-04", "env": "night3d", "actor": "zanolini", "expr": "EXP-02", "glasses": False, "robeGlow": False, "hud": "PELA REGRA...", "counter": "1", "cap": "DEVIA TER SUMIDO NO 1º MÊS",
     "text": "Pela regra, o Zanolini devia ter sumido no primeiro mês."},
    {"id": 11, "vel": "VEL-03", "env": "sunburst3d", "actor": "zanolini", "expr": "EXP-10", "glasses": False, "robeGlow": True, "hud": "CONTADOR DISPAROU!", "counter": "580.420", "cap": "NÃO PARAVA DE SUBIR!!",
     "text": "Só que o número em cima da cabeça dele não parava de subir!"},
    {"id": 12, "vel": "VEL-05", "env": "cosmic3d", "actor": "zanolini", "expr": "EXP-05", "glasses": False, "robeGlow": True, "hud": "PASSOU TODO MUNDO!", "counter": "999.999+", "cap": "PASSOU ENZO E KAUÃ!!",
     "text": "Passou o Enzo, passou o Kauã, e nenhum médico conseguiu explicar."},
    {"id": 13, "vel": "VEL-04", "env": "rain3d", "actor": "clock80", "expr": "EXP-09", "glasses": False, "robeGlow": False, "hud": "80 ANOS DEPOIS", "counter": "80 ANOS", "cap": "A TURMA INTEIRA SUMIU...",
     "text": "Oitenta anos depois, a turma inteira já tinha sumido."},
    {"id": 14, "vel": "VEL-04", "env": "rain3d", "actor": "enzo_ghost", "expr": "EXP-08", "glasses": False, "robeGlow": False, "hud": "ENZO · 1 DIA", "counter": "1", "cap": "O CORAL PAROU DE CANTAR...",
     "text": "O dinheiro do Enzo acabou, e o coral parou de cantar."},
    {"id": 15, "vel": "VEL-05", "env": "rain3d", "actor": "enzo_ghost", "expr": "EXP-08", "glasses": False, "robeGlow": False, "hud": "NOITE DE CHUVA", "counter": "0", "cap": "BATEU NA ÚLTIMA PORTA!",
     "text": "Numa noite de chuva, velho e quase transparente, o Enzo bateu na porta do único colega vivo."},
    {"id": 16, "vel": "VEL-01", "env": "rain3d", "actor": "zanolini", "expr": "EXP-03", "glasses": False, "robeGlow": True, "hud": "SEM ENVELHECER!", "counter": "∞", "cap": "ZANOLINI ESTAVA IDÊNTICO!",
     "text": "A porta abriu, e o Zanolini não tinha envelhecido um único dia, usando o mesmo roupão de ET."},
    {"id": 17, "vel": "VEL-02", "env": "rain3d", "actor": "enzo_ghost", "expr": "EXP-08", "glasses": False, "robeGlow": False, "hud": "ENZO GELOU...", "counter": "0", "cap": "'QUAL É O SEU SEGREDO?!'",
     "text": "O Enzo gelou: por favor, qual é o seu segredo?"},
    {"id": 18, "vel": "VEL-03", "env": "blackout_neon", "actor": "zanolini", "expr": "EXP-06", "glasses": True, "robeGlow": True, "hud": "MODO ALIEN ATIVADO", "counter": "∞", "cap": "BOTOU OS ÓCULOS DE ET!!",
     "text": "O Zanolini ajeitou o roupão de ET, puxou os óculos verdes e sorriu."},
    {"id": 19, "vel": "VEL-05", "env": "ufo_rain3d", "actor": "zanolini_ufo", "expr": "EXP-06", "glasses": True, "robeGlow": True, "hud": "UNIFORME ORIGINAL!", "counter": "∞", "cap": "ELE SEMPRE FOI UM ALIEN!!",
     "text": "Segredo? Eu nunca fui desse planeta. Esse roupão não é fantasia... é o meu uniforme!"},
    {"id": 20, "vel": "VEL-02", "env": "ufo_beam3d", "actor": "zanolini_beam", "expr": "EXP-03", "glasses": True, "robeGlow": True, "hud": "-FOCO +ANSIEDADE", "counter": "∞", "cap": "ATÉ A PRÓXIMA GALÁXIA! 🛸",
     "text": "E todo dia o mundo inteiro fala ET. Menos foco, mais ansiedade... até a próxima galáxia!"},
]


STAGE_HTML = r"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8"><style>body{margin:0;background:#000;overflow:hidden;}</style></head>
<body>
<canvas id="c" width="720" height="1280"></canvas>
<script>
// ===== TRUE CUBIC BEZIER + SPEED GRAPH VELOCITY DERIVATIVE =====
function bezierAxis(t, p1, p2) {
  const u = 1 - t;
  return 3*u*u*t*p1 + 3*u*t*t*p2 + t*t*t;
}
function cubicBezier(x1, y1, x2, y2, x) {
  if (x <= 0) return 0;
  if (x >= 1) return 1;
  let lo = 0, hi = 1, t = x;
  for (let i = 0; i < 14; i++) {
    const bx = bezierAxis(t, x1, x2);
    if (Math.abs(bx - x) < 1e-4) break;
    if (bx < x) lo = t; else hi = t;
    t = (lo + hi) * 0.5;
  }
  return bezierAxis(t, y1, y2);
}

const VEL_CURVES = {
  'VEL-01': { bz: [0.08, 0.92, 0.18, 1.0], dur: 0.36, slideX: 160, zoomFrom: 1.15, shake: 0 },
  'VEL-02': { bz: [0.34, 1.56, 0.64, 1.0], dur: 0.40, slideX: 0,   zoomFrom: 0.86, shake: 0 },
  'VEL-03': { bz: [0.68, -0.55, 0.27, 1.55], dur: 0.48, slideX: 0, zoomFrom: 0.84, shake: 14, impact: true },
  'VEL-04': { bz: [0.76, 0.0, 0.24, 1.0],  dur: 1.60, slideX: 0,   zoomFrom: 1.00, zoomTo: 1.11, shake: 0 },
  'VEL-05': { bz: [0.70, 0.0, 0.84, 0.0],  dur: 0.24, slideX: 0,   zoomFrom: 1.22, shake: 20, impact: true },
};

function evalVelocity(velKey, localT) {
  const cfg = VEL_CURVES[velKey] || VEL_CURVES['VEL-01'];
  const u = Math.min(1, Math.max(0, localT / cfg.dur));
  const [x1, y1, x2, y2] = cfg.bz;
  const p = cubicBezier(x1, y1, x2, y2, u);
  const eps = 0.015;
  const p2 = cubicBezier(x1, y1, x2, y2, Math.min(1, u + eps));
  const speed = Math.abs(p2 - p) / eps; // instantaneous speed graph derivative!
  return { p, speed, cfg, u };
}

// ===== 3D TEXTURED ENVIRONMENTS =====
function drawEnv(ctx, w, h, env, t) {
  if (env === 'night3d') {
    const g = ctx.createLinearGradient(0,0,0,h);
    g.addColorStop(0,'#060612'); g.addColorStop(1,'#1E1634');
    ctx.fillStyle=g; ctx.fillRect(0,0,w,h);
    ctx.fillStyle='rgba(217,75,114,0.22)'; ctx.fillRect(72,220,175,350);
    ctx.fillStyle='rgba(102,232,0,0.16)'; ctx.fillRect(470,240,175,330);
    const lg=ctx.createRadialGradient(w/2,h*0.5,20,w/2,h*0.5,360);
    lg.addColorStop(0,'rgba(253,234,157,0.28)'); lg.addColorStop(1,'rgba(0,0,0,0)');
    ctx.fillStyle=lg; ctx.fillRect(0,0,w,h);
  } else if (env === 'asylum3d') {
    const g = ctx.createLinearGradient(0,0,0,h);
    g.addColorStop(0,'#242933'); g.addColorStop(0.64,'#3B4252'); g.addColorStop(0.64,'#1E222A'); g.addColorStop(1,'#11141A');
    ctx.fillStyle=g; ctx.fillRect(0,0,w,h);
    // Cold window beam
    ctx.fillStyle='rgba(180,210,240,0.14)';
    ctx.beginPath(); ctx.moveTo(80,180); ctx.lineTo(280,180); ctx.lineTo(480,1080); ctx.lineTo(140,1080); ctx.closePath(); ctx.fill();
    ctx.strokeStyle='#151820'; ctx.lineWidth=8; ctx.strokeRect(80,180,200,260);
  } else if (env === 'stadium3d') {
    const g = ctx.createLinearGradient(0,0,0,h);
    g.addColorStop(0,'#0E1F40'); g.addColorStop(0.55,'#234778'); g.addColorStop(0.55,'#226B35'); g.addColorStop(1,'#10401D');
    ctx.fillStyle=g; ctx.fillRect(0,0,w,h);
    // Crowd dots in stands
    for(let i=0;i<180;i++){
      ctx.fillStyle=['#FFE600','#FF5252','#4DC3FF','#FFFFFF','#66E800'][i%5];
      ctx.beginPath(); ctx.arc((i*47)%w, 160 + ((i*29)%460), 6, 0, Math.PI*2); ctx.fill();
    }
    // Field lines in perspective
    ctx.strokeStyle='rgba(255,255,255,0.55)'; ctx.lineWidth=5;
    ctx.beginPath(); ctx.ellipse(w/2, h*0.78, 220, 75, 0, 0, Math.PI*2); ctx.stroke();
    // Confetti falling
    for(let i=0;i<36;i++){
      ctx.fillStyle=['#FFE600','#66E800','#FFFFFF','#4DC3FF'][i%4];
      ctx.fillRect((i*67 + t*35)%w, ((i*91 + t*160)%h), 10, 6);
    }
  } else if (env === 'auction3d') {
    const g = ctx.createLinearGradient(0,0,0,h);
    g.addColorStop(0,'#24140A'); g.addColorStop(0.62,'#5C3416'); g.addColorStop(1,'#1A0D06');
    ctx.fillStyle=g; ctx.fillRect(0,0,w,h);
    const sp=ctx.createRadialGradient(w/2,h*0.35,30,w/2,h*0.45,420);
    sp.addColorStop(0,'rgba(255,222,120,0.38)'); sp.addColorStop(1,'rgba(0,0,0,0)');
    ctx.fillStyle=sp; ctx.fillRect(0,0,w,h);
  } else if (env === 'school3d') {
    const g = ctx.createLinearGradient(0,0,0,h);
    g.addColorStop(0,'#ECE3CE'); g.addColorStop(0.66,'#D5C7AA'); g.addColorStop(0.66,'#7D5438'); g.addColorStop(1,'#4A301F');
    ctx.fillStyle=g; ctx.fillRect(0,0,w,h);
    // Lockers in perspective
    [['#4C7EB8',45],['#5C9E75',185],['#E5B82E',325],['#4C7EB8',465],['#5C9E75',605]].forEach(([col,lx])=>{
      ctx.fillStyle=col; ctx.strokeStyle='#1C1E26'; ctx.lineWidth=4;
      ctx.fillRect(lx,300,120,480); ctx.strokeRect(lx,300,120,480);
      ctx.fillStyle='rgba(0,0,0,0.22)'; ctx.fillRect(lx+18,340,84,12); ctx.fillRect(lx+18,364,84,12);
    });
  } else if (env === 'sunburst3d') {
    const g = ctx.createRadialGradient(w/2,h*0.5,30,w/2,h*0.5,h*0.7);
    g.addColorStop(0,'#66E800'); g.addColorStop(0.35,'#1C4D10'); g.addColorStop(1,'#070D09');
    ctx.fillStyle=g; ctx.fillRect(0,0,w,h);
    ctx.save(); ctx.translate(w/2,h*0.52); ctx.rotate(t*0.55);
    for(let i=0;i<18;i++){ctx.rotate(Math.PI/9);ctx.fillStyle='rgba(180,255,102,0.12)';
      ctx.beginPath();ctx.moveTo(0,0);ctx.lineTo(-42,-920);ctx.lineTo(42,-920);ctx.closePath();ctx.fill();}
    ctx.restore();
  } else if (env === 'cosmic3d') {
    const g = ctx.createLinearGradient(0,0,0,h);
    g.addColorStop(0,'#02010A'); g.addColorStop(0.55,'#191638'); g.addColorStop(1,'#092116');
    ctx.fillStyle=g; ctx.fillRect(0,0,w,h);
    for(let i=0;i<80;i++){ctx.fillStyle='#FFFFFF';ctx.globalAlpha=0.35+0.6*((i+Math.floor(t*8))%3)/3;ctx.fillRect((i*131)%w,(i*89)%h,3,3);}
    ctx.globalAlpha=1;
    ctx.strokeStyle='rgba(102,232,0,0.26)'; ctx.lineWidth=2.5;
    const hz=h*0.66;
    for(let i=-6;i<=6;i++){ctx.beginPath();ctx.moveTo(w/2+i*36,hz);ctx.lineTo(w/2+i*190,h);ctx.stroke();}
  } else if (env === 'blackout_neon') {
    ctx.fillStyle='#030506'; ctx.fillRect(0,0,w,h);
    const ng=ctx.createRadialGradient(w/2,h*0.52,30,w/2,h*0.52,360);
    ng.addColorStop(0,'rgba(102,232,0,0.34)'); ng.addColorStop(1,'rgba(0,0,0,0)');
    ctx.fillStyle=ng; ctx.fillRect(0,0,w,h);
  } else {
    // rain3d, ufo_rain3d, ufo_beam3d
    const g = ctx.createLinearGradient(0,0,0,h);
    g.addColorStop(0,'#050A14'); g.addColorStop(0.62,'#14243B'); g.addColorStop(0.62,'#101520'); g.addColorStop(1,'#06080D');
    ctx.fillStyle=g; ctx.fillRect(0,0,w,h);

    // Giant Glowing UFO in sky for ufo_rain3d / ufo_beam3d!
    if (env === 'ufo_rain3d' || env === 'ufo_beam3d') {
      const uy = 260 + Math.sin(t * 4) * 14;
      if (env === 'ufo_beam3d') {
        const bg = ctx.createLinearGradient(w/2, uy+40, w/2, h);
        bg.addColorStop(0,'rgba(102,232,0,0.58)'); bg.addColorStop(1,'rgba(102,232,0,0.08)');
        ctx.fillStyle=bg;
        ctx.beginPath(); ctx.moveTo(w/2-90, uy+35); ctx.lineTo(w/2+90, uy+35); ctx.lineTo(w/2+290, h); ctx.lineTo(w/2-290, h); ctx.closePath(); ctx.fill();
      }
      ctx.save(); ctx.translate(w/2, uy);
      ctx.shadowColor='#66E800'; ctx.shadowBlur=32;
      ctx.fillStyle='#1F2937'; ctx.strokeStyle='#0D0D12'; ctx.lineWidth=7;
      ctx.beginPath(); ctx.ellipse(0, 20, 210, 56, 0, 0, Math.PI*2); ctx.fill(); ctx.stroke();
      ctx.fillStyle='#66E800';
      ctx.beginPath(); ctx.arc(0, 2, 86, Math.PI, 0); ctx.closePath(); ctx.fill(); ctx.stroke();
      for(let k=-3;k<=3;k++){
        ctx.fillStyle = ((k + Math.floor(t*10))%2===0) ? '#B4FF66' : '#66E800';
        ctx.beginPath(); ctx.arc(k*50, 26, 12, 0, Math.PI*2); ctx.fill();
      }
      ctx.restore();
    }

    // Animated 3D diagonal rain streaks
    ctx.strokeStyle='rgba(180,220,255,0.32)'; ctx.lineWidth=2.4;
    for(let i=0;i<90;i++){
      const rx = (i*83 + t*140) % (w+120) - 60;
      const ry = (i*137 + t*780) % (h+120) - 60;
      ctx.beginPath(); ctx.moveTo(rx, ry); ctx.lineTo(rx-12, ry+42); ctx.stroke();
    }
  }
  // Film grain + vignette
  ctx.fillStyle='rgba(255,255,255,0.032)';
  const seed = Math.floor(t*24);
  for(let i=0;i<220;i++){ ctx.fillRect((i*193+seed*47)%w, (i*107+seed*29)%h, 3, 3); }
  const vg=ctx.createRadialGradient(w/2,h/2,w*0.35,w/2,h/2,h*0.65);
  vg.addColorStop(0,'rgba(0,0,0,0)'); vg.addColorStop(1,'rgba(4,5,10,0.48)');
  ctx.fillStyle=vg; ctx.fillRect(0,0,w,h);
}

// ===== DRAW ZANOLINI WEARING THE ICONIC ET BATHROBE (ROUPÃO DE ET!) =====
function drawZanoliniET(ctx, cx, cy, scale, opts) {
  const { expr, glasses, robeGlow, t, sx = 1, sy = 1, followLag = 0, joinha = false } = opts;
  ctx.save();
  ctx.translate(cx, cy);
  ctx.scale(scale * sx, scale * sy);

  // Contact shadow
  ctx.fillStyle='rgba(0,0,0,0.4)';
  ctx.beginPath(); ctx.ellipse(0, 178, 92, 20, 0, 0, Math.PI*2); ctx.fill();

  // Neon aura when robe glows or Alien mode active
  if (robeGlow || glasses) {
    const ag = ctx.createRadialGradient(0, 15, 45, 0, 15, 175);
    ag.addColorStop(0, 'rgba(102,232,0,0.45)'); ag.addColorStop(1, 'rgba(102,232,0,0)');
    ctx.fillStyle=ag; ctx.beginPath(); ctx.arc(0, 15, 175, 0, Math.PI*2); ctx.fill();
  }

  ctx.shadowColor = (robeGlow || glasses) ? '#66E800' : '#FDEA9D';
  ctx.shadowBlur = (robeGlow || glasses) ? 22 : 10;

  // === ROUPÃO DE ET (TORSO) ===
  ctx.beginPath();
  ctx.moveTo(-88, 175);
  ctx.bezierCurveTo(-88, 74, -56, 42, 0, 42);
  ctx.bezierCurveTo(56, 42, 88, 74, 88, 175);
  ctx.closePath();
  const rg = ctx.createLinearGradient(0,42,0,175);
  rg.addColorStop(0,'#1D222D'); rg.addColorStop(1,'#0A0C12');
  ctx.fillStyle=rg; ctx.fill();

  // ET & UFO neon prints clipped inside the bathrobe
  ctx.save(); ctx.clip();
  ctx.shadowColor='#66E800'; ctx.shadowBlur = robeGlow ? 14 : 4;
  [[-46,108,-0.2],[46,108,0.22],[-40,158,0.12]].forEach(([ax,ay,rot])=>{
    ctx.save(); ctx.translate(ax,ay); ctx.rotate(rot);
    ctx.fillStyle='#66E800'; ctx.strokeStyle='#0D0D12'; ctx.lineWidth=2;
    ctx.beginPath(); ctx.ellipse(0,0,11,14,0,0,Math.PI*2); ctx.fill(); ctx.stroke();
    ctx.fillStyle='#0D0D12';
    ctx.beginPath(); ctx.ellipse(-4,-1,2.6,4.5,-0.3,0,Math.PI*2); ctx.fill();
    ctx.beginPath(); ctx.ellipse(4,-1,2.6,4.5,0.3,0,Math.PI*2); ctx.fill();
    ctx.restore();
  });
  // Mini UFO print on robe
  ctx.save(); ctx.translate(42,158);
  ctx.fillStyle='#CBD5E1'; ctx.beginPath(); ctx.ellipse(0,3,16,6,0,0,Math.PI*2); ctx.fill();
  ctx.fillStyle='#66E800'; ctx.beginPath(); ctx.arc(0,1,8,Math.PI,0); ctx.fill();
  ctx.restore();
  ctx.restore();

  // Bathrobe shawl collar (V-neck) + neon trim + belt
  ctx.shadowBlur=0; ctx.strokeStyle='#0D0D12'; ctx.lineWidth=5.5;
  ctx.beginPath();
  ctx.moveTo(-88, 175); ctx.bezierCurveTo(-88, 74, -56, 42, 0, 42);
  ctx.bezierCurveTo(56, 42, 88, 74, 88, 175); ctx.closePath(); ctx.stroke();

  ctx.fillStyle='#262D3D';
  ctx.beginPath(); ctx.moveTo(-42,45); ctx.lineTo(0,124); ctx.lineTo(42,45); ctx.lineTo(24,45); ctx.lineTo(0,94); ctx.lineTo(-24,45); ctx.closePath();
  ctx.fill(); ctx.stroke();
  // Glowing green collar trim
  ctx.strokeStyle='#66E800'; ctx.lineWidth=2.8;
  ctx.beginPath(); ctx.moveTo(-38,48); ctx.lineTo(0,120); ctx.lineTo(38,48); ctx.stroke();
  // Bathrobe waist belt + knot
  ctx.fillStyle='#2E364A'; ctx.strokeStyle='#0D0D12'; ctx.lineWidth=4.5;
  ctx.beginPath(); ctx.roundRect(-84, 128, 168, 16, 6); ctx.fill(); ctx.stroke();
  ctx.fillStyle='#66E800'; ctx.beginPath(); ctx.arc(0, 136, 9, 0, Math.PI*2); ctx.fill(); ctx.stroke();

  // Optional thumbs-up hand
  if (joinha) {
    ctx.save(); ctx.translate(106, 86 + Math.sin(t*10)*4);
    ctx.fillStyle='#F2C4A2'; ctx.strokeStyle='#0D0D12'; ctx.lineWidth=4.5;
    ctx.beginPath(); ctx.roundRect(-10,-40,18,46,9); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.roundRect(-24,0,48,42,14); ctx.fill(); ctx.stroke();
    ctx.restore();
  }

  // === HEAD GROUP (with VEL-06 secondary lag) ===
  ctx.save();
  ctx.translate(followLag * 0.4, -32 + Math.sin(t * 4) * 3);

  // Silver hoop earring (swings slightly with follow-through)
  ctx.beginPath(); ctx.arc(73 + followLag*0.2, 16, 7.5, 0, Math.PI*2);
  ctx.strokeStyle='#D8DEE9'; ctx.lineWidth=3.8; ctx.stroke();

  // Circular face
  const fg = ctx.createRadialGradient(-18,-18,12,0,0,78);
  fg.addColorStop(0,'#F8D4B7'); fg.addColorStop(0.75,'#F2C4A2'); fg.addColorStop(1,'#D19773');
  ctx.fillStyle=fg; ctx.strokeStyle='#0D0D12'; ctx.lineWidth=5.5;
  ctx.beginPath(); ctx.arc(0,0,72,0,Math.PI*2); ctx.fill(); ctx.stroke();

  // Hair + blonde highlights
  ctx.save(); ctx.translate(followLag*0.25, 0);
  ctx.fillStyle='#3A281E';
  ctx.beginPath();
  ctx.moveTo(-71,-8); ctx.bezierCurveTo(-76,-58,-36,-84,6,-81);
  ctx.bezierCurveTo(50,-78,77,-48,72,-6);
  ctx.bezierCurveTo(58,-24,40,-28,22,-21);
  ctx.bezierCurveTo(10,-33,-10,-31,-24,-20);
  ctx.bezierCurveTo(-44,-27,-58,-22,-71,-8); ctx.closePath(); ctx.fill(); ctx.stroke();
  ctx.fillStyle='#E6D29B'; ctx.lineWidth=2.5;
  ctx.beginPath();
  ctx.moveTo(-42,-64); ctx.lineTo(-22,-32); ctx.lineTo(-10,-68);
  ctx.lineTo(10,-30); ctx.lineTo(30,-63); ctx.lineTo(44,-33);
  ctx.quadraticCurveTo(8,-76,-42,-64); ctx.closePath(); ctx.fill(); ctx.stroke();
  ctx.restore();

  // Eyes
  const eyeY = -4;
  ctx.lineWidth=4; ctx.strokeStyle='#0D0D12';
  if (expr === 'EXP-06') {
    [-24,24].forEach(ex=>{
      const eg=ctx.createRadialGradient(ex,eyeY,2,ex,eyeY,22);
      eg.addColorStop(0,'#FFFFFF'); eg.addColorStop(0.45,'#66E800'); eg.addColorStop(1,'rgba(102,232,0,0)');
      ctx.fillStyle=eg; ctx.beginPath(); ctx.arc(ex,eyeY,22,0,Math.PI*2); ctx.fill();
      ctx.beginPath(); ctx.arc(ex,eyeY,13,0,Math.PI*2); ctx.stroke();
    });
  } else {
    const tiny = (expr==='EXP-05'||expr==='EXP-08'||expr==='EXP-10');
    const pr = tiny ? 3.8 : 6.8;
    [-24,24].forEach(ex=>{
      ctx.fillStyle='#FFFFFF'; ctx.beginPath(); ctx.ellipse(ex,eyeY,13.5,15,0,0,Math.PI*2); ctx.fill(); ctx.stroke();
      const px = ex + (expr==='EXP-02'?4:(expr==='EXP-10'?Math.sin(t*16)*3:2));
      ctx.fillStyle='#141215'; ctx.beginPath(); ctx.arc(px,eyeY,pr,0,Math.PI*2); ctx.fill();
      ctx.fillStyle='#FFFFFF'; ctx.beginPath(); ctx.arc(px+2,eyeY-3,2.2,0,Math.PI*2); ctx.fill();
      if (expr==='EXP-01'){
        ctx.fillStyle='#F2C4A2'; ctx.fillRect(ex-15,eyeY-17,30,15);
        ctx.beginPath(); ctx.moveTo(ex-14,eyeY-2); ctx.lineTo(ex+14,eyeY-2); ctx.stroke();
      }
    });
  }

  // Brows
  ctx.strokeStyle='#221916'; ctx.lineWidth=5.5; ctx.lineCap='round';
  if (expr==='EXP-05'){ ctx.beginPath(); ctx.moveTo(-42,-26); ctx.lineTo(-10,-16); ctx.moveTo(42,-26); ctx.lineTo(10,-16); ctx.stroke(); }
  else if (expr==='EXP-10'){ ctx.beginPath(); ctx.moveTo(-42,-32); ctx.quadraticCurveTo(-24,-40,-10,-26); ctx.moveTo(10,-20); ctx.lineTo(42,-24); ctx.stroke(); }
  else { ctx.beginPath(); ctx.moveTo(-40,-24); ctx.quadraticCurveTo(-24,-30,-10,-23); ctx.moveTo(10,-23); ctx.quadraticCurveTo(24,-30,40,-24); ctx.stroke(); }

  // Signature Mustache (VEL-06 lag + speech bounce)
  ctx.save(); ctx.translate(followLag*0.3, 24 + Math.sin(t*22)*2.4);
  ctx.fillStyle='#221916'; ctx.strokeStyle='#0D0D12'; ctx.lineWidth=2;
  ctx.beginPath(); ctx.moveTo(-27,4); ctx.bezierCurveTo(-18,-9,-4,-8,0,-2); ctx.bezierCurveTo(4,-8,18,-9,27,4);
  ctx.bezierCurveTo(16,8,6,5,0,4); ctx.bezierCurveTo(-6,5,-16,8,-27,4); ctx.fill(); ctx.stroke();
  ctx.restore();

  // Mouth
  ctx.strokeStyle='#0D0D12'; ctx.lineWidth=4;
  if (expr==='EXP-01'||expr==='EXP-02'){ ctx.beginPath(); ctx.moveTo(-14,38); ctx.lineTo(14,38); ctx.stroke(); }
  else if (expr==='EXP-05'){
    ctx.fillStyle='#FFFFFF'; ctx.beginPath(); ctx.roundRect(-26,30,52,24,7); ctx.fill(); ctx.stroke();
    ctx.lineWidth=2; ctx.beginPath(); ctx.moveTo(-26,42); ctx.lineTo(26,42);
    [-12,0,12].forEach(tx=>{ctx.moveTo(tx,30);ctx.lineTo(tx,54);}); ctx.stroke();
  } else {
    const open = 14 + Math.abs(Math.sin(t*18))*11;
    ctx.fillStyle='#FFFFFF'; ctx.beginPath(); ctx.moveTo(-22,34); ctx.quadraticCurveTo(0,34+open,22,34); ctx.closePath(); ctx.fill(); ctx.stroke();
  }

  // Neon Alien Glasses
  if (glasses) {
    ctx.save(); ctx.shadowColor='#66E800'; ctx.shadowBlur=16;
    ctx.strokeStyle='#66E800'; ctx.fillStyle='rgba(11,31,6,0.92)'; ctx.lineWidth=4.2;
    ctx.beginPath(); ctx.moveTo(-58,-10); ctx.lineTo(-5,-2); ctx.lineTo(-4,15); ctx.quadraticCurveTo(-30,24,-58,-10); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(58,-10); ctx.lineTo(5,-2); ctx.lineTo(4,15); ctx.quadraticCurveTo(30,24,58,-10); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(-56,-10); ctx.lineTo(-74,-44); ctx.moveTo(56,-10); ctx.lineTo(74,-44); ctx.stroke();
    ctx.fillStyle='#66E800'; ctx.beginPath(); ctx.arc(-74,-46,5.5,0,Math.PI*2); ctx.arc(74,-46,5.5,0,Math.PI*2); ctx.fill();
    ctx.restore();
  }
  ctx.restore();
  ctx.restore();
}

// ===== SUPPORTING CAST (2D @historiasdertr) =====
function drawCast(ctx, w, h, actor, t, localT, sx, sy) {
  ctx.save(); ctx.translate(w/2, h*0.60); ctx.scale(1.85*sx, 1.85*sy);
  if (actor === 'jair') {
    const fade = Math.max(0.18, 1 - localT * 0.42);
    // Chair + empty coat left behind
    ctx.fillStyle='#5C4033'; ctx.strokeStyle='#0D0D12'; ctx.lineWidth=5;
    ctx.beginPath(); ctx.roundRect(-85, 20, 170, 160, 18); ctx.fill(); ctx.stroke();
    ctx.fillStyle='#64748B';
    ctx.beginPath(); ctx.moveTo(-64,175); ctx.bezierCurveTo(-64,84,-42,56,0,56); ctx.bezierCurveTo(42,56,64,84,64,175); ctx.closePath(); ctx.fill(); ctx.stroke();
    // Fading ghostly old man head
    ctx.globalAlpha = fade;
    ctx.fillStyle='#E2E8F0'; ctx.beginPath(); ctx.arc(0,-24,62,0,Math.PI*2); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.arc(-20,-24,10,0.2*Math.PI,0.8*Math.PI); ctx.stroke();
    ctx.beginPath(); ctx.arc(20,-24,10,0.2*Math.PI,0.8*Math.PI); ctx.stroke();
    ctx.globalAlpha = 1;
  } else if (actor === 'kaua') {
    // Brazil-style football jersey + arms up
    ctx.fillStyle='#F4D03F'; ctx.strokeStyle='#0D0D12'; ctx.lineWidth=5;
    ctx.beginPath(); ctx.moveTo(-68,175); ctx.bezierCurveTo(-68,78,-42,48,0,48); ctx.bezierCurveTo(42,48,68,78,68,175); ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.fillStyle='#1D4ED8'; ctx.fillRect(-20,100,40,14);
    // Raised arms
    ctx.strokeStyle='#8D5524'; ctx.lineWidth=18; ctx.lineCap='round';
    ctx.beginPath(); ctx.moveTo(-58,86); ctx.lineTo(-102,10); ctx.moveTo(58,86); ctx.lineTo(102,10); ctx.stroke();
    ctx.fillStyle='#8D5524'; ctx.strokeStyle='#0D0D12'; ctx.lineWidth=5;
    ctx.beginPath(); ctx.arc(0,-28,66,0,Math.PI*2); ctx.fill(); ctx.stroke();
    ctx.fillStyle='#141215'; ctx.beginPath(); ctx.arc(0,-42,64,Math.PI,0); ctx.fill();
    ctx.fillStyle='#FFFFFF'; ctx.beginPath(); ctx.arc(-22,-28,12,0,Math.PI*2); ctx.arc(22,-28,12,0,Math.PI*2); ctx.fill(); ctx.stroke();
    ctx.fillStyle='#0D0D12'; ctx.beginPath(); ctx.arc(-20,-28,6,0,Math.PI*2); ctx.arc(24,-28,6,0,Math.PI*2); ctx.fill();
    ctx.fillStyle='#FFFFFF'; ctx.beginPath(); ctx.moveTo(-24,4); ctx.quadraticCurveTo(0,26,24,4); ctx.closePath(); ctx.fill(); ctx.stroke();
  } else if (actor === 'enzo_young' || actor === 'enzo_choir') {
    if (actor === 'enzo_choir') {
      [-125, 125].forEach(ox=>{
        ctx.fillStyle='#7F1D1D'; ctx.strokeStyle='#0D0D12'; ctx.lineWidth=4;
        ctx.beginPath(); ctx.roundRect(ox-36,70,72,105,24); ctx.fill(); ctx.stroke();
        ctx.fillStyle='#F2C4A2'; ctx.beginPath(); ctx.arc(ox,24,38,0,Math.PI*2); ctx.fill(); ctx.stroke();
        ctx.fillStyle='#7A1C24'; ctx.beginPath(); ctx.arc(ox,38,8+Math.abs(Math.sin(t*14))*4,0,Math.PI*2); ctx.fill();
      });
    }
    ctx.fillStyle='#1E3A8A'; ctx.strokeStyle='#0D0D12'; ctx.lineWidth=5;
    ctx.beginPath(); ctx.moveTo(-72,175); ctx.bezierCurveTo(-72,78,-46,48,0,48); ctx.bezierCurveTo(46,48,72,78,72,175); ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.strokeStyle='#F4D03F'; ctx.lineWidth=6; ctx.beginPath(); ctx.arc(0,78,28,0.15*Math.PI,0.85*Math.PI); ctx.stroke();
    ctx.fillStyle='#F6CEB2'; ctx.strokeStyle='#0D0D12'; ctx.lineWidth=5;
    ctx.beginPath(); ctx.arc(0,-28,66,0,Math.PI*2); ctx.fill(); ctx.stroke();
    ctx.fillStyle='#D4A017'; ctx.beginPath(); ctx.arc(0,-42,66,Math.PI,0); ctx.fill(); ctx.stroke();
    ctx.lineWidth=6; ctx.beginPath(); ctx.moveTo(-38,-48); ctx.lineTo(-10,-38); ctx.moveTo(38,-48); ctx.lineTo(10,-38); ctx.stroke();
    ctx.fillStyle='#0D0D12'; ctx.beginPath(); ctx.arc(-22,-26,6,0,Math.PI*2); ctx.arc(22,-26,6,0,Math.PI*2); ctx.fill();
    ctx.beginPath(); ctx.moveTo(-18,6); ctx.quadraticCurveTo(0,18,18,4); ctx.stroke();
  } else if (actor === 'enzo_ghost') {
    // 80-year-old translucent terrified Enzo in the rain!
    ctx.globalAlpha = 0.62 + Math.sin(t*8)*0.08;
    ctx.fillStyle='#24344D'; ctx.strokeStyle='#0D0D12'; ctx.lineWidth=5;
    ctx.beginPath(); ctx.moveTo(-72,175); ctx.bezierCurveTo(-72,78,-46,48,0,48); ctx.bezierCurveTo(46,48,72,78,72,175); ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.fillStyle='#E5E9F0'; ctx.beginPath(); ctx.arc(0,-28,68,0,Math.PI*2); ctx.fill(); ctx.stroke();
    ctx.fillStyle='#94A3B8';
    ctx.beginPath(); ctx.arc(-62,-32,16,0,Math.PI*2); ctx.arc(62,-32,16,0,Math.PI*2); ctx.fill(); ctx.stroke();
    ctx.fillStyle='#FFFFFF'; ctx.beginPath(); ctx.arc(-24,-30,17,0,Math.PI*2); ctx.arc(24,-30,17,0,Math.PI*2); ctx.fill(); ctx.stroke();
    ctx.fillStyle='#0D0D12'; ctx.beginPath(); ctx.arc(-24,-30,3.5,0,Math.PI*2); ctx.arc(24,-30,3.5,0,Math.PI*2); ctx.fill();
    ctx.fillStyle='#7A1C24'; ctx.beginPath(); ctx.arc(0,14,13,0,Math.PI*2); ctx.fill(); ctx.stroke();
    ctx.globalAlpha = 1;
  } else if (actor === 'clock80') {
    ctx.fillStyle='#161B26'; ctx.strokeStyle='#66E800'; ctx.lineWidth=8;
    ctx.beginPath(); ctx.arc(0,0,105,0,Math.PI*2); ctx.fill(); ctx.stroke();
    ctx.strokeStyle='#FFFFFF'; ctx.lineWidth=7; ctx.lineCap='round';
    ctx.beginPath(); ctx.moveTo(0,0); ctx.lineTo(Math.cos(t*12)*72, Math.sin(t*12)*72); ctx.stroke();
    ctx.strokeStyle='#66E800'; ctx.lineWidth=5;
    ctx.beginPath(); ctx.moveTo(0,0); ctx.lineTo(Math.cos(t*2)*50, Math.sin(t*2)*50); ctx.stroke();
  }
  ctx.restore();
}

window.renderSceneFrame = function(sc, t, localT) {
  const c = document.getElementById('c'), ctx = c.getContext('2d'), w = 720, h = 1280;
  const { p, speed, cfg } = evalVelocity(sc.vel, localT);

  // Speed-graph driven squash & stretch (conserving volume!)
  const stretch = Math.min(0.18, speed * 0.045);
  const sx = 1 + stretch * (cfg.slideX ? 1 : -0.6);
  const sy = 1 / sx;
  const followLag = Math.min(14, speed * 3.8) * (cfg.slideX ? -1 : 1);

  // Camera zoom + shake from velocity preset
  let zoom = cfg.zoomTo ? (cfg.zoomFrom + (cfg.zoomTo - cfg.zoomFrom) * p) : (cfg.zoomFrom + (1 - cfg.zoomFrom) * p);
  const slideX = cfg.slideX ? cfg.slideX * (1 - p) : 0;
  const shakeDec = Math.exp(-5.0 * localT);
  const shX = cfg.shake ? Math.sin(localT * 68) * cfg.shake * shakeDec : 0;
  const shY = cfg.shake ? Math.cos(localT * 58) * cfg.shake * shakeDec : 0;

  // 2-frame Impact Frame on strike/brake peaks
  if (cfg.impact && localT < 0.08) {
    ctx.fillStyle='#050608'; ctx.fillRect(0,0,w,h);
    ctx.fillStyle='#66E800';
    for(let i=0;i<14;i++){
      ctx.save(); ctx.translate(w/2,h*0.52); ctx.rotate(i*Math.PI/7);
      ctx.beginPath(); ctx.moveTo(60,0); ctx.lineTo(520,-26); ctx.lineTo(520,26); ctx.closePath(); ctx.fill();
      ctx.restore();
    }
    return c.toDataURL('image/jpeg', 0.90).split(',')[1];
  }

  ctx.save();
  ctx.translate(w/2 + shX, h/2 + shY);
  ctx.scale(zoom, zoom);
  ctx.translate(-w/2, -h/2);

  drawEnv(ctx, w, h, sc.env, t);

  // Actor rendering
  if (sc.actor === 'zanolini' || sc.actor === 'zanolini_ufo') {
    drawZanoliniET(ctx, w/2 + slideX, h*0.61, 1.92, {
      expr: sc.expr, glasses: sc.glasses, robeGlow: sc.robeGlow, t, sx, sy, followLag, joinha: false
    });
  } else if (sc.actor === 'zanolini_robe_close') {
    // Dramatic close-up highlighting the ET bathrobe prints!
    drawZanoliniET(ctx, w/2, h*0.46, 2.55, {
      expr: sc.expr, glasses: false, robeGlow: true, t, sx, sy, followLag
    });
  } else if (sc.actor === 'zanolini_beam') {
    // Rising gently into the UFO tractor beam giving thumbs-up!
    const liftY = h*0.64 - localT * 52;
    drawZanoliniET(ctx, w/2, liftY, 1.65, {
      expr: sc.expr, glasses: true, robeGlow: true, t, sx, sy, followLag, joinha: true
    });
  } else if (sc.actor === 'bully_scene') {
    // Enzo laughing on left + deadpan Zanolini in ET robe on right!
    ctx.save(); ctx.translate(-140, 20); drawCast(ctx, w, h, 'enzo_young', t, localT, 0.72, 0.72); ctx.restore();
    drawZanoliniET(ctx, w*0.68 + slideX*0.5, h*0.62, 1.45, {
      expr: 'EXP-01', glasses: false, robeGlow: false, t, sx, sy, followLag
    });
  } else {
    drawCast(ctx, w, h, sc.actor, t, localT, sx, sy);
  }

  // Floating Life Counter above head (Signature Video C HUD!)
  const cPop = cubicBezier(0.34, 1.56, 0.64, 1.0, Math.min(1, localT / 0.34));
  ctx.save();
  ctx.translate(w/2, 280 - Math.sin(t*4)*8);
  ctx.scale(cPop, cPop);
  const isInf = sc.counter === '∞' || sc.counter === '999.999+' || sc.counter === '580.420';
  const isDanger = sc.counter === '0' || sc.counter === '1';
  ctx.shadowColor = isInf ? '#66E800' : (isDanger ? '#FF1E1E' : '#4DC3FF');
  ctx.shadowBlur = 22;
  ctx.font = '900 72px Impact, Arial Black, sans-serif'; ctx.textAlign = 'center';
  ctx.lineWidth = 12; ctx.strokeStyle = '#000000';
  ctx.strokeText(sc.counter, 0, 0);
  ctx.fillStyle = isInf ? '#66E800' : (isDanger ? '#FF3B3B' : '#FFE600');
  ctx.fillText(sc.counter, 0, 0);
  ctx.restore();

  // Top HUD Badge
  ctx.save(); ctx.translate(w/2, 118); ctx.scale(cPop, cPop);
  ctx.fillStyle = '#0D0E14'; ctx.strokeStyle = '#66E800'; ctx.lineWidth = 5;
  ctx.beginPath(); ctx.roundRect(-240, -36, 480, 72, 20); ctx.fill(); ctx.stroke();
  ctx.font = '900 32px Impact, Arial Black, sans-serif'; ctx.textAlign = 'center';
  ctx.fillStyle = '#FFFFFF'; ctx.fillText(sc.hud, 0, 12);
  ctx.restore();

  // Bottom Condensed Caption
  ctx.font = '900 42px Impact, Arial Black, sans-serif'; ctx.textAlign = 'center';
  ctx.lineWidth = 12; ctx.strokeStyle = '#000000';
  ctx.strokeText(sc.cap, w/2, h - 108);
  ctx.fillStyle = isInf ? '#66E800' : '#FFE600';
  ctx.fillText(sc.cap, w/2, h - 108);

  ctx.restore();
  return c.toDataURL('image/jpeg', 0.90).split(',')[1];
};
</script>
</body>
</html>"""


async def gen_all_scene_audio():
    for sc in SCENES:
        out_mp3 = TMP_AUDIO / f"sc_{sc['id']:02d}.mp3"
        comm = edge_tts.Communicate(sc["text"], voice="pt-BR-AntonioNeural", rate="+15%")
        await comm.save(str(out_mp3))


def probe_dur(p: Path) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(p),
    ], text=True).strip()
    return float(out)


def main():
    # 1. Generate per-scene synced PT-BR TTS audio
    asyncio.run(gen_all_scene_audio())
    durations = []
    concat_lines = []
    for sc in SCENES:
        mp3 = TMP_AUDIO / f"sc_{sc['id']:02d}.mp3"
        d = probe_dur(mp3)
        durations.append(d)
        concat_lines.append(f"file '{mp3.as_posix()}'")

    concat_txt = TMP_AUDIO / "concat.txt"
    concat_txt.write_text("\n".join(concat_lines))
    full_audio = OUT_DIR / "ep04_zanolini_roupao_et.mp3"
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
        "-i", str(concat_txt), "-c:a", "libmp3lame", "-b:a", "128k", str(full_audio),
    ], check=True)
    total_dur = sum(durations)
    print(f"Synced audio built: {total_dur:.2f}s across {len(SCENES)} scenes.")

    # 2. Save project JSON
    (STUDIO / "projects" / "ep04_zanolini_roupao_et.json").write_text(
        json.dumps({"title": "O Segredo do Roupão de ET", "scenes": SCENES}, indent=2, ensure_ascii=False)
    )

    # 3. Render frames synced EXACTLY to each scene's audio duration
    html_path = STUDIO / "scripts" / "_stage_ep04.html"
    html_path.write_text(STAGE_HTML)
    out_mp4 = OUT_DIR / "ep04_zanolini_roupao_et.mp4"
    fps = 24

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 720, "height": 1280})
        page.goto(html_path.as_uri())

        cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-f", "image2pipe", "-vcodec", "mjpeg", "-r", str(fps), "-i", "-",
            "-i", str(full_audio),
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast", "-crf", "20",
            "-c:a", "aac", "-b:a", "128k", "-shortest",
            str(out_mp4),
        ]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        global_t = 0.0
        for sc, sdur in zip(SCENES, durations):
            n_frames = max(1, round(sdur * fps))
            for f in range(n_frames):
                local_t = f / fps
                b64 = page.evaluate(
                    "([sc, t, lt]) => window.renderSceneFrame(sc, t, lt)",
                    [sc, global_t, local_t],
                )
                proc.stdin.write(base64.b64decode(b64))
                global_t += 1.0 / fps
        proc.stdin.close()
        proc.wait()
        if proc.returncode != 0:
            raise RuntimeError("ffmpeg failed!")

        # Also export transparent PNG of roupa_07_roupao_et_zanolini.svg!
        robe_svg = (STUDIO / "assets" / "zanolini" / "roupas" / "roupa_07_roupao_et_zanolini.svg").read_text()
        png_page = browser.new_page(viewport={"width": 512, "height": 512})
        png_page.set_content(
            f'<html><body style="margin:0;background:transparent;display:flex;align-items:center;justify-content:center;width:512px;height:512px">'
            f'<div style="width:480px;height:480px">{robe_svg.replace("width=\"320\" height=\"320\"", "width=\"480\" height=\"480\"")}</div></body></html>'
        )
        png_page.screenshot(
            path=str(STUDIO / "assets" / "zanolini" / "png_transparente" / "roupa_07_roupao_et_zanolini.png"),
            omit_background=True,
        )
        browser.close()

    html_path.unlink(missing_ok=True)
    print(f"RENDERED {out_mp4} ({total_dur:.2f}s, {out_mp4.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
