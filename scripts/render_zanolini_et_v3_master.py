#!/usr/bin/env python3
"""
Zanolini Studio — V3 STUDIO MASTER ("O Segredo do Roupão de ET")
Uses the 6 studio-grade 768x1376 @historiasdertr-identical keyframes + Speed Graph velocity camera animation
+ animated overlays (glowing life counters, falling rain, lightning, animated neon-green Alien Glasses
calibrated to Zanolini's exact eye coordinates (373, 492), UFO + tractor beam) + per-scene synced PT-BR TTS!
"""

import asyncio
import base64
import subprocess
from pathlib import Path

import edge_tts
from playwright.sync_api import sync_playwright

STUDIO = Path("/home/antigravity/zanolini_studio")
KF_DIR = STUDIO / "assets" / "keyframes_v3"
OUT_DIR = STUDIO / "output"
TMP_AUDIO = OUT_DIR / "_ep04_v3_audio"
OUT_DIR.mkdir(parents=True, exist_ok=True)
TMP_AUDIO.mkdir(parents=True, exist_ok=True)

# 15 fast, high-retention scenes (~60s total) using the 6 HD studio keyframes with distinct framing, crops & VFX!
SCENES = [
    {"id": 1, "img": "cena01_zanolini_quarto.jpg", "vel": "VEL-01",
     "fx": "sparkles", "z0": 1.12, "z1": 1.02, "cx0": 0.50, "cy0": 0.48, "cx1": 0.50, "cy1": 0.48,
     "counter": "+1", "cStyle": "gold", "cxC": 0.50, "cyC": 0.16, "cap": "SÓ VIVE SE FALAM SEU NOME",
     "text": "Nesse mundo, você só vive enquanto alguém fala o seu nome."},

    {"id": 2, "img": "cena05_asilo_jair.jpg", "vel": "VEL-04",
     "fx": "dust", "z0": 1.00, "z1": 1.10, "cx0": 0.50, "cy0": 0.46, "cx1": 0.50, "cy1": 0.44,
     "counter": "0", "cStyle": "red_badge", "cxC": 0.50, "cyC": 0.22, "cap": "QUANDO PARAM... VOCÊ SOME",
     "text": "Cada vez que falam, mais um dia. Quando param... só sobra o casaco na cadeira."},

    {"id": 3, "img": "cena03_estadio_kaua.jpg", "vel": "VEL-01",
     "fx": "confetti", "z0": 1.14, "z1": 1.00, "cx0": 0.50, "cy0": 0.52, "cx1": 0.50, "cy1": 0.50,
     "counter": "182.500", "cStyle": "blue", "cxC": 0.50, "cyC": 0.24, "cap": "500 ANOS GARANTIDOS!",
     "text": "O atacante Kauã escuta um estádio inteiro gritar seu nome. Vai viver quinhentos anos!"},

    {"id": 4, "img": "cena06_leilao_coral.jpg", "vel": "VEL-02",
     "fx": "sparkles", "z0": 1.02, "z1": 1.14, "cx0": 0.50, "cy0": 0.45, "cx1": 0.50, "cy1": 0.42,
     "counter": "R$ 2M", "cStyle": "gold", "cxC": 0.50, "cyC": 0.18, "cap": "CORAL PRO ENZO",
     "text": "Os ricos compram nomes em leilão. O pai do Enzo pagava um coral pra cantar o nome dele o dia todo."},

    {"id": 5, "img": "cena02_escola_zanolini.jpg", "vel": "VEL-01",
     "fx": "none", "z0": 1.48, "z1": 1.42, "cx0": 0.25, "cy0": 0.46, "cx1": 0.27, "cy1": 0.46,
     "counter": "42.000", "cStyle": "blue", "cxC": 0.44, "cyC": 0.18, "cap": "ENZO SE ACHAVA O DONO",
     "text": "Na escola, o Enzo ria de todo mundo..."},

    {"id": 6, "img": "cena02_escola_zanolini.jpg", "vel": "VEL-01",
     "fx": "none", "z0": 1.45, "z1": 1.52, "cx0": 0.28, "cy0": 0.46, "cx1": 0.74, "cy1": 0.44,
     "counter": "1", "cStyle": "red_badge", "cxC": 0.56, "cyC": 0.16, "cap": "PRINCIPALMENTE DO ZANOLINI",
     "text": "Principalmente do Zanolini, no fundo da sala."},

    {"id": 7, "img": "cena01_zanolini_quarto.jpg", "vel": "VEL-02",
     "fx": "robe_glow", "z0": 1.45, "z1": 1.56, "cx0": 0.50, "cy0": 0.72, "cx1": 0.50, "cy1": 0.68,
     "counter": "", "cStyle": "none", "cxC": 0.50, "cyC": 0.18, "cap": "O ROUPÃO DE ET",
     "text": "Ele nunca tirava um roupão preto bizarro cheio de ET verde."},

    {"id": 8, "img": "cena02_escola_zanolini.jpg", "vel": "VEL-05",
     "fx": "none", "z0": 1.12, "z1": 1.00, "cx0": 0.50, "cy0": 0.48, "cx1": 0.50, "cy1": 0.48,
     "counter": "+1", "cStyle": "gold", "cxC": 0.74, "cyC": 0.19, "cap": "'ESQUISITO DO ROUPÃO DE ET!'",
     "text": "O Enzo gritava: sai daqui, esquisito do roupão de ET! Ninguém vai lembrar de você!"},

    {"id": 9, "img": "cena01_zanolini_quarto.jpg", "vel": "VEL-04",
     "fx": "dark_mood", "z0": 1.02, "z1": 1.12, "cx0": 0.50, "cy0": 0.44, "cx1": 0.50, "cy1": 0.40,
     "counter": "1", "cStyle": "red_badge", "cxC": 0.50, "cyC": 0.16, "cap": "DEVIA TER SUMIDO...",
     "text": "Pela regra, o Zanolini devia ter sumido no primeiro mês."},

    {"id": 10, "img": "cena01_zanolini_quarto.jpg", "vel": "VEL-03",
     "fx": "power_lightning", "z0": 1.35, "z1": 1.52, "cx0": 0.50, "cy0": 0.38, "cx1": 0.50, "cy1": 0.36,
     "counter": "RISING", "cStyle": "neon", "cxC": 0.50, "cyC": 0.15, "cap": "NÃO PARAVA DE SUBIR!!",
     "text": "Só que o número em cima da cabeça dele... não parava de subir! Passou o Enzo, passou o Kauã!"},

    {"id": 11, "img": "cena04_enzo_fantasma.jpg", "vel": "VEL-04",
     "fx": "rain", "z0": 1.00, "z1": 1.10, "cx0": 0.50, "cy0": 0.46, "cx1": 0.50, "cy1": 0.44,
     "counter": "1", "cStyle": "red_badge", "cxC": 0.50, "cyC": 0.16, "cap": "80 ANOS DEPOIS...",
     "text": "Oitenta anos depois, o dinheiro acabou e o coral parou. Quase transparente, na chuva, o Enzo bateu na única porta."},

    {"id": 12, "img": "cena01_zanolini_quarto.jpg", "vel": "VEL-01",
     "fx": "rain_green", "z0": 1.14, "z1": 1.04, "cx0": 0.50, "cy0": 0.46, "cx1": 0.50, "cy1": 0.46,
     "counter": "∞", "cStyle": "neon", "cxC": 0.50, "cyC": 0.16, "cap": "NÃO ENVELHECEU UM DIA",
     "text": "A porta abriu... e o Zanolini não tinha envelhecido um único dia, usando o mesmo roupão de ET."},

    {"id": 13, "img": "cena04_enzo_fantasma.jpg", "vel": "VEL-02",
     "fx": "rain", "z0": 1.18, "z1": 1.28, "cx0": 0.50, "cy0": 0.42, "cx1": 0.50, "cy1": 0.40,
     "counter": "0", "cStyle": "red_badge", "cxC": 0.50, "cyC": 0.15, "cap": "'QUAL É O SEGREDO?!'",
     "text": "O Enzo gelou: por favor... qual é o seu segredo?!"},

    {"id": 14, "img": "cena01_zanolini_quarto.jpg", "vel": "VEL-03",
     "fx": "alien_glasses_reveal", "z0": 1.38, "z1": 1.50, "cx0": 0.50, "cy0": 0.40, "cx1": 0.50, "cy1": 0.38,
     "counter": "∞", "cStyle": "neon", "cxC": 0.50, "cyC": 0.14, "cap": "NÃO É FANTASIA...",
     "text": "O Zanolini ajeitou o roupão, botou os óculos verdes e sorriu: isso não é fantasia... é o meu uniforme!"},

    {"id": 15, "img": "cena01_zanolini_quarto.jpg", "vel": "VEL-05",
     "fx": "ufo_abduction", "z0": 1.08, "z1": 1.00, "cx0": 0.50, "cy0": 0.46, "cx1": 0.50, "cy1": 0.46,
     "counter": "∞", "cStyle": "neon", "cxC": 0.50, "cyC": 0.12, "cap": "ELE SEMPRE FOI UM ET!!",
     "text": "Eu nunca fui desse planeta. E todo dia o mundo inteiro fala ET! Menos foco, mais ansiedade... até a próxima galáxia!"},
]


STAGE_HTML = r"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8"><style>body{margin:0;background:#000;overflow:hidden;}</style></head>
<body>
<canvas id="c" width="768" height="1376"></canvas>
<script>
const IMAGES = {};
window.loadImages = async function(map) {
  await Promise.all(Object.entries(map).map(([k, uri]) => new Promise((res, rej) => {
    const im = new Image();
    im.onload = () => { IMAGES[k] = im; res(); };
    im.onerror = rej;
    im.src = uri;
  })));
  return Object.keys(IMAGES).length;
};

// ===== TRUE SPEED GRAPH CUBIC BEZIER + DERIVATIVE =====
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

const VEL_CFG = {
  'VEL-01': { bz:[0.08,0.92,0.18,1.0], dur:0.42, shake:0 },
  'VEL-02': { bz:[0.34,1.56,0.64,1.0], dur:0.45, shake:0 },
  'VEL-03': { bz:[0.68,-0.55,0.27,1.55], dur:0.50, shake:12, impact:true },
  'VEL-04': { bz:[0.76,0.0,0.24,1.0],  dur:3.20, shake:0 },
  'VEL-05': { bz:[0.70,0.0,0.84,0.0],  dur:0.26, shake:18, impact:true },
};

// Draws calibrated Neon Alien Glasses directly onto Zanolini's exact face coordinates (373, 492) in image space!
function drawAlienGlassesOnZano(ctx, localT, t) {
  const pop = cubicBezier(0.34, 1.56, 0.64, 1.0, Math.min(1, localT / 0.36));
  const dropY = -120 * (1 - pop);
  ctx.save();
  ctx.translate(376, 492 + dropY);
  ctx.scale(0.85 + 0.15 * pop, 0.85 + 0.15 * pop);

  ctx.shadowColor = '#66E800'; ctx.shadowBlur = 24;
  ctx.strokeStyle = '#66E800'; ctx.fillStyle = 'rgba(8, 28, 6, 0.92)'; ctx.lineWidth = 8;
  // Left alien lens (over x=324 -> -52)
  ctx.beginPath();
  ctx.moveTo(-116, -24); ctx.lineTo(-10, -4); ctx.lineTo(-8, 28);
  ctx.quadraticCurveTo(-68, 46, -116, -24); ctx.closePath(); ctx.fill(); ctx.stroke();
  // Right alien lens (over x=428 -> +52)
  ctx.beginPath();
  ctx.moveTo(116, -24); ctx.lineTo(10, -4); ctx.lineTo(8, 28);
  ctx.quadraticCurveTo(68, 46, 116, -24); ctx.closePath(); ctx.fill(); ctx.stroke();

  // Animated glowing ECG heartbeat wave inside lenses!
  ctx.lineWidth = 4; ctx.strokeStyle = '#B4FF66';
  const pulse = Math.sin(t * 16) * 8;
  ctx.beginPath();
  ctx.moveTo(-94, 4); ctx.lineTo(-74, 4); ctx.lineTo(-64, -14 - pulse); ctx.lineTo(-50, 22 + pulse); ctx.lineTo(-36, -6); ctx.lineTo(-22, 4);
  ctx.stroke();
  ctx.beginPath();
  ctx.moveTo(22, 4); ctx.lineTo(36, -6); ctx.lineTo(50, 22 + pulse); ctx.lineTo(64, -14 - pulse); ctx.lineTo(74, 4); ctx.lineTo(94, 4);
  ctx.stroke();

  // Antennae
  ctx.strokeStyle = '#66E800'; ctx.lineWidth = 8; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.moveTo(-112, -24); ctx.lineTo(-142, -92); ctx.moveTo(112, -24); ctx.lineTo(142, -92); ctx.stroke();
  ctx.fillStyle = '#B4FF66';
  ctx.beginPath(); ctx.arc(-142, -96, 11, 0, Math.PI*2); ctx.fill();
  ctx.beginPath(); ctx.arc(142, -96, 11, 0, Math.PI*2); ctx.fill();
  ctx.restore();
}

window.renderMasterFrame = function(sc, t, localT, sdur) {
  const c = document.getElementById('c'), ctx = c.getContext('2d'), w = 768, h = 1376;
  const cfg = VEL_CFG[sc.vel] || VEL_CFG['VEL-01'];
  const u = Math.min(1, localT / Math.max(0.25, cfg.dur));
  const p = cubicBezier(cfg.bz[0], cfg.bz[1], cfg.bz[2], cfg.bz[3], u);

  // Also add continuous subtle breathing drift across the whole scene so image is ALWAYS alive!
  const drift = Math.min(1, localT / Math.max(0.5, sdur));
  const zoom = sc.z0 + (sc.z1 - sc.z0) * (sc.vel === 'VEL-04' ? drift : p) + Math.sin(t * 2.4) * 0.008;
  const cx = (sc.cx0 + (sc.cx1 - sc.cx0) * p) * w;
  const cy = (sc.cy0 + (sc.cy1 - sc.cy0) * p) * h;

  const dec = Math.exp(-4.8 * localT);
  const shX = cfg.shake ? Math.sin(localT * 68) * cfg.shake * dec : 0;
  const shY = cfg.shake ? Math.cos(localT * 58) * cfg.shake * dec : 0;

  // 2-frame Impact Frame on strike/climax
  if (cfg.impact && localT < 0.075) {
    ctx.fillStyle = '#050608'; ctx.fillRect(0, 0, w, h);
    ctx.fillStyle = '#66E800';
    for (let i = 0; i < 14; i++) {
      ctx.save(); ctx.translate(w/2, h*0.46); ctx.rotate(i * Math.PI/7);
      ctx.beginPath(); ctx.moveTo(55, 0); ctx.lineTo(540, -24); ctx.lineTo(540, 24); ctx.closePath(); ctx.fill();
      ctx.restore();
    }
    return c.toDataURL('image/jpeg', 0.91).split(',')[1];
  }

  ctx.fillStyle = '#05060A'; ctx.fillRect(0, 0, w, h);

  // Draw HD Studio Keyframe in World Camera Transform
  ctx.save();
  ctx.translate(w/2 + shX, h/2 + shY);
  ctx.scale(zoom, zoom);
  ctx.translate(-cx, -cy);

  const im = IMAGES[sc.img];
  if (im) {
    // Subtle vertical float on abduction finale!
    const abductY = sc.fx === 'ufo_abduction' ? -Math.min(70, localT * 18) : 0;
    ctx.drawImage(im, 0, abductY, w, h);
  }

  // Image-space VFX (locked to Zanolini's exact body/face!)
  if (sc.fx === 'robe_glow') {
    const rg = ctx.createRadialGradient(384, 960, 40, 384, 960, 320);
    rg.addColorStop(0, `rgba(102,232,0,${0.26 + 0.14*Math.sin(t*10)})`);
    rg.addColorStop(1, 'rgba(102,232,0,0)');
    ctx.fillStyle = rg; ctx.fillRect(0, 500, w, 876);
  }
  if (sc.fx === 'alien_glasses_reveal' || sc.fx === 'ufo_abduction') {
    // Neon green glow halo behind Zanolini + calibrated Neon Alien Glasses right on his eyes!
    const ng = ctx.createRadialGradient(380, 520, 40, 380, 520, 420);
    ng.addColorStop(0, 'rgba(102,232,0,0.34)'); ng.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = ng; ctx.fillRect(0, 0, w, h);
    if (sc.fx === 'ufo_abduction') {
      const abductY = -Math.min(70, localT * 18);
      ctx.save(); ctx.translate(0, abductY);
      drawAlienGlassesOnZano(ctx, 1.0, t);
      ctx.restore();
    } else {
      drawAlienGlassesOnZano(ctx, localT, t);
    }
  }
  if (sc.fx === 'power_lightning') {
    // Glowing green energy + anime white lightning bolts crackling around Zanolini!
    const pg = ctx.createRadialGradient(380, 460, 30, 380, 460, 340);
    pg.addColorStop(0, 'rgba(102,232,0,0.32)'); pg.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = pg; ctx.fillRect(0, 0, w, h);
    ctx.strokeStyle = '#FFFFFF'; ctx.shadowColor = '#66E800'; ctx.shadowBlur = 14; ctx.lineWidth = 5;
    const j = Math.sin(t * 45) * 18;
    ctx.beginPath(); ctx.moveTo(190, 260); ctx.lineTo(265+j, 390); ctx.lineTo(230, 415); ctx.lineTo(295-j, 530); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(570, 250); ctx.lineTo(495-j, 385); ctx.lineTo(530, 410); ctx.lineTo(465+j, 520); ctx.stroke();
    ctx.shadowBlur = 0;
  }
  ctx.restore();

  // ===== SCREEN-SPACE ATMOSPHERIC VFX =====
  if (sc.fx === 'dark_mood') {
    ctx.fillStyle = 'rgba(4, 6, 18, 0.42)'; ctx.fillRect(0, 0, w, h);
  }
  if (sc.fx === 'rain_green' || sc.fx === 'ufo_abduction') {
    ctx.fillStyle = 'rgba(6, 26, 18, 0.34)'; ctx.fillRect(0, 0, w, h);
  }
  if (sc.fx === 'ufo_abduction') {
    // Volumetric UFO tractor beam + hovering glowing neon UFO at top!
    const uy = 215 + Math.sin(t * 5) * 10;
    const bg = ctx.createLinearGradient(w/2, uy+35, w/2, h);
    bg.addColorStop(0, 'rgba(102,232,0,0.58)'); bg.addColorStop(1, 'rgba(102,232,0,0.08)');
    ctx.fillStyle = bg;
    ctx.beginPath(); ctx.moveTo(w/2-95, uy+32); ctx.lineTo(w/2+95, uy+32); ctx.lineTo(w/2+310, h); ctx.lineTo(w/2-310, h); ctx.closePath(); ctx.fill();
    ctx.save(); ctx.translate(w/2, uy);
    ctx.shadowColor = '#66E800'; ctx.shadowBlur = 32;
    ctx.fillStyle = '#1E293B'; ctx.strokeStyle = '#0D0D12'; ctx.lineWidth = 6;
    ctx.beginPath(); ctx.ellipse(0, 20, 210, 52, 0, 0, Math.PI*2); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#66E800'; ctx.beginPath(); ctx.arc(0, 2, 82, Math.PI, 0); ctx.closePath(); ctx.fill(); ctx.stroke();
    for (let k=-3; k<=3; k++) {
      ctx.fillStyle = ((k + Math.floor(t*12))%2===0) ? '#E2FFAE' : '#66E800';
      ctx.beginPath(); ctx.arc(k*50, 24, 11, 0, Math.PI*2); ctx.fill();
    }
    ctx.restore();
  }
  if (sc.fx === 'rain' || sc.fx === 'rain_green' || sc.fx === 'ufo_abduction') {
    ctx.strokeStyle = sc.fx === 'rain' ? 'rgba(195,225,255,0.42)' : 'rgba(170,255,195,0.38)';
    ctx.lineWidth = 2.6;
    for (let i = 0; i < 110; i++) {
      const rx = (i * 83 + t * 145) % (w + 120) - 60;
      const ry = (i * 137 + t * 880) % (h + 120) - 60;
      ctx.beginPath(); ctx.moveTo(rx, ry); ctx.lineTo(rx - 14, ry + 48); ctx.stroke();
    }
  }
  if (sc.fx === 'confetti' || sc.fx === 'sparkles' || sc.fx === 'dust') {
    for (let i = 0; i < 36; i++) {
      ctx.fillStyle = sc.fx === 'dust' ? 'rgba(255,248,220,0.45)' : ['#FFE600','#FFFFFF','#66E800','#60A5FA'][i%4];
      const px = (i * 71 + t * (sc.fx==='dust'?12:35)) % w;
      const py = (i * 119 + t * (sc.fx==='dust'?-18:135) + h) % h;
      ctx.beginPath(); ctx.arc(px, py, sc.fx==='dust'?3:4.5, 0, Math.PI*2); ctx.fill();
    }
  }

  // ===== FLOATING LIFE COUNTER (EXACT @historiasdertr STYLE) =====
  if (sc.counter && sc.cStyle !== 'none') {
    const cPop = cubicBezier(0.34, 1.56, 0.64, 1.0, Math.min(1, localT / 0.34));
    let txt = sc.counter;
    if (txt === 'RISING') {
      const val = Math.floor(42000 + Math.pow(Math.min(1, localT / Math.max(1, sdur)), 1.6) * 957999);
      txt = val.toLocaleString('pt-BR');
    }
    ctx.save();
    ctx.translate(sc.cxC * w, sc.cyC * h - Math.sin(t * 4) * 8);
    ctx.scale(cPop, cPop);
    if (sc.cStyle === 'red_badge') {
      ctx.shadowColor = 'rgba(201,36,43,0.7)'; ctx.shadowBlur = 20;
      ctx.fillStyle = '#C9242B'; ctx.strokeStyle = '#0D0D12'; ctx.lineWidth = 6;
      ctx.beginPath(); ctx.arc(0, 0, 52, 0, Math.PI*2); ctx.fill(); ctx.stroke();
      ctx.shadowBlur = 0;
      ctx.fillStyle = 'rgba(255,255,255,0.35)';
      ctx.beginPath(); ctx.ellipse(-18, -20, 12, 6, -0.5, 0, Math.PI*2); ctx.fill();
      ctx.font = '900 56px Impact, Arial Black, sans-serif'; ctx.textAlign = 'center';
      ctx.fillStyle = '#FFFFFF'; ctx.fillText(txt, 0, 21);
    } else {
      const col = sc.cStyle === 'neon' ? '#66E800' : (sc.cStyle === 'blue' ? '#60A5FA' : '#FFE066');
      ctx.shadowColor = col; ctx.shadowBlur = 24;
      ctx.font = '900 74px Impact, Arial Black, sans-serif'; ctx.textAlign = 'center';
      ctx.lineWidth = 12; ctx.strokeStyle = '#0D0D12';
      ctx.strokeText(txt, 0, 0);
      ctx.fillStyle = col; ctx.fillText(txt, 0, 0);
    }
    ctx.restore();
  }

  // ===== EXACT @historiasdertr COMPACT CENTERED SUBTITLE =====
  const capPop = cubicBezier(0.22, 1.0, 0.36, 1.0, Math.min(1, localT / 0.22));
  ctx.save();
  ctx.translate(w/2, h * 0.78);
  ctx.scale(0.92 + 0.08 * capPop, 0.92 + 0.08 * capPop);
  ctx.font = '900 40px Impact, Arial Black, sans-serif'; ctx.textAlign = 'center';
  ctx.lineWidth = 11; ctx.strokeStyle = '#000000';
  ctx.strokeText(sc.cap, 0, 0);
  ctx.fillStyle = sc.cStyle === 'neon' ? '#B4FF66' : '#FFE600';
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


def main():
    asyncio.run(gen_audio())
    durs, lines = [], []
    for sc in SCENES:
        mp3 = TMP_AUDIO / f"sc_{sc['id']:02d}.mp3"
        durs.append(probe_dur(mp3))
        lines.append(f"file '{mp3.as_posix()}'")

    concat_txt = TMP_AUDIO / "concat.txt"
    concat_txt.write_text("\n".join(lines))
    full_audio = OUT_DIR / "ep04_zanolini_roupao_et_v3_master.mp3"
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
        "-i", str(concat_txt), "-c:a", "libmp3lame", "-b:a", "128k", str(full_audio),
    ], check=True)
    total_dur = sum(durs)
    print(f"V3 Master synced audio: {total_dur:.2f}s across {len(SCENES)} scenes.")

    # Pre-encode all 6 studio keyframes as data URIs for instant zero-I/O Chromium loading
    img_map = {}
    for jpg in sorted(KF_DIR.glob("*.jpg")):
        img_map[jpg.name] = "data:image/jpeg;base64," + base64.b64encode(jpg.read_bytes()).decode("ascii")

    html_path = STUDIO / "scripts" / "_stage_v3_master.html"
    html_path.write_text(STAGE_HTML)
    out_mp4 = OUT_DIR / "ep04_zanolini_roupao_et_v3_master.mp4"
    fps = 24

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 768, "height": 1376})
        page.goto(html_path.as_uri())
        loaded = page.evaluate("(m) => window.loadImages(m)", img_map)
        print(f"Loaded {loaded} HD studio keyframes into Chromium.")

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
        for sc, sdur in zip(SCENES, durs):
            n_frames = max(1, round(sdur * fps))
            for f in range(n_frames):
                local_t = f / fps
                b64 = page.evaluate(
                    "([sc, t, lt, sd]) => window.renderMasterFrame(sc, t, lt, sd)",
                    [sc, global_t, local_t, sdur],
                )
                proc.stdin.write(base64.b64decode(b64))
                global_t += 1.0 / fps
        proc.stdin.close()
        proc.wait()
        if proc.returncode != 0:
            raise RuntimeError("ffmpeg V3 Master failed!")
        browser.close()

    html_path.unlink(missing_ok=True)
    print(f"RENDERED V3 MASTER: {out_mp4} ({total_dur:.2f}s, {out_mp4.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
