# 03 — Biblioteca de Expressões & Movimento das Expressões

A expressividade do estilo `@historiasdertr` concentra **80% da atuação no rosto** (já que o corpo é simples e sem pescoço). Abaixo estão os módulos faciais observados nos frames reais e sua mecânica de animação.

## 1. Catálogo de Expressões (Aplicadas ao Rig Zanolini)

| ID | Expressão | Olhos | Sobrancelhas | Boca (+ Bigode Zanolini) | Extras / FX | Referência |
|---|---|---|---|---|---|---|
| **EXP-01** | **Deadpan / Desligado** | Semicerrados (pálpebra reta cortando metade superior), pupilas pequenas fixas | Retas, relaxadas, levemente baixas | Traço horizontal curto e reto; bigode neutro | Vapor de comida / silêncio | V2 Capa (Caio) |
| **EXP-02** | **Tímido / "Pode Passar"** | Redondos médios, pupilas levemente desviadas para o lado | Arqueadas para cima no centro (preocupação leve) | Sorriso pequeno ou traço curvo inseguro | Gota de suor azul opcional | V1 Frame #2 |
| **EXP-03** | **Alegre / Empolgado** | Ovais grandes bem abertos com ponto de brilho branco destacado | Altas e arqueadas | Sorriso branco largo (marca Zanolini); bigode sobe nas pontas | Brilhos/estrelas ou confete | V1 Frame #1 / V3 Frame #1 |
| **EXP-04** | **Desdém / Rivalidade** | Olhos franzidos, foco direto na câmera | Grossas em V fechado (`\ /`) | Arco pequeno invertido (carranca) | Sombra superior no rosto | V1 Capa (Pérola/Tonhão) |
| **EXP-05** | **Fúria / Poder Crescente** | Esclera branca totalmente aberta, pupila **encolhida** (tensão máxima) | Muito grossas, ângulo agressivo >35° | Boca gigante aberta com **grade de dentes cerrados**; bigode eriçado | Raios brancos, aura vermelha/verde, tremor | V2 Frame #3 (Caio 6.000) |
| **EXP-06** | **Modo Domínio / Despertar** | **Orbes luminosos** (ciano `#4DC3FF` ou verde Zanolini `#66E800`) com flare branco central | Finas/brilhantes inclinadas em foco frio | Oculta pelas mãos (mudra) ou sorriso confiante sombreado | Glow radial cobrindo rosto + contra-luz | V1 Capa (Copião) |
| **EXP-07** | **Gag Surto / Grito Extremo** | Olhos arregalados espremidos no topo da cabeça | Sumindo no cabelo/topo | **Mandíbula alongada esticando até a base da tela**, dentes cima/baixo, língua esticada, fios de saliva | Fundo preto total, tela dividida | V1 Frame #3 ("É MEEEU") |
| **EXP-08** | **Choque / Desespero** | Círculos brancos perfeitos grandes, pupilas minúsculas pontuais | Altas, finas e trêmulas | Boca em "O" escuro/vermelho-escuro aberto | Dessaturação / opacidade caindo (fantasma) | V3 Frame #2 (Enzo velho) |
| **EXP-09** | **Ternura / Melancolia** | Fechados em arcos suaves para baixo (`u u`) | Curtas e inclinadas suavemente | Pequeno "o" oval (sussurro) ou micro-sorriso sereno | Blush rosa suave nas bochechas + luz quente | V3 Capa (Lúcia e bebê) |
| **EXP-10** | **Caos Ansioso (Assinatura Zanolini)** | Muito arregalados, pupilas alternando rápido | Uma alta, outra baixa (assimetria cômica) | Sorriso nervoso largo com dentes cerrados; bigode vibrando | Linhas de tremor/ansiedade ao redor da cabeça | Identidade `-foco +ansiedade` |

---

## 2. Mecânica de Movimento das Expressões (Rig & Transições)

O estilo não usa morph 3D contínuo: trabalha com **troca rápida de estados (snappy swaps)** combinada com deformação 2D leve.

| Movimento Facial | Mecânica de Animação | Ritmo / Timing `[validar em vídeo]` | Uso Dramático |
|---|---|---|---|
| **Snap de Expressão (Pop)** | Troca instantânea (1–2 frames) do conjunto olhos+boca com leve *overshoot* de escala na cabeça (`100% → 108% → 100%`) | `3–5 frames` (em 24/30fps) | Punchlines cômicas, cortes de reação |
| **Piscar Rápido (Blink)** | Olho aberto → traço horizontal fechado (2f) → olho aberto; no deadpan, pálpebra cai devagar | `3–4 frames` | Quebra de silêncio constrangedor |
| **Encolhimento de Pupila (Dread)** | Pupila reduz de `100%` para `35%` em 2–3 frames enquanto esclera expande | `4–6 frames` + micro-tremor `±2px` | Choque (Enzo descobrindo o nome; Kragão vendo >8.000) |
| **Escalada de Fúria (Power-Up)** | Transição em degraus: Deadpan → sobrancelha baixa → sombra nos olhos → olho abre brilhando → boca vira grade de dentes + tremor contínuo | Progressão em 4 batidas sincronizadas ao contador (`1000 → 8000`) | Clímax V2 (Pão de Queijo) e V1 |
| **Stretch de Mandíbula (Gag Smear)** | Boca normal estica verticalmente `400–600%` em 2 frames com smear de movimento, vibrando em loop de 2 frames no pico | `2f subida + loop 2f tremor` | Grito simultâneo `"É MEEEU"` (V1 Frame #3) |
| **Lip-Sync Econômico** | 3–4 formas fixas de boca (fechada, meia-aberta, O, aberta larga) alternando no ritmo das sílabas tônicas; o **bigode do Zanolini** acompanha subindo/descendo 2–4px como pivô secundário | `2–4 frames` por sílaba | Diálogos rápidos e narração |
| **Glow Ocular (Ativação)** | Íris normal → flash branco (1f) → orbe radial colorido com *lens flare* horizontal crescendo | `6–8 frames` | Expansão de Domínio / Modo Zanolini Alien |
| **Fade / Transparência Emocional** | Redução gradual de opacidade do personagem inteiro (`100% → 30%`) mantendo traço suave | Contínuo `1–2s` | Personagens sumindo sem nome (V3) |
