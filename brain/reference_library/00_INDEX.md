# Biblioteca de Produção Visual — Estilo `@historiasdertr` × Protagonista Zanolini

> **Nota técnica sobre a coleta:** O YouTube bloqueou a reprodução contínua dos 3 players no navegador integrado (*"Video unavailable"* sem login) e via download (*"Sign in to confirm you're not a bot"*). Esta biblioteca foi construída a partir de **12 frames reais extraídos dos 3 Shorts** (3 capas HD 9:16 + 9 frames internos de início/meio/fim), **transcrições completas oficiais dos 3 episódios** e **referências visuais reais do Lucas Zanolini**. Itens dependentes de reprodução contínua (curvas exatas de easing em FPS) estão sinalizados como `[validar em vídeo]`.

## Vídeos Analisados (`@historiasdertr` — *Nesse Mundo*)

| ID | Código | Episódio | Duração | Tema Central |
|---|---|---|---|---|
| **V1** | `ZLIJv3V_1bo` | *Nesse Mundo #57* — Expansão de Domínio | `2:43` | Discussões resolvidas com Expansão de Domínio; última fatia de pizza |
| **V2** | `VXTq8vbmT3Q` | *Nesse Mundo #52* — Nível Zero vs 8.000 | `2:21` | Medidor de poder (0 a 8.000); Dia do Pão de Queijo vs vilão Kragão |
| **V3** | `eN6VCSo8V7g` | *Nesse Mundo #2* — O Nome que Ninguém Quis | `1:55` | Tempo de vida ligado a falarem seu nome; reviravolta do nome "Ninguém" |

## DNA Visual do Estilo (Observado nos 12 Frames Reais)
- **Formato:** Vertical `9:16` (`1080×1920`), composição centralizada com zona segura para legendas no terço médio-inferior.
- **Estilo Gráfico:** 2D vetorial geométrico estilo *storytime animation* + gags de anime (*Jujutsu Kaisen*, *Dragon Ball*, *One Piece*).
- **Traço:** Contorno preto/grafite uniforme e espesso (`#0D0D12`, ~3–5px em 1080p), cantos arredondados.
- **Anatomia Base:** Cabeça circular/oval perfeita (~45–50% da altura total em plano médio), **sem nariz** (exceto sombras/bigode), sem pescoço visível (cabeça acoplada diretamente à gola), tronco em domo/trapézio arredondado, braços tubulares/palito grosso e mãos em "luva/pílula" (mãos detalhadas só em close de gestos icônicos).
- **Sombreamento:** Flat fill + gradiente radial suave interno + *rim light* (luz de recorte) dramática em cenas emocionais/clímax.
- **Tipografia:** Caixa alta condensada pesada (estilo Impact/Anton), preenchimento branco (`#FFFFFF`), amarelo (`#FFE600`) ou vermelho (`#FF1E1E`) com stroke preto espesso.

## Estrutura da Biblioteca
1. [01_PROTAGONISTA_ZANOLINI.md](file:///home/antigravity/biblioteca_zanolini/01_PROTAGONISTA_ZANOLINI.md) — Rig e adaptação completa do protagonista para Lucas Zanolini.
2. [02_PERSONAGENS.md](file:///home/antigravity/biblioteca_zanolini/02_PERSONAGENS.md) — Elenco completo dos 3 Shorts (arquétipos, roupas, silhuetas, cores).
3. [03_EXPRESSOES_E_MOVIMENTO_FACIAL.md](file:///home/antigravity/biblioteca_zanolini/03_EXPRESSOES_E_MOVIMENTO_FACIAL.md) — Biblioteca de expressões e mecânica de movimento facial.
4. [04_MOVIMENTOS_E_CAMERA.md](file:///home/antigravity/biblioteca_zanolini/04_MOVIMENTOS_E_CAMERA.md) — Poses, gestos, movimentos de câmera, cortes, VFX e HUD.
5. [05_CORES_E_ILUMINACAO.md](file:///home/antigravity/biblioteca_zanolini/05_CORES_E_ILUMINACAO.md) — Paletas HEX medidas dos frames + esquemas de luz.
6. [06_AMBIENTES_E_CENOGRAFIA.md](file:///home/antigravity/biblioteca_zanolini/06_AMBIENTES_E_CENOGRAFIA.md) — Cenários, props, camadas e easter eggs.
7. [07_DECUPAGEM_CENAS_3_VIDEOS.md](file:///home/antigravity/biblioteca_zanolini/07_DECUPAGEM_CENAS_3_VIDEOS.md) — Decupagem cronológica dos 3 episódios adaptada para o Zanolini.
8. [biblioteca_completa.json](file:///home/antigravity/biblioteca_zanolini/biblioteca_completa.json) — Banco estruturado em JSON para pipelines/automação.
