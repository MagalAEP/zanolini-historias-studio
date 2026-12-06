# Gráficos de Movimento Profissional — Zanolini Studio

Guia rápido das curvas de animação implementadas em [motion_engine.js](file:///home/antigravity/zanolini_studio/motion/motion_engine.js) e visualizáveis ao vivo na aba **2. Gráficos de Movimento** de [biblioteca_visual.html](file:///home/antigravity/zanolini_studio/biblioteca_visual.html).

| Curva | Fórmula / Preset CSS | Quando Usar | Por que funciona |
|---|---|---|---|
| **Snappy Pop** | `cubic-bezier(0.34, 1.56, 0.64, 1)` (`easeOutBack`) | Entradas de personagem 2D, badges `+1`/`8.000`, troca de expressão | Gera *overshoot* elástico (`108% → 100%`) dando vida de desenho animado |
| **Camera Punch-In** | `cubic-bezier(0.16, 1, 0.3, 1)` (`easeOutExpo`) | Cortes dinâmicos de `1.0s–1.5s`, zoom de reação, entrada de títulos | Arrancada explosiva nos primeiros 15% + desaceleração sedosa |
| **Slow Push-In** | `cubic-bezier(0.76, 0, 0.24, 1)` (`easeInOutQuart`) | Cenas emocionais (V3 Lúcia/Enzo), revelações de plot twist | Evita paradas bruscas; foco hipnótico no rosto |
| **Impact Bounce** | `easeOutBounce` (4 quiques) | Martelo do juiz, queda de objetos, balança de valores | Comunica peso físico imediato |
| **Spring Follow-Through** | `spring(stiffness=180, damping=14)` | **Bigode** e **franja loira** do Zanolini + óculos alien | Movimento secundário com atraso de 1–2 frames |

## Regras Obrigatórias
1. **Zero Linear:** Nunca usar `linear` em posições, zooms ou rotações de personagem.
2. **Squash & Stretch:** Sempre conservar volume (`scaleX * scaleY = 1`).
3. **Camera Shake:** Usar decaimento exponencial (`exp(-4.5t)`) — pico nos primeiros `0.15s`, assentando antes do próximo corte.
4. **Impact Frame:** Inserir `1–2 frames` em alto contraste preto/branco no pico de golpes ou explosões.
