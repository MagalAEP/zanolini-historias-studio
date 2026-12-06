---
name: zanolini-historias-studio
description: Cria roteiros, planos de cena, assets e vídeos animados verticais (9:16) no estilo fiel ao canal @historiasdertr (personagens 2D geométricos com contorno preto limpo sobre cenários 2.5D/3D ilustrados e texturizados) com o protagonista sempre moldado no influenciador Lucas Zanolini.
---

# Zanolini Histórias Studio — Skill Global (V2 Fiel ao `@historiasdertr`)

## 1. Referência Raiz Obrigatória
Sempre ler `brain/PROJECT_BRAIN.md`, `manifest.json` e conferir as imagens reais em `brain/reference_library/imagens_referencia/` antes de gerar qualquer cena.

## 2. Regras Visuais Fiel ao `@historiasdertr`
- **Sem caixas HUD genéricas no topo:** O topo do frame é limpo; números de vida/poder flutuam livres acima da cabeça (`182.500`, `+1`, bolinha vermelha `1`, `∞`).
- **Personagens 2D limpos:** Cabeça circular sem nariz, contorno preto limpo (`#0D0D12`), sombra radial suave + leve blush nas bochechas, **olhos de ponto escuro com brilho branco** nas cenas normais (olhos brancos grandes ou brilhantes apenas em choque, fúria ou clímax).
- **Cabelo orgânico:** Forma arredondada abraçando a cabeça (nunca triângulos artificiais soltos). No **Zanolini**, luzes loiras (`#E4CF96`/`#F2E2B6`) pintadas suavemente dentro da silhueta do cabelo castanho (`#4A3121`).
- **Corpo e Enquadramento Variado:** Alternar plano aberto com **corpo inteiro (braços e pernas)**, plano médio (dois personagens interagindo) e **close-up dramático com fundo desfocado (*bokeh/blur*)**.
- **Cenários 2.5D/3D Ricos:** Ambientes reais ilustrados (móveis, cama, abajur, pôsteres, armários escolares com piso em perspectiva, estádio com holofotes/torcida, porta sob chuva com reflexo na poça) + *film grain*, vinheta e *rim light*.
- **Legendas:** Curtas (`2–4 palavras`), centralizadas no meio-inferior, fonte condensada com contorno preto.

## 3. Identidade Fixa do Lucas Zanolini
- Cabelo castanho com franja orgânica e luzes loiras, bigode escuro marcante (`#241914`), brinco de argola prata na orelha esquerda (`#D8DEE9`), **Roupão de ET preto** com gola xale verde-neon (`#66E800`) e estampa de ETs/OVNIs, e óculos alien verde-neon nos clímax.

## 4. Motion Graphics por Velocidade (Speed Graph)
Usar `motion/speed_graph_presets.json` (`VEL-01` Whip Entry, `VEL-02` Snap Pop Overshoot, `VEL-03` Anticipation Strike + `2f` impact frame, `VEL-04` Bell Curve Smooth, `VEL-05` Impact Brake + Camera Shake, `VEL-06` Follow-Through no bigode/cabelo/brinco).
