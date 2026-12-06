# CÉREBRO DO PROJETO — Zanolini Animation Studio (Estilo `@historiasdertr`)

> **REGRA RAIZ INVIOLÁVEL:** Sempre consultar esta pasta (`/home/antigravity/zanolini_studio/`) e a biblioteca raiz (`brain/reference_library/`) ANTES de criar qualquer cena, asset ou vídeo. Nunca gerar estilos genéricos ou 3D clichê.

## 1. Regra de Ouro Visual (2D sobre 3D Texturizado)
- **Personagens:** Sempre **2D vetorial geométrico** com contorno preto uniforme e espesso (`#0D0D12`, `4px` em 1080p), cabeça circular sem nariz e sem pescoço, tronco em domo arredondado, olhos expressivos e mãos em pílula (dedos detalhados apenas em close de gestos icônicos).
- **Cenários:** **3D / 2.5D com perspectiva real, profundidade em 3 camadas (parallax), iluminação volumétrica e TEXTURAS ricas** (grão fino de filme `3–5%`, textura de concreto/madeira/papel nos planos de fundo, vinheta cinematográfica, neblina atmosférica e *rim light* nos personagens 2D para integrá-los ao espaço 3D).
- **Proibições:**
  - NUNCA renderizar os personagens em 3D plástico/Pixar genérico.
  - NUNCA usar fundos chapados sem textura ou profundidade.
  - NUNCA usar easing linear (`linear`) em movimentos de câmera ou corpo.

## 2. Identidade Fixa do Protagonista (Lucas Zanolini)
Independente do tema (futebol, agricultura, história real, cotidiano, caos), o protagonista mantém 100% dos marcadores:
1. Cabeça circular 2D, pele `#F2C4A2` (sombra `#D9A17E`), stroke `#0D0D12`.
2. Cabelo curto castanho escuro nas laterais (`#3A281E`) + franja/topete texturizado com **luzes loiras (`#E6D29B`)**.
3. **Bigode escuro marcante (`#221916`)** atuando como pivô secundário nas falas e expressões.
4. **Brinco prata pequeno** na orelha esquerda (`#D8DEE9`).
5. **Óculos Alien Verde-Neon (`#66E800`)** + aura verde-neon reservados para viradas, clímax e modo hype (`-foco +ansiedade`).

## 3. Regra de Motion Graphics (Movimento Profissional)
Todo movimento deve usar `motion/motion_engine.js`:
- **Entradas de personagem/HUD:** `easeOutBack` (`cubic-bezier(0.34, 1.56, 0.64, 1)`) com *anticipation* (2f) e *overshoot* (`106–110%`).
- **Cortes e Punch-in de câmera:** `easeOutExpo` (`cubic-bezier(0.16, 1, 0.3, 1)`) — arrancada explosiva + desaceleração sedosa.
- **Clímax / Impacto:** `1–2 frames` de *impact frame* (preto/branco alto contraste) + *camera shake* com decaimento exponencial.
- **Squash & Stretch:** Conservação de volume (`scaleX * scaleY ≈ 1`), ex.: `1.12 × 0.89` na compressão, `0.90 × 1.11` no esticamento.
- **Follow-through facial:** Bigode e franja atrasam `1–2 frames` em relação ao movimento da cabeça; pupilas encolhem antes da mandíbula abrir em cenas de choque.

## 4. Fórmula de Roteiro & Retenção (Shorts 9:16)
- **Duração alvo:** `50s–65s` (~145–170 palavras faladas em ritmo dinâmico).
- **Ritmo de cena:** Troca visual a cada **`1.0s` a `1.5s`** (regra de retenção para Shorts dinâmicos).
- **Arco narrativo obrigatório:**
  1. `0–4s` **Hook absurdo** (fato real chocante ou regra impossível).
  2. `4–12s` **Âncora concreta** (ano, lugar, hora, personagem/Zanolini na situação).
  3. `12–42s` **Escalada do caos** (cada corte aumenta o absurdo; micro-gags e easter eggs no fundo).
  4. `42–55s` **Clímax visual** (power-up, blackout, split-screen ou revelação).
  5. `55–62s` **Virada seca / Punchline final** (retorno imediato ao deadpan + loop mental).
- **Originalidade:** NUNCA copiar histórias existentes de outros canais; usar fatos reais absurdos ou roteiros 100% autorais.

## 5. Referência Raiz (Evitar Degradação por Geração Recursiva)
Sempre reler `brain/reference_library/05_CORES_E_ILUMINACAO.md` e os frames originais do `@historiasdertr` (`ZLIJv3V_1bo`, `VXTq8vbmT3Q`, `eN6VCSo8V7g`) antes de gerar novos episódios — nunca se basear apenas no último vídeo gerado.
