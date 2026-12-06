#!/usr/bin/env python3
"""
Zanolini Studio — V2 Faithful Remake of Episode C ("O Segredo do Roupão de ET")
Strictly faithful to @historiasdertr visual style:
- NO generic top HUD boxes (clean cinematic framing!)
- True @historiasdertr proportions: rounded organic hair (no jagged triangles),
  black dot eyes w/ white specular in calm scenes, wide white/glowing eyes only in shock/climax,
  soft radial face shading + subtle blush, full-body w/ arms & legs in wide/medium shots,
  cinematic depth-of-field blur (bokeh) in emotional close-ups!
- Rich illustrated 2.5D/3D textured environments (bedroom w/ bed+lamp+posters, stadium w/ spotlights+pitch,
  asylum w/ armchair+curtain+window light, school hallway w/ detailed lockers+floor perspective,
  wooden house door in pouring rain w/ green neon puddle reflections + UFO tractor beam).
- Speed Graph velocity-driven animation (VEL-01..VEL-06) + exact per-scene PT-BR TTS sync (~58-65s).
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
TMP_AUDIO = OUT_DIR / "_ep04_v2_audio"
OUT_DIR.mkdir(parents=True, exist_ok=True)
TMP_AUDIO.mkdir(parents=True, exist_ok=True)

SCENES = [
    {"id": 1, "vel": "VEL-01", "shot": "medium", "env": "bedroom_night", "actor": "zanolini", "expr": "calm", "glasses": False, "robeGlow": False, "counter": "+1", "counterStyle": "gold_pop", "cap": "ENQUANTO FALAM SEU NOME",
     "text": "Nesse mundo, você só vive enquanto alguém fala o seu nome."},
    {"id": 2, "vel": "VEL-04", "shot": "wide", "env": "asylum_room", "actor": "jair", "expr": "sad", "glasses": False, "robeGlow": False, "counter": "0", "counterStyle": "red_badge", "cap": "QUANDO PARAM... VOCÊ SOME",
     "text": "Cada vez que falam, mais um dia. Quando param... só sobra o casaco na cadeira."},
    {"id": 3, "vel": "VEL-01", "shot": "wide", "env": "stadium_full", "actor": "kaua", "expr": "happy", "glasses": False, "robeGlow": False, "counter": "182.500", "counterStyle": "blue_glow", "cap": "KAUÃ: 500 ANOS DE VIDA",
     "text": "O atacante Kauã escuta um estádio inteiro gritar seu nome. Vai viver quinhentos anos!"},
    {"id": 4, "vel": "VEL-05", "shot": "medium", "env": "auction_hall", "actor": "enzo_young", "expr": "smug", "glasses": False, "robeGlow": False, "counter": "R$ 2M", "counterStyle": "gold_pop", "cap": "NOMES EM LEILÃO",
     "text": "Por isso, os ricos compram os melhores nomes em leilão."},
    {"id": 5, "vel": "VEL-02", "shot": "wide", "env": "school_hall", "actor": "enzo_choir", "expr": "smug", "glasses": False, "robeGlow": False, "counter": "42.000", "counterStyle": "blue_glow", "cap": "UM CORAL PRO ENZO",
     "text": "Na escola, o pai do Enzo pagava um coral só pra cantar o nome dele o dia inteiro."},
    {"id": 6, "vel": "VEL-04", "shot": "wide", "env": "school_hall", "actor": "zanolini", "expr": "deadpan", "glasses": False, "robeGlow": False, "counter": "1", "counterStyle": "red_badge", "cap": "E TINHA O ZANOLINI...",
     "text": "E no fundo da sala... tinha o Zanolini."},
    {"id": 7, "vel": "VEL-02", "shot": "closeup_robe", "env": "bedroom_night", "actor": "zanolini", "expr": "deadpan", "glasses": False, "robeGlow": True, "counter": "", "counterStyle": "none", "cap": "O ROUPÃO DE ET",
     "text": "Ele nunca tirava um roupão preto esquisito, todo estampado de ET."},
    {"id": 8, "vel": "VEL-01", "shot": "two_shot", "env": "school_hall", "actor": "bully_scene", "expr": "deadpan", "glasses": False, "robeGlow": False, "counter": "+1", "counterStyle": "gold_pop", "cap": "NINGUÉM VAI LEMBRAR!",
     "text": "O Enzo ria todo dia: sai daqui, esquisito do roupão de ET! Ninguém vai lembrar de você!"},
    {"id": 9, "vel": "VEL-04", "shot": "medium", "env": "bedroom_night", "actor": "zanolini", "expr": "shy", "glasses": False, "robeGlow": False, "counter": "1", "counterStyle": "red_badge", "cap": "DEVIA TER SUMIDO...",
     "text": "Pela regra, o Zanolini devia ter sumido no primeiro mês."},
    {"id": 10, "vel": "VEL-03", "shot": "closeup_face", "env": "bedroom_night", "actor": "zanolini", "expr": "surprised", "glasses": False, "robeGlow": True, "counter": "580.420", "counterStyle": "neon_rise", "cap": "NÃO PARAVA DE SUBIR!",
     "text": "Só que o número em cima da cabeça dele... não parava de subir!"},
    {"id": 11, "vel": "VEL-05", "shot": "closeup_face", "env": "power_burst", "actor": "zanolini", "expr": "shock_rise", "glasses": False, "robeGlow": True, "counter": "999.999+", "counterStyle": "neon_rise", "cap": "PASSOU ENZO E KAUÃ!",
     "text": "Passou o Enzo, passou o Kauã, e nenhum médico conseguia explicar."},
    {"id": 12, "vel": "VEL-04", "shot": "closeup_face", "env": "rain_door", "actor": "enzo_ghost", "expr": "ghost_shock", "glasses": False, "robeGlow": False, "counter": "1", "counterStyle": "red_badge", "cap": "80 ANOS DEPOIS...",
     "text": "Oitenta anos depois, o dinheiro acabou e o coral do Enzo parou. Quase transparente, na chuva, ele bateu na única porta."},
    {"id": 13, "vel": "VEL-01", "shot": "medium", "env": "rain_door_open", "actor": "zanolini", "expr": "warm_smile", "glasses": False, "robeGlow": True, "counter": "∞", "counterStyle": "neon_rise", "cap": "NÃO ENVELHECEU UM DIA",
     "text": "A porta abriu... e o Zanolini estava idêntico, usando o mesmo roupão de ET."},
    {"id": 14, "vel": "VEL-02", "shot": "closeup_face", "env": "rain_door", "actor": "enzo_ghost", "expr": "ghost_shock", "glasses": False, "robeGlow": False, "counter": "0", "counterStyle": "red_badge", "cap": "QUAL É O SEGREDO?!",
     "text": "O Enzo gelou: por favor... qual é o seu segredo?!"},
    {"id": 15, "vel": "VEL-03", "shot": "closeup_face", "env": "blackout_reveal", "actor": "zanolini", "expr": "alien_glow", "glasses": True, "robeGlow": True, "counter": "∞", "counterStyle": "neon_rise", "cap": "NÃO É FANTASIA...",
     "text": "O Zanolini ajeitou o roupão de ET, colocou os óculos verdes e sorriu: isso não é fantasia... é o meu uniforme."},
    {"id": 16, "vel": "VEL-05", "shot": "wide", "env": "rain_ufo", "actor": "zanolini_beam", "expr": "happy", "glasses": True, "robeGlow": True, "counter": "∞", "counterStyle": "neon_rise", "cap": "ELE SEMPRE FOI UM ET!",
     "text": "Eu nunca fui desse planeta. E todo santo dia, o mundo inteiro fala ET! Até a próxima galáxia."},
]

STAGE_HTML = r"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8"><style>body{margin:0;background:#000;overflow:hidden;}</style></head>
<body>
<canvas id="c" width="720" height="1280"></canvas>
<script>
// ===== SPEED GRAPH CUBIC BEZIER + INSTANTANEOUS VELOCITY =====
function bzAxis(t, p1, p2) { const u = 1-t; return 3*u*u*t*p1 + 3*u*t*t*p2 + t*t*t; }
function cubicBezier(x1, y1, x2, y2, x) {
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

const VEL_CFG = {
  'VEL-01': { bz:[0.08,0.92,0.18,1.0], dur:0.35, slideX:95, zoomFrom:1.09, zoomTo:1.0, shake:0 },
  'VEL-02': { bz:[0.34,1.56,0.64,1.0], dur:0.40, slideX:0,  zoomFrom:0.93, zoomTo:1.0, shake:0 },
  'VEL-03': { bz:[0.68,-0.55,0.27,1.55], dur:0.46, slideX:0, zoomFrom:0.94, zoomTo:1.05, shake:10, impact:true },
  'VEL-04': { bz:[0.76,0.0,0.24,1.0],  dur:2.40, slideX:0,  zoomFrom:1.00, zoomTo:1.08, shake:0 },
  'VEL-05': { bz:[0.70,0.0,0.84,0.0],  dur:0.22, slideX:0,  zoomFrom:1.14, zoomTo:1.0, shake:16, impact:true },
};

function evalVel(k, lt) {
  const cfg = VEL_CFG[k] || VEL_CFG['VEL-01'];
  const u = Math.min(1, Math.max(0, lt / cfg.dur));
  const [x1,y1,x2,y2] = cfg.bz;
  const p = cubicBezier(x1,y1,x2,y2,u);
  const p2 = cubicBezier(x1,y1,x2,y2,Math.min(1, u+0.015));
  const speed = Math.abs(p2 - p) / 0.015;
  return { p, speed, cfg };
}

// ===== RICH ILLUSTRATED 2.5D/3D TEXTURED ENVIRONMENTS (MATCHING @historiasdertr) =====
function drawRichEnv(ctx, w, h, env, t, blurBg) {
  ctx.save();

  if (env === 'bedroom_night') {
    // Matches V3 Frame #3 (deep purple-indigo bedroom with pink & cyan wall panels, pink bed, warm lamp!)
    const g = ctx.createLinearGradient(0,0,0,h);
    g.addColorStop(0,'#0E0B1E'); g.addColorStop(0.68,'#1B1536'); g.addColorStop(0.68,'#131024'); g.addColorStop(1,'#090714');
    ctx.fillStyle=g; ctx.fillRect(0,0,w,h);
    // Perspective baseboard & wooden floor lines
    ctx.fillStyle='#241D44'; ctx.fillRect(0, h*0.67, w, 14);
    ctx.strokeStyle='rgba(255,255,255,0.06)'; ctx.lineWidth=2;
    for(let i=-4;i<=4;i++){ctx.beginPath();ctx.moveTo(w/2+i*60,h*0.68);ctx.lineTo(w/2+i*180,h);ctx.stroke();}
    // Wall poster panels (exact V3 Frame #3 vibe: salmon-pink & cyan-blue!)
    ctx.fillStyle='#C94C6D'; ctx.fillRect(72, 230, 175, 320);
    ctx.fillStyle='#1C1530'; ctx.beginPath(); ctx.arc(160, 390, 32, 0, Math.PI*2); ctx.fill();
    ctx.fillStyle='#208DA8'; ctx.fillRect(465, 250, 180, 300);
    ctx.fillStyle='#0F2333'; ctx.fillRect(500, 310, 110, 140);
    // Pink bed on bottom-left
    ctx.fillStyle='#A63A5B'; ctx.fillRect(0, h*0.64, 240, 140);
    ctx.fillStyle='#F2A3B8'; ctx.beginPath(); ctx.roundRect(12, h*0.61, 130, 42, 16); ctx.fill();
    // Nightstand + glowing warm bedside lamp on right
    ctx.fillStyle='#2C2240'; ctx.fillRect(520, h*0.63, 145, 160);
    const lg = ctx.createRadialGradient(592, h*0.58, 12, 592, h*0.58, 220);
    lg.addColorStop(0,'rgba(255,214,102,0.55)'); lg.addColorStop(1,'rgba(255,214,102,0)');
    ctx.fillStyle=lg; ctx.fillRect(360, h*0.38, 360, 400);
    ctx.fillStyle='#FFE07D'; ctx.beginPath(); ctx.moveTo(564,h*0.60); ctx.lineTo(620,h*0.60); ctx.lineTo(608,h*0.54); ctx.lineTo(576,h*0.54); ctx.closePath(); ctx.fill();
    ctx.fillStyle='#8D7456'; ctx.fillRect(588, h*0.60, 8, 32);
  }
  else if (env === 'asylum_room') {
    // Melancholic nursing home room with sunlit window, curtains, wooden floor
    const g = ctx.createLinearGradient(0,0,0,h);
    g.addColorStop(0,'#272C36'); g.addColorStop(0.66,'#3E4654'); g.addColorStop(0.66,'#332A24'); g.addColorStop(1,'#1C1714');
    ctx.fillStyle=g; ctx.fillRect(0,0,w,h);
    // Window + curtains
    ctx.fillStyle='#7A93AC'; ctx.fillRect(70, 220, 210, 270);
    ctx.strokeStyle='#242830'; ctx.lineWidth=10; ctx.strokeRect(70,220,210,270);
    ctx.beginPath(); ctx.moveTo(175,220); ctx.lineTo(175,490); ctx.moveTo(70,355); ctx.lineTo(280,355); ctx.stroke();
    // Soft diagonal sunbeam
    ctx.fillStyle='rgba(220,235,250,0.12)';
    ctx.beginPath(); ctx.moveTo(70,220); ctx.lineTo(280,220); ctx.lineTo(540,1080); ctx.lineTo(150,1080); ctx.closePath(); ctx.fill();
    // Side table with framed photo
    ctx.fillStyle='#4A392E'; ctx.fillRect(500, h*0.62, 160, 170);
    ctx.fillStyle='#C8B8A2'; ctx.fillRect(545, h*0.55, 66, 72);
  }
  else if (env === 'stadium_full') {
    // Matches V3 Frame #1 (bright crowded stadium stands, green pitch w/ white center circle, stadium floodlights, golden sparkles!)
    const g = ctx.createLinearGradient(0,0,0,h);
    g.addColorStop(0,'#102145'); g.addColorStop(0.54,'#1E3C6E'); g.addColorStop(0.54,'#257A3D'); g.addColorStop(1,'#154F25');
    ctx.fillStyle=g; ctx.fillRect(0,0,w,h);
    // Stadium tiered stands with blurred crowd bokeh
    for(let row=0; row<10; row++){
      const y = 170 + row*50;
      ctx.fillStyle = row%2===0 ? '#182A4D' : '#1E335C';
      ctx.fillRect(0, y, w, 48);
      for(let col=0; col<28; col++){
        ctx.fillStyle=['#F4D03F','#E74C3C','#3498DB','#ECF0F1','#2ECC71','#F39C12'][(row*7+col*3)%6];
        ctx.beginPath(); ctx.arc(14+col*26, y+22, 8, 0, Math.PI*2); ctx.fill();
      }
    }
    // Stadium floodlight flares
    [110, 610].forEach(lx=>{
      const fl=ctx.createRadialGradient(lx,120,8,lx,120,180);
      fl.addColorStop(0,'rgba(255,250,220,0.85)'); fl.addColorStop(1,'rgba(255,250,220,0)');
      ctx.fillStyle=fl; ctx.fillRect(lx-180,0,360,300);
    });
    // Advertising boards along pitch edge
    ctx.fillStyle='#14243D'; ctx.fillRect(0, h*0.53, w, 34);
    ctx.fillStyle='#F4D03F'; ctx.fillRect(60, h*0.536, 150, 20); ctx.fillRect(480, h*0.536, 170, 20);
    // Pitch perspective grass stripes & center circle
    ctx.fillStyle='rgba(255,255,255,0.05)';
    for(let i=0;i<5;i++) ctx.fillRect(0, h*0.57 + i*110, w, 55);
    ctx.strokeStyle='rgba(255,255,255,0.72)'; ctx.lineWidth=6;
    ctx.beginPath(); ctx.moveTo(0, h*0.79); ctx.lineTo(w, h*0.79); ctx.stroke();
    ctx.beginPath(); ctx.ellipse(w/2, h*0.79, 230, 82, 0, 0, Math.PI*2); ctx.stroke();
    // Floating golden sparkles/confetti
    for(let i=0;i<42;i++){
      ctx.fillStyle=i%2===0?'#FFE600':'#FFFFFF';
      ctx.beginPath(); ctx.arc((i*73+t*30)%w, (i*113+t*110)%h, 4, 0, Math.PI*2); ctx.fill();
    }
  }
  else if (env === 'auction_hall') {
    const g = ctx.createLinearGradient(0,0,0,h);
    g.addColorStop(0,'#1A0E08'); g.addColorStop(0.65,'#4A2614'); g.addColorStop(0.65,'#2E180D'); g.addColorStop(1,'#140A05');
    ctx.fillStyle=g; ctx.fillRect(0,0,w,h);
    // Rich red stage curtains on sides
    ctx.fillStyle='#6E1423'; ctx.fillRect(0,0,105,h*0.72); ctx.fillRect(w-105,0,105,h*0.72);
    // Warm golden spotlight
    const sp=ctx.createRadialGradient(w/2,h*0.36,30,w/2,h*0.44,420);
    sp.addColorStop(0,'rgba(255,220,120,0.45)'); sp.addColorStop(1,'rgba(0,0,0,0)');
    ctx.fillStyle=sp; ctx.fillRect(0,0,w,h);
    // Wooden auction podium in foreground
    ctx.fillStyle='#5C3317'; ctx.strokeStyle='#1A0E08'; ctx.lineWidth=6;
    ctx.fillRect(195, h*0.72, 330, 340); ctx.strokeRect(195, h*0.72, 330, 340);
  }
  else if (env === 'school_hall') {
    // Matches V1 Frame #2 (bright tiled school hallway + colorful lockers + perspective floor + window!)
    const g = ctx.createLinearGradient(0,0,0,h);
    g.addColorStop(0,'#EAE4D5'); g.addColorStop(0.66,'#D8D0BE'); g.addColorStop(0.66,'#B9A88F'); g.addColorStop(1,'#8C7B63');
    ctx.fillStyle=g; ctx.fillRect(0,0,w,h);
    // Subtle tile lines on wall
    ctx.strokeStyle='rgba(0,0,0,0.06)'; ctx.lineWidth=2;
    for(let y=120;y<h*0.66;y+=64){ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(w,y);ctx.stroke();}
    // Colorful lockers (blue, green, yellow, blue)
    [['#4677B5',35],['#4F966D',195],['#E0B42D',355],['#4677B5',515]].forEach(([col,lx])=>{
      ctx.fillStyle=col; ctx.strokeStyle='#1C1E26'; ctx.lineWidth=5;
      ctx.fillRect(lx, 260, 150, 560); ctx.strokeRect(lx, 260, 150, 560);
      ctx.fillStyle='rgba(0,0,0,0.22)';
      ctx.fillRect(lx+24,300,102,14); ctx.fillRect(lx+24,324,102,14); ctx.fillRect(lx+24,348,102,14);
      ctx.fillStyle='#E2E8F0'; ctx.fillRect(lx+118,500,14,44);
    });
    // Perspective floor tiles
    ctx.strokeStyle='rgba(0,0,0,0.10)'; ctx.lineWidth=2.5;
    for(let i=-5;i<=5;i++){ctx.beginPath();ctx.moveTo(w/2+i*50,h*0.66);ctx.lineTo(w/2+i*200,h);ctx.stroke();}
    // Overhead fluorescent light glow
    ctx.fillStyle='rgba(255,255,245,0.85)'; ctx.fillRect(190, 95, 340, 26);
  }
  else if (env === 'power_burst') {
    const g = ctx.createRadialGradient(w/2,h*0.5,30,w/2,h*0.5,h*0.7);
    g.addColorStop(0,'#2E6B1E'); g.addColorStop(0.45,'#112A14'); g.addColorStop(1,'#05080A');
    ctx.fillStyle=g; ctx.fillRect(0,0,w,h);
    ctx.save(); ctx.translate(w/2,h*0.52); ctx.rotate(t*0.4);
    for(let i=0;i<16;i++){ctx.rotate(Math.PI/8);ctx.fillStyle='rgba(102,232,0,0.10)';
      ctx.beginPath();ctx.moveTo(0,0);ctx.lineTo(-42,-920);ctx.lineTo(42,-920);ctx.closePath();ctx.fill();}
    ctx.restore();
  }
  else if (env === 'blackout_reveal') {
    ctx.fillStyle='#040508'; ctx.fillRect(0,0,w,h);
    const ng=ctx.createRadialGradient(w/2,h*0.50,20,w/2,h*0.50,360);
    ng.addColorStop(0,'rgba(102,232,0,0.34)'); ng.addColorStop(1,'rgba(0,0,0,0)');
    ctx.fillStyle=ng; ctx.fillRect(0,0,w,h);
  }
  else {
    // rain_door, rain_door_open, rain_ufo — Moody rainy night house porch / sky!
    const g = ctx.createLinearGradient(0,0,0,h);
    g.addColorStop(0,'#060B17'); g.addColorStop(0.64,'#14243D'); g.addColorStop(0.64,'#0E141F'); g.addColorStop(1,'#06080E');
    ctx.fillStyle=g; ctx.fillRect(0,0,w,h);

    if (env === 'rain_door' || env === 'rain_door_open') {
      // Wooden house doorway + warm/neon interior spill!
      ctx.fillStyle='#1C2230'; ctx.fillRect(85, 190, 550, 640);
      ctx.fillStyle = env === 'rain_door_open' ? '#132B19' : '#3B281E';
      ctx.strokeStyle='#0B0E14'; ctx.lineWidth=8;
      ctx.fillRect(175, 240, 370, 590); ctx.strokeRect(175, 240, 370, 590);
      if (env === 'rain_door_open') {
        const sp = ctx.createRadialGradient(w/2, h*0.50, 40, w/2, h*0.52, 340);
        sp.addColorStop(0,'rgba(102,232,0,0.38)'); sp.addColorStop(1,'rgba(102,232,0,0)');
        ctx.fillStyle=sp; ctx.fillRect(0, 180, w, 780);
      } else {
        // Warm porch lantern
        const pl = ctx.createRadialGradient(570, 290, 10, 570, 290, 160);
        pl.addColorStop(0,'rgba(253,234,157,0.55)'); pl.addColorStop(1,'rgba(253,234,157,0)');
        ctx.fillStyle=pl; ctx.fillRect(410, 130, 310, 320);
        ctx.fillStyle='#FDEA9D'; ctx.beginPath(); ctx.arc(570, 290, 16, 0, Math.PI*2); ctx.fill();
      }
      // Wet porch puddle reflection
      ctx.fillStyle = env==='rain_door_open' ? 'rgba(102,232,0,0.16)' : 'rgba(140,190,255,0.14)';
      ctx.beginPath(); ctx.ellipse(w/2, h*0.84, 240, 42, 0, 0, Math.PI*2); ctx.fill();
    }

    if (env === 'rain_ufo') {
      // Giant UFO hovering in rainy night sky + glowing tractor beam!
      const uy = 245 + Math.sin(t*4)*12;
      const bg = ctx.createLinearGradient(w/2, uy+40, w/2, h);
      bg.addColorStop(0,'rgba(102,232,0,0.60)'); bg.addColorStop(1,'rgba(102,232,0,0.06)');
      ctx.fillStyle=bg;
      ctx.beginPath(); ctx.moveTo(w/2-95,uy+34); ctx.lineTo(w/2+95,uy+34); ctx.lineTo(w/2+300,h); ctx.lineTo(w/2-300,h); ctx.closePath(); ctx.fill();
      ctx.save(); ctx.translate(w/2, uy);
      ctx.shadowColor='#66E800'; ctx.shadowBlur=32;
      ctx.fillStyle='#1F2937'; ctx.strokeStyle='#0B0D12'; ctx.lineWidth=6;
      ctx.beginPath(); ctx.ellipse(0,20,210,54,0,0,Math.PI*2); ctx.fill(); ctx.stroke();
      ctx.fillStyle='#66E800'; ctx.beginPath(); ctx.arc(0,2,84,Math.PI,0); ctx.closePath(); ctx.fill(); ctx.stroke();
      for(let k=-3;k<=3;k++){
        ctx.fillStyle=((k+Math.floor(t*10))%2===0)?'#D9FF9E':'#66E800';
        ctx.beginPath(); ctx.arc(k*50,24,11,0,Math.PI*2); ctx.fill();
      }
      ctx.restore();
    }

    // Diagonal falling rain
    ctx.strokeStyle='rgba(190,225,255,0.34)'; ctx.lineWidth=2.2;
    for(let i=0;i<95;i++){
      const rx=(i*83+t*130)%(w+120)-60, ry=(i*137+t*820)%(h+120)-60;
      ctx.beginPath(); ctx.moveTo(rx,ry); ctx.lineTo(rx-11,ry+40); ctx.stroke();
    }
  }
  ctx.restore();

  // Subtle film grain + soft cinematic vignette (keeps 2D over 3D cohesive)
  ctx.fillStyle='rgba(255,255,255,0.028)';
  const seed = Math.floor(t*24);
  for(let i=0;i<180;i++) ctx.fillRect((i*193+seed*47)%w, (i*107+seed*29)%h, 2.5, 2.5);
  const vg=ctx.createRadialGradient(w/2,h/2,w*0.36,w/2,h/2,h*0.66);
  vg.addColorStop(0,'rgba(0,0,0,0)'); vg.addColorStop(1,'rgba(4,5,10,0.46)');
  ctx.fillStyle=vg; ctx.fillRect(0,0,w,h);
}

// ===== FAITHFUL @historiasdertr ZANOLINI CHARACTER (ORGANIC HAIR, DOT EYES, FULL BODY + ROUPÃO DE ET) =====
function drawZanoliniFaithful(ctx, cx, cy, scale, opts) {
  const { expr, glasses, robeGlow, t, sx=1, sy=1, followLag=0, fullBody=false, joinha=false } = opts;
  ctx.save();
  ctx.translate(cx, cy);
  ctx.scale(scale * sx, scale * sy);

  // Soft ground shadow
  ctx.fillStyle='rgba(0,0,0,0.36)';
  ctx.beginPath(); ctx.ellipse(0, fullBody ? 228 : 178, fullBody ? 66 : 86, 16, 0, 0, Math.PI*2); ctx.fill();

  // Rim light glow (integrates 2D char into 3D scene!)
  if (robeGlow || glasses) {
    const ag=ctx.createRadialGradient(0,10,40,0,10,165);
    ag.addColorStop(0,'rgba(102,232,0,0.38)'); ag.addColorStop(1,'rgba(102,232,0,0)');
    ctx.fillStyle=ag; ctx.beginPath(); ctx.arc(0,10,165,0,Math.PI*2); ctx.fill();
  }

  // Legs (when fullBody = true, matching V1 Frame #1/#2 & V3 Frame #3!)
  if (fullBody) {
    ctx.strokeStyle='#141720'; ctx.lineWidth=16; ctx.lineCap='round';
    ctx.beginPath(); ctx.moveTo(-24,158); ctx.lineTo(-26,220); ctx.moveTo(24,158); ctx.lineTo(26,220); ctx.stroke();
    ctx.fillStyle='#E2E8F0'; ctx.strokeStyle='#0D0D12'; ctx.lineWidth=3.5;
    ctx.beginPath(); ctx.ellipse(-30,222,16,8,0,0,Math.PI*2); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.ellipse(30,222,16,8,0,0,Math.PI*2); ctx.fill(); ctx.stroke();
  }

  // Arms (simple clean @historiasdertr sleeves)
  ctx.strokeStyle='#0D0D12'; ctx.lineWidth=4;
  ctx.fillStyle='#191E29';
  // Left arm resting
  ctx.beginPath(); ctx.roundRect(-84, 62, 24, 86, 12); ctx.fill(); ctx.stroke();
  ctx.fillStyle='#F2C4A2'; ctx.beginPath(); ctx.arc(-72, 148, 12, 0, Math.PI*2); ctx.fill(); ctx.stroke();
  // Right arm (either resting or raised joinha!)
  if (joinha) {
    ctx.fillStyle='#191E29';
    ctx.beginPath(); ctx.roundRect(62, 42, 24, 72, 12); ctx.fill(); ctx.stroke();
    ctx.save(); ctx.translate(92, 46 + Math.sin(t*10)*4);
    ctx.fillStyle='#F2C4A2'; ctx.strokeStyle='#0D0D12'; ctx.lineWidth=4;
    ctx.beginPath(); ctx.roundRect(-8,-32,14,36,7); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.roundRect(-18,0,36,32,10); ctx.fill(); ctx.stroke();
    ctx.restore();
  } else {
    ctx.fillStyle='#191E29';
    ctx.beginPath(); ctx.roundRect(60, 62, 24, 86, 12); ctx.fill(); ctx.stroke();
    ctx.fillStyle='#F2C4A2'; ctx.beginPath(); ctx.arc(72, 148, 12, 0, Math.PI*2); ctx.fill(); ctx.stroke();
  }

  // === ROUPÃO DE ET (Clean @historiasdertr rounded torso) ===
  ctx.shadowColor = (robeGlow || glasses) ? '#66E800' : 'rgba(253,234,157,0.5)';
  ctx.shadowBlur = (robeGlow || glasses) ? 18 : 8;
  ctx.beginPath();
  ctx.moveTo(-68, 168);
  ctx.bezierCurveTo(-68, 76, -46, 44, 0, 44);
  ctx.bezierCurveTo(46, 44, 68, 76, 68, 168);
  ctx.closePath();
  const rg = ctx.createLinearGradient(0,44,0,168);
  rg.addColorStop(0,'#1D222E'); rg.addColorStop(1,'#0C0F16');
  ctx.fillStyle=rg; ctx.fill();

  // Alien & UFO prints inside bathrobe
  ctx.save(); ctx.clip();
  ctx.shadowColor='#66E800'; ctx.shadowBlur = robeGlow ? 12 : 2;
  [[-34,98,-0.18],[34,100,0.18],[-30,146,0.12]].forEach(([ax,ay,rot])=>{
    ctx.save(); ctx.translate(ax,ay); ctx.rotate(rot);
    ctx.fillStyle='#66E800'; ctx.strokeStyle='#0D0D12'; ctx.lineWidth=1.8;
    ctx.beginPath(); ctx.ellipse(0,0,9.5,12,0,0,Math.PI*2); ctx.fill(); ctx.stroke();
    ctx.fillStyle='#0D0D12';
    ctx.beginPath(); ctx.ellipse(-3.5,-1,2.2,3.8,-0.3,0,Math.PI*2); ctx.fill();
    ctx.beginPath(); ctx.ellipse(3.5,-1,2.2,3.8,0.3,0,Math.PI*2); ctx.fill();
    ctx.restore();
  });
  ctx.save(); ctx.translate(32,146);
  ctx.fillStyle='#CBD5E1'; ctx.beginPath(); ctx.ellipse(0,2,14,5,0,0,Math.PI*2); ctx.fill();
  ctx.fillStyle='#66E800'; ctx.beginPath(); ctx.arc(0,0,7,Math.PI,0); ctx.fill();
  ctx.restore();
  ctx.restore();

  // Bathrobe stroke, shawl collar, neon trim & belt
  ctx.shadowBlur=0; ctx.strokeStyle='#0D0D12'; ctx.lineWidth=4.5;
  ctx.beginPath();
  ctx.moveTo(-68, 168); ctx.bezierCurveTo(-68, 76, -46, 44, 0, 44);
  ctx.bezierCurveTo(46, 44, 68, 76, 68, 168); ctx.closePath(); ctx.stroke();

  ctx.fillStyle='#283042';
  ctx.beginPath(); ctx.moveTo(-34,46); ctx.lineTo(0,114); ctx.lineTo(34,46); ctx.lineTo(20,46); ctx.lineTo(0,86); ctx.lineTo(-20,46); ctx.closePath();
  ctx.fill(); ctx.stroke();
  ctx.strokeStyle='#66E800'; ctx.lineWidth=2.5;
  ctx.beginPath(); ctx.moveTo(-31,48); ctx.lineTo(0,110); ctx.lineTo(31,48); ctx.stroke();
  // Belt + knot
  ctx.fillStyle='#2E374C'; ctx.strokeStyle='#0D0D12'; ctx.lineWidth=3.8;
  ctx.beginPath(); ctx.roundRect(-66, 118, 132, 14, 6); ctx.fill(); ctx.stroke();
  ctx.fillStyle='#66E800'; ctx.beginPath(); ctx.arc(0, 125, 7.5, 0, Math.PI*2); ctx.fill(); ctx.stroke();

  // === HEAD GROUP (Clean @historiasdertr circular head!) ===
  ctx.save();
  ctx.translate(followLag*0.3, -24 + Math.sin(t*3.8)*2.5);

  // Subtle silver hoop earring (left ear)
  ctx.beginPath(); ctx.arc(66, 12, 6.5, 0, Math.PI*2);
  ctx.strokeStyle='#D8DEE9'; ctx.lineWidth=3.2; ctx.stroke();

  // Face circle with warm soft shading + gentle cheek blush
  const fg=ctx.createRadialGradient(-16,-16,10,0,0,72);
  fg.addColorStop(0,'#F8D5B9'); fg.addColorStop(0.76,'#F0BF9B'); fg.addColorStop(1,'#CF946E');
  ctx.fillStyle=fg; ctx.strokeStyle='#0D0D12'; ctx.lineWidth=4.5;
  ctx.beginPath(); ctx.arc(0,0,66,0,Math.PI*2); ctx.fill(); ctx.stroke();
  // Soft blush dots (exact @historiasdertr touch!)
  ctx.fillStyle='rgba(235,120,120,0.18)';
  ctx.beginPath(); ctx.ellipse(-36,12,11,6,0,0,Math.PI*2); ctx.fill();
  ctx.beginPath(); ctx.ellipse(36,12,11,6,0,0,Math.PI*2); ctx.fill();

  // === ORGANIC HAIR (Embraces circular head like V1 Copião, with natural blonde highlights!) ===
  ctx.save(); ctx.translate(followLag*0.2, 0);
  ctx.fillStyle='#4A3121'; ctx.strokeStyle='#0D0D12'; ctx.lineWidth=4.5;
  ctx.beginPath();
  ctx.moveTo(-65, -4);
  ctx.bezierCurveTo(-69, -52, -36, -74, 4, -72);
  ctx.bezierCurveTo(46, -70, 71, -44, 65, -2);
  // Natural swept fringe (like Copião V1 + Zanolini's real swept top!)
  ctx.quadraticCurveTo(54, -22, 34, -20);
  ctx.quadraticCurveTo(18, -32, 0, -22);
  ctx.quadraticCurveTo(-22, -32, -40, -18);
  ctx.quadraticCurveTo(-55, -20, -65, -4);
  ctx.closePath(); ctx.fill();
  // Natural blonde highlights painted INSIDE the hair silhouette (no artificial black triangles!)
  ctx.save(); ctx.clip();
  ctx.fillStyle='#E4CF96';
  ctx.beginPath(); ctx.ellipse(-18, -50, 22, 12, -0.25, 0, Math.PI*2); ctx.fill();
  ctx.beginPath(); ctx.ellipse(16, -48, 26, 13, 0.2, 0, Math.PI*2); ctx.fill();
  ctx.fillStyle='#F2E2B6';
  ctx.beginPath(); ctx.ellipse(2, -55, 18, 8, -0.1, 0, Math.PI*2); ctx.fill();
  ctx.restore();
  ctx.stroke();
  ctx.restore();

  // === EYES (Faithful @historiasdertr: solid dark dots w/ specular in calm, wide white ONLY in shock/climax!) ===
  const eyeY = -2;
  if (expr === 'alien_glow') {
    [-22, 22].forEach(ex=>{
      const eg=ctx.createRadialGradient(ex,eyeY,2,ex,eyeY,20);
      eg.addColorStop(0,'#FFFFFF'); eg.addColorStop(0.45,'#66E800'); eg.addColorStop(1,'rgba(102,232,0,0)');
      ctx.fillStyle=eg; ctx.beginPath(); ctx.arc(ex,eyeY,20,0,Math.PI*2); ctx.fill();
      ctx.strokeStyle='#0D0D12'; ctx.lineWidth=3;
      ctx.beginPath(); ctx.arc(ex,eyeY,11,0,Math.PI*2); ctx.stroke();
    });
  } else if (expr === 'surprised' || expr === 'shock_rise') {
    // Wide white eyes with shrunk pupil (exact @historiasdertr tension!)
    [-22, 22].forEach(ex=>{
      ctx.fillStyle='#FFFFFF'; ctx.strokeStyle='#0D0D12'; ctx.lineWidth=3.8;
      ctx.beginPath(); ctx.arc(ex, eyeY, 13, 0, Math.PI*2); ctx.fill(); ctx.stroke();
      ctx.fillStyle='#141215'; ctx.beginPath(); ctx.arc(ex, eyeY, 3.6, 0, Math.PI*2); ctx.fill();
    });
  } else if (expr === 'deadpan') {
    // Half-lidded @historiasdertr Caio deadpan!
    [-22, 22].forEach(ex=>{
      ctx.fillStyle='#FFFFFF'; ctx.strokeStyle='#0D0D12'; ctx.lineWidth=3.2;
      ctx.beginPath(); ctx.arc(ex, eyeY+2, 9.5, 0, Math.PI); ctx.closePath(); ctx.fill(); ctx.stroke();
      ctx.fillStyle='#141215'; ctx.beginPath(); ctx.arc(ex, eyeY+5, 4.5, 0, Math.PI*2); ctx.fill();
      ctx.beginPath(); ctx.moveTo(ex-12, eyeY+2); ctx.lineTo(ex+12, eyeY+2); ctx.stroke();
    });
  } else {
    // Classic clean @historiasdertr dark cartoon dot eyes with specular white glint!
    const pxOff = expr === 'shy' ? 3 : 0;
    [-21, 21].forEach(ex=>{
      ctx.fillStyle='#141215';
      ctx.beginPath(); ctx.ellipse(ex+pxOff, eyeY, 7.2, 8.5, 0, 0, Math.PI*2); ctx.fill();
      ctx.fillStyle='#FFFFFF';
      ctx.beginPath(); ctx.arc(ex+pxOff+2.2, eyeY-2.8, 2.5, 0, Math.PI*2); ctx.fill();
    });
  }

  // Eyebrows (clean, expressive, medium thickness)
  ctx.strokeStyle='#322116'; ctx.lineWidth=4.5; ctx.lineCap='round';
  if (expr === 'shock_rise') {
    ctx.beginPath(); ctx.moveTo(-36,-22); ctx.lineTo(-10,-14); ctx.moveTo(36,-22); ctx.lineTo(10,-14); ctx.stroke();
  } else if (expr === 'shy') {
    ctx.beginPath(); ctx.moveTo(-34,-14); ctx.quadraticCurveTo(-22,-20,-10,-16);
    ctx.moveTo(10,-16); ctx.quadraticCurveTo(22,-20,34,-14); ctx.stroke();
  } else if (expr !== 'deadpan') {
    ctx.beginPath(); ctx.moveTo(-34,-18); ctx.quadraticCurveTo(-21,-24,-9,-18);
    ctx.moveTo(9,-18); ctx.quadraticCurveTo(21,-24,34,-18); ctx.stroke();
  }

  // Signature Zanolini Mustache (clean natural arc, follows speech!)
  ctx.save(); ctx.translate(followLag*0.25, 20 + Math.sin(t*22)*2.0);
  ctx.fillStyle='#241914';
  ctx.beginPath();
  ctx.moveTo(-22,3); ctx.bezierCurveTo(-14,-7,-3,-6,0,-1);
  ctx.bezierCurveTo(3,-6,14,-7,22,3);
  ctx.bezierCurveTo(13,6,5,4,0,3); ctx.bezierCurveTo(-5,4,-13,6,-22,3);
  ctx.fill();
  ctx.restore();

  // Mouth (clean @historiasdertr shapes)
  ctx.strokeStyle='#0D0D12'; ctx.lineWidth=3.6; ctx.lineCap='round';
  if (expr === 'deadpan' || expr === 'shy') {
    ctx.beginPath(); ctx.moveTo(-10, 32); ctx.lineTo(10, 32); ctx.stroke();
  } else if (expr === 'surprised') {
    ctx.fillStyle='#7A1C24'; ctx.beginPath(); ctx.ellipse(0, 34, 8, 10, 0, 0, Math.PI*2); ctx.fill(); ctx.stroke();
  } else if (expr === 'shock_rise') {
    ctx.fillStyle='#FFFFFF'; ctx.beginPath(); ctx.roundRect(-20,27,40,18,6); ctx.fill(); ctx.stroke();
  } else {
    const open = 10 + Math.abs(Math.sin(t*18))*8;
    ctx.fillStyle='#FFFFFF';
    ctx.beginPath(); ctx.moveTo(-17,29); ctx.quadraticCurveTo(0,29+open,17,29); ctx.closePath(); ctx.fill(); ctx.stroke();
  }

  // Iconic Neon Alien Glasses (when revealed!)
  if (glasses) {
    ctx.save(); ctx.shadowColor='#66E800'; ctx.shadowBlur=16;
    ctx.strokeStyle='#66E800'; ctx.fillStyle='rgba(10,30,6,0.90)'; ctx.lineWidth=3.8;
    ctx.beginPath(); ctx.moveTo(-52,-8); ctx.lineTo(-4,-1); ctx.lineTo(-3,13); ctx.quadraticCurveTo(-26,21,-52,-8); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(52,-8); ctx.lineTo(4,-1); ctx.lineTo(3,13); ctx.quadraticCurveTo(26,21,52,-8); ctx.fill(); ctx.stroke();
    // Heartbeat wave inside lenses
    ctx.lineWidth=2.2;
    ctx.beginPath(); ctx.moveTo(-42,4); ctx.lineTo(-32,4); ctx.lineTo(-27,-3); ctx.lineTo(-20,10); ctx.lineTo(-14,0); ctx.lineTo(-9,4); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(9,4); ctx.lineTo(16,0); ctx.lineTo(21,10); ctx.lineTo(27,-3); ctx.lineTo(32,4); ctx.lineTo(42,4); ctx.stroke();
    // Antennae
    ctx.lineWidth=3.8;
    ctx.beginPath(); ctx.moveTo(-50,-8); ctx.lineTo(-65,-38); ctx.moveTo(50,-8); ctx.lineTo(65,-38); ctx.stroke();
    ctx.fillStyle='#66E800'; ctx.beginPath(); ctx.arc(-65,-40,4.8,0,Math.PI*2); ctx.fill();
    ctx.beginPath(); ctx.arc(65,-40,4.8,0,Math.PI*2); ctx.fill();
    ctx.restore();
  }

  ctx.restore();
  ctx.restore();
}

// ===== SUPPORTING CAST (FAITHFUL @historiasdertr CLEAN STYLE, NO BUGGY EYE LINES!) =====
function drawSupportCast(ctx, w, h, actor, t, lt, sx, sy) {
  ctx.save(); ctx.translate(w/2, h*0.60); ctx.scale(1.65*sx, 1.65*sy);
  if (actor === 'jair') {
    const fade = Math.max(0.15, 1 - lt * 0.25);
    // Detailed armchair
    ctx.fillStyle='#5A3D2E'; ctx.strokeStyle='#0D0D12'; ctx.lineWidth=4.5;
    ctx.beginPath(); ctx.roundRect(-84, 16, 168, 165, 22); ctx.fill(); ctx.stroke();
    ctx.fillStyle='#6B4B3A'; ctx.beginPath(); ctx.roundRect(-96, 86, 32, 95, 14); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.roundRect(64, 86, 32, 95, 14); ctx.fill(); ctx.stroke();
    // Empty coat remaining solid on the chair!
    ctx.fillStyle='#5B6B7C';
    ctx.beginPath(); ctx.moveTo(-58,175); ctx.bezierCurveTo(-58,86,-38,58,0,58); ctx.bezierCurveTo(38,58,58,86,58,175); ctx.closePath(); ctx.fill(); ctx.stroke();
    // Fading elderly head
    ctx.globalAlpha = fade;
    ctx.fillStyle='#E6D3C3'; ctx.beginPath(); ctx.arc(0,-18,58,0,Math.PI*2); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.arc(-18,-18,9,0.15*Math.PI,0.85*Math.PI); ctx.stroke();
    ctx.beginPath(); ctx.arc(18,-18,9,0.15*Math.PI,0.85*Math.PI); ctx.stroke();
    ctx.globalAlpha = 1;
  } else if (actor === 'kaua') {
    // Full body Atacante Kauã (fixed separate beginPath per eye!)
    ctx.strokeStyle='#8D5524'; ctx.lineWidth=14; ctx.lineCap='round';
    ctx.beginPath(); ctx.moveTo(-22,160); ctx.lineTo(-24,220); ctx.moveTo(22,160); ctx.lineTo(24,220); ctx.stroke();
    ctx.fillStyle='#1D4ED8'; ctx.strokeStyle='#0D0D12'; ctx.lineWidth=4;
    ctx.beginPath(); ctx.roundRect(-48,132,96,42,10); ctx.fill(); ctx.stroke();
    // Yellow jersey
    ctx.fillStyle='#F4D03F';
    ctx.beginPath(); ctx.moveTo(-56,142); ctx.bezierCurveTo(-56,74,-36,46,0,46); ctx.bezierCurveTo(36,46,56,74,56,142); ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.fillStyle='#1D4ED8'; ctx.fillRect(-16,86,32,12);
    // Raised arms celebrating
    ctx.strokeStyle='#8D5524'; ctx.lineWidth=16; ctx.lineCap='round';
    ctx.beginPath(); ctx.moveTo(-48,78); ctx.lineTo(-92,10); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(48,78); ctx.lineTo(92,10); ctx.stroke();
    // Head
    ctx.fillStyle='#8D5524'; ctx.strokeStyle='#0D0D12'; ctx.lineWidth=4.5;
    ctx.beginPath(); ctx.arc(0,-22,60,0,Math.PI*2); ctx.fill(); ctx.stroke();
    ctx.fillStyle='#141215'; ctx.beginPath(); ctx.arc(0,-34,58,Math.PI,0); ctx.fill();
    // Clean separate dot eyes!
    [-19,19].forEach(ex=>{
      ctx.fillStyle='#141215'; ctx.beginPath(); ctx.arc(ex,-22,6.5,0,Math.PI*2); ctx.fill();
      ctx.fillStyle='#FFFFFF'; ctx.beginPath(); ctx.arc(ex+2,-24,2.2,0,Math.PI*2); ctx.fill();
    });
    ctx.fillStyle='#FFFFFF'; ctx.beginPath(); ctx.moveTo(-20,4); ctx.quadraticCurveTo(0,24,20,4); ctx.closePath(); ctx.fill(); ctx.stroke();
  } else if (actor === 'enzo_young' || actor === 'enzo_choir') {
    if (actor === 'enzo_choir') {
      [-126, 126].forEach(ox=>{
        ctx.fillStyle='#7F1D1D'; ctx.strokeStyle='#0D0D12'; ctx.lineWidth=4;
        ctx.beginPath(); ctx.roundRect(ox-34,68,68,108,24); ctx.fill(); ctx.stroke();
        ctx.fillStyle='#F2C4A2'; ctx.beginPath(); ctx.arc(ox,26,36,0,Math.PI*2); ctx.fill(); ctx.stroke();
        ctx.fillStyle='#141215'; ctx.beginPath(); ctx.arc(ox-11,22,4,0,Math.PI*2); ctx.fill();
        ctx.beginPath(); ctx.arc(ox+11,22,4,0,Math.PI*2); ctx.fill();
        ctx.fillStyle='#7A1C24'; ctx.beginPath(); ctx.arc(ox,40,7+Math.abs(Math.sin(t*14))*4,0,Math.PI*2); ctx.fill();
      });
    }
    ctx.fillStyle='#1E3A8A'; ctx.strokeStyle='#0D0D12'; ctx.lineWidth=4.5;
    ctx.beginPath(); ctx.moveTo(-62,170); ctx.bezierCurveTo(-62,76,-40,46,0,46); ctx.bezierCurveTo(40,46,62,76,62,170); ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.strokeStyle='#F4D03F'; ctx.lineWidth=5; ctx.beginPath(); ctx.arc(0,74,24,0.15*Math.PI,0.85*Math.PI); ctx.stroke();
    ctx.fillStyle='#F6CEB2'; ctx.strokeStyle='#0D0D12'; ctx.lineWidth=4.5;
    ctx.beginPath(); ctx.arc(0,-22,60,0,Math.PI*2); ctx.fill(); ctx.stroke();
    ctx.fillStyle='#D9A520'; ctx.beginPath(); ctx.arc(0,-34,60,Math.PI,0); ctx.fill(); ctx.stroke();
    ctx.lineWidth=5; ctx.beginPath(); ctx.moveTo(-34,-40); ctx.lineTo(-10,-32); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(34,-40); ctx.lineTo(10,-32); ctx.stroke();
    [-19,19].forEach(ex=>{ ctx.fillStyle='#141215'; ctx.beginPath(); ctx.arc(ex,-20,6,0,Math.PI*2); ctx.fill(); });
    ctx.beginPath(); ctx.moveTo(-14,8); ctx.quadraticCurveTo(0,18,14,6); ctx.stroke();
  } else if (actor === 'enzo_ghost') {
    // Exact V3 Frame #2 ghostly pale old Enzo close-up!
    ctx.scale(1.22, 1.22);
    ctx.globalAlpha = 0.70 + Math.sin(t*7)*0.07;
    ctx.fillStyle='#24344D'; ctx.strokeStyle='#0D0D12'; ctx.lineWidth=4.5;
    ctx.beginPath(); ctx.moveTo(-68,175); ctx.bezierCurveTo(-68,78,-42,48,0,48); ctx.bezierCurveTo(42,48,68,78,68,175); ctx.closePath(); ctx.fill(); ctx.stroke();
    // Pale grey ghostly head
    const gg=ctx.createRadialGradient(-12,-36,10,0,-22,68);
    gg.addColorStop(0,'#F1F5F9'); gg.addColorStop(1,'#CBD5E1');
    ctx.fillStyle=gg; ctx.beginPath(); ctx.arc(0,-22,64,0,Math.PI*2); ctx.fill(); ctx.stroke();
    ctx.fillStyle='#94A3B8';
    ctx.beginPath(); ctx.arc(-58,-28,15,0,Math.PI*2); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.arc(58,-28,15,0,Math.PI*2); ctx.fill(); ctx.stroke();
    // Wide white shocked eyes with tiny pinpoint pupils!
    [-22,22].forEach(ex=>{
      ctx.fillStyle='#FFFFFF'; ctx.beginPath(); ctx.arc(ex,-24,15,0,Math.PI*2); ctx.fill(); ctx.stroke();
      ctx.fillStyle='#0D0D12'; ctx.beginPath(); ctx.arc(ex,-24,3.4,0,Math.PI*2); ctx.fill();
    });
    ctx.fillStyle='#7A1C24'; ctx.beginPath(); ctx.ellipse(0,14,11,14,0,0,Math.PI*2); ctx.fill(); ctx.stroke();
    ctx.globalAlpha = 1;
  }
  ctx.restore();
}

// ===== FLOATING LIFE COUNTERS (CLEAN @historiasdertr STYLE — NO TOP BOXES!) =====
function drawCounter(ctx, w, y, text, style, localT, t) {
  if (!text || style === 'none') return;
  const pop = cubicBezier(0.34, 1.56, 0.64, 1.0, Math.min(1, localT / 0.34));
  ctx.save();
  ctx.translate(w/2, y - Math.sin(t*3.8)*7);
  ctx.scale(pop, pop);

  if (style === 'red_badge') {
    // Glossy red circle badge like V3 Capa HD ("1")!
    ctx.shadowColor='rgba(201,36,43,0.6)'; ctx.shadowBlur=18;
    ctx.fillStyle='#C9242B'; ctx.strokeStyle='#0D0D12'; ctx.lineWidth=6;
    ctx.beginPath(); ctx.arc(0,0,50,0,Math.PI*2); ctx.fill(); ctx.stroke();
    ctx.shadowBlur=0;
    ctx.fillStyle='rgba(255,255,255,0.35)';
    ctx.beginPath(); ctx.ellipse(-18,-20,12,6,-0.5,0,Math.PI*2); ctx.fill();
    ctx.font='900 54px Impact, Arial Black, sans-serif'; ctx.textAlign='center';
    ctx.fillStyle='#FFFFFF'; ctx.fillText(text, 0, 20);
  } else {
    const col = style === 'neon_rise' ? '#66E800' : (style === 'blue_glow' ? '#60A5FA' : '#FFE066');
    ctx.shadowColor = col; ctx.shadowBlur = 22;
    ctx.font='900 68px Impact, Arial Black, sans-serif'; ctx.textAlign='center';
    ctx.lineWidth=11; ctx.strokeStyle='#0D0D12';
    ctx.strokeText(text, 0, 0);
    ctx.fillStyle = col;
    ctx.fillText(text, 0, 0);
  }
  ctx.restore();
}

window.renderV2Frame = function(sc, t, localT) {
  const c = document.getElementById('c'), ctx = c.getContext('2d'), w = 720, h = 1280;
  const { p, speed, cfg } = evalVel(sc.vel, localT);

  const stretch = Math.min(0.15, speed * 0.038);
  const sx = 1 + stretch * (cfg.slideX ? 1 : -0.5);
  const sy = 1 / sx;
  const followLag = Math.min(11, speed * 3.0) * (cfg.slideX ? -1 : 1);

  const zoom = cfg.zoomFrom + (cfg.zoomTo - cfg.zoomFrom) * p;
  const slideX = cfg.slideX ? cfg.slideX * (1 - p) : 0;
  const dec = Math.exp(-5.0 * localT);
  const shX = cfg.shake ? Math.sin(localT * 66) * cfg.shake * dec : 0;
  const shY = cfg.shake ? Math.cos(localT * 58) * cfg.shake * dec : 0;

  // 2-frame Impact Frame
  if (cfg.impact && localT < 0.075) {
    ctx.fillStyle='#050608'; ctx.fillRect(0,0,w,h);
    ctx.fillStyle='#66E800';
    for(let i=0;i<14;i++){
      ctx.save(); ctx.translate(w/2,h*0.52); ctx.rotate(i*Math.PI/7);
      ctx.beginPath(); ctx.moveTo(55,0); ctx.lineTo(520,-22); ctx.lineTo(520,22); ctx.closePath(); ctx.fill();
      ctx.restore();
    }
    return c.toDataURL('image/jpeg', 0.91).split(',')[1];
  }

  ctx.save();
  ctx.translate(w/2 + shX, h/2 + shY);
  ctx.scale(zoom, zoom);
  ctx.translate(-w/2, -h/2);

  const isClose = sc.shot === 'closeup_face' || sc.shot === 'closeup_robe';
  drawRichEnv(ctx, w, h, sc.env, t, isClose);

  // Actors positioned by cinematic shot type!
  if (sc.actor === 'zanolini') {
    const scale = sc.shot === 'closeup_robe' ? 2.65 : (sc.shot === 'closeup_face' ? 2.45 : (sc.shot === 'wide' ? 1.50 : 1.90));
    const cy = sc.shot === 'closeup_robe' ? h*0.44 : (sc.shot === 'closeup_face' ? h*0.60 : (sc.shot === 'wide' ? h*0.56 : h*0.60));
    drawZanoliniFaithful(ctx, w/2 + slideX, cy, scale, {
      expr: sc.expr, glasses: sc.glasses, robeGlow: sc.robeGlow, t, sx, sy, followLag, fullBody: sc.shot === 'wide'
    });
  } else if (sc.actor === 'zanolini_beam') {
    const liftY = h*0.64 - localT * 36;
    drawZanoliniFaithful(ctx, w/2, liftY, 1.52, {
      expr: sc.expr, glasses: true, robeGlow: true, t, sx, sy, followLag, fullBody: true, joinha: true
    });
  } else if (sc.actor === 'bully_scene') {
    ctx.save(); ctx.translate(-150, 20); drawSupportCast(ctx, w, h, 'enzo_young', t, localT, 0.78, 0.78); ctx.restore();
    drawZanoliniFaithful(ctx, w*0.68 + slideX*0.5, h*0.58, 1.45, {
      expr: 'deadpan', glasses: false, robeGlow: false, t, sx, sy, followLag, fullBody: true
    });
  } else {
    drawSupportCast(ctx, w, h, sc.actor, t, localT, sx, sy);
  }

  // Floating Life Counter (NO top box — clean @historiasdertr framing!)
  const counterY = sc.env === 'rain_ufo' ? 150 : 255;
  drawCounter(ctx, w, counterY, sc.counter, sc.counterStyle, localT, t);

  // Clean @historiasdertr centered lower-middle subtitle!
  ctx.font = '900 38px Impact, Arial Black, sans-serif'; ctx.textAlign = 'center';
  ctx.lineWidth = 10; ctx.strokeStyle = '#000000';
  ctx.strokeText(sc.cap, w/2, h - 185);
  ctx.fillStyle = sc.counterStyle === 'neon_rise' ? '#B4FF66' : '#FFFFFF';
  ctx.fillText(sc.cap, w/2, h - 185);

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


def main():
    asyncio.run(gen_audio())
    durs, lines = [], []
    for sc in SCENES:
        mp3 = TMP_AUDIO / f"sc_{sc['id']:02d}.mp3"
        durs.append(probe_dur(mp3))
        lines.append(f"file '{mp3.as_posix()}'")

    concat_txt = TMP_AUDIO / "concat.txt"
    concat_txt.write_text("\n".join(lines))
    full_audio = OUT_DIR / "ep04_zanolini_roupao_et_v2.mp3"
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
        "-i", str(concat_txt), "-c:a", "libmp3lame", "-b:a", "128k", str(full_audio),
    ], check=True)
    total_dur = sum(durs)
    print(f"V2 Synced audio: {total_dur:.2f}s across {len(SCENES)} scenes.")

    html_path = STUDIO / "scripts" / "_stage_ep04_v2.html"
    html_path.write_text(STAGE_HTML)
    out_mp4 = OUT_DIR / "ep04_zanolini_roupao_et_v2.mp4"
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
        for sc, sdur in zip(SCENES, durs):
            n_frames = max(1, round(sdur * fps))
            for f in range(n_frames):
                local_t = f / fps
                b64 = page.evaluate(
                    "([sc, t, lt]) => window.renderV2Frame(sc, t, lt)",
                    [sc, global_t, local_t],
                )
                proc.stdin.write(base64.b64decode(b64))
                global_t += 1.0 / fps
        proc.stdin.close()
        proc.wait()
        if proc.returncode != 0:
            raise RuntimeError("ffmpeg V2 failed!")
        browser.close()

    html_path.unlink(missing_ok=True)
    print(f"RENDERED V2: {out_mp4} ({total_dur:.2f}s, {out_mp4.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
