# Zanolini Animation Studio — Biblioteca Local Completa

Pasta local autocontida (`/home/antigravity/zanolini_studio/`) com **todos os assets separados peça por peça** do protagonista **Lucas Zanolini** no estilo validado `@historiasdertr` (personagens 2D com contorno preto `#0D0D12` sobre cenários 3D texturizados), pronta para uso offline.

## Mapa da Pasta Local

- **[biblioteca_visual.html](file:///home/antigravity/zanolini_studio/biblioteca_visual.html)** — Visualizador local **100% offline** (sem CDN externo) de todas as peças, roupas, brincos, expressões, mãos, cenários 3D e presets de velocidade.
- **[manifest.json](file:///home/antigravity/zanolini_studio/manifest.json)** — Índice mestre JSON com o caminho relativo de cada arquivo local.
- **[brain/PROJECT_BRAIN.md](file:///home/antigravity/zanolini_studio/brain/PROJECT_BRAIN.md)** — Cérebro do projeto + referências originais preservadas em `brain/reference_library/`.
- **`assets/zanolini/`** — Protagonista modular peça por peça:
  - `rosto/` — `rosto_base.svg`, `cabelo_luzes.svg`, `bigode_pivot.svg`, `rosto_completo.svg`
  - `acessorios/` — `brinco_argola_prata.svg`, `brinco_ponto_prata.svg`, `oculos_alien_neon.svg`, `anel_dourado.svg`, `pin_alien_peito.svg`
  - `roupas/` — 6 figurinos (`moletom_amarelo`, `listrada_laranja`, `moletom_teal`, `streetwear_marrom`, `camiseta_branca_oversized`, `camisa_alien_neon`)
  - `expressoes/` — 10 módulos (`EXP-01` a `EXP-10`)
  - `poses_maos/` — 5 gestos (`idle`, `pode_passar`, `mudra_dominio`, `joinha`, `soco_impacto`)
  - `png_transparente/` — 17 PNGs `512×512` com fundo transparente prontos para CapCut, Premiere, After Effects e Blender
- **`assets/personagens_secundarios/`** — `rival_perola.svg`, `valentao_tonhao.svg`, `vilao_kragao.svg`, `mae_lucia.svg`
- **`assets/ambientes_3d/`** — 6 cenários 3D texturizados `1080×1920` em PNG prontos
- **`motion/`** — [motion_engine.js](file:///home/antigravity/zanolini_studio/motion/motion_engine.js), [speed_graph_presets.json](file:///home/antigravity/zanolini_studio/motion/speed_graph_presets.json) e [MOTION_CURVES.md](file:///home/antigravity/zanolini_studio/motion/MOTION_CURVES.md)
- **`scripts/`** — [build_local_library.py](file:///home/antigravity/zanolini_studio/scripts/build_local_library.py) (regera toda a biblioteca) e [render_short.py](file:///home/antigravity/zanolini_studio/scripts/render_short.py) (renderiza `.mp4` com voz PT-BR)
- **`projects/` & `output/`** — 3 roteiros originais JSON + 3 Shorts `.mp4` já renderizados.
