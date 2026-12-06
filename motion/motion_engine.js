/**
 * Zanolini Studio — Professional Motion Graphics Easing & Animation Engine
 * Curvas de movimento profissionais para 2D-over-3D storytime shorts (30/60fps).
 */

export const EASINGS = {
  // Entrada elástica / pop de personagens e HUD (overshoot controlado)
  easeOutBack: (t, s = 1.70158) => 1 + (s + 1) * Math.pow(t - 1, 3) + s * Math.pow(t - 1, 2),

  // Arrancada explosiva + pouso ultra-suave (zooms, slides de câmera, títulos)
  easeOutExpo: (t) => (t === 1 ? 1 : 1 - Math.pow(2, -10 * t)),

  // Transição cinematográfica fluida (slow push-in dramático, pans emocionais)
  easeInOutQuart: (t) => (t < 0.5 ? 8 * t * t * t * t : 1 - Math.pow(-2 * t + 2, 4) / 2),

  // Antecipação antes de salto/soco (recua antes de disparar)
  easeInBack: (t, s = 1.70158) => (s + 1) * t * t * t - s * t * t,

  // Queda pesada / batida de objeto (mesa, prato, martelo)
  easeOutBounce: (t) => {
    const n1 = 7.5625, d1 = 2.75;
    if (t < 1 / d1) return n1 * t * t;
    if (t < 2 / d1) return n1 * (t -= 1.5 / d1) * t + 0.75;
    if (t < 2.5 / d1) return n1 * (t -= 2.25 / d1) * t + 0.9375;
    return n1 * (t -= 2.625 / d1) * t + 0.984375;
  },

  // Física de mola amortecida (follow-through de bigode, cabelo, óculos alien)
  spring: (t, stiffness = 180, damping = 14) => {
    const omega = Math.sqrt(stiffness);
    const zeta = damping / (2 * omega);
    if (zeta < 1) {
      const wd = omega * Math.sqrt(1 - zeta * zeta);
      return 1 - Math.exp(-zeta * omega * t) * (Math.cos(wd * t) + (zeta * omega / wd) * Math.sin(wd * t));
    }
    return 1 - Math.exp(-omega * t) * (1 + omega * t);
  },
};

export const CUBIC_BEZIER_PRESETS = {
  snappyPop: "cubic-bezier(0.34, 1.56, 0.64, 1)",
  cameraPunch: "cubic-bezier(0.16, 1, 0.3, 1)",
  dramaticPush: "cubic-bezier(0.76, 0, 0.24, 1)",
  anticipationStrike: "cubic-bezier(0.68, -0.55, 0.27, 1.55)",
  captionEntrance: "cubic-bezier(0.22, 1, 0.36, 1)",
};

/**
 * Squash & Stretch com conservação de volume (scaleX * scaleY = 1)
 */
export function squashStretch(amount) {
  const sy = Math.max(0.5, 1 + amount);
  const sx = 1 / sy;
  return { sx, sy };
}

/**
 * Camera shake com decaimento exponencial (para power-up, impacto e explosões)
 */
export function cameraShake(t, duration, intensity = 16, freq = 42) {
  if (t < 0 || t > duration) return { x: 0, y: 0, rot: 0 };
  const decay = Math.exp(-4.5 * (t / duration));
  return {
    x: Math.sin(t * freq * 1.3) * intensity * decay,
    y: Math.cos(t * freq * 1.7) * intensity * decay,
    rot: Math.sin(t * freq * 0.9) * (intensity * 0.12) * decay,
  };
}

/**
 * Secondary motion para o bigode e cabelo do Zanolini (delay de fase em fala/idle)
 */
export function mustacheFollowThrough(t, speaking = true) {
  if (!speaking) return { dy: 0, rot: 0 };
  const beat = Math.sin(t * 22);
  return {
    dy: beat * 2.5,
    rot: Math.cos(t * 11) * 2.2,
  };
}

/**
 * Parallax 2.5D/3D em 3 camadas (fundo 0.2x, plano médio 0.55x, personagem 2D 1.0x)
 */
export function parallaxOffsets(camX, camY) {
  return {
    bgFar: { x: camX * 0.2, y: camY * 0.2 },
    mid3D: { x: camX * 0.55, y: camY * 0.55 },
    fg2D: { x: camX * 1.0, y: camY * 1.0 },
  };
}
