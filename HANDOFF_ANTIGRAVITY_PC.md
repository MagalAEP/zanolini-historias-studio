# Migração Completa para o Antigravity no seu PC (`zanolini_studio`)

Este arquivo contém **todo o contexto deste chat** e o passo a passo para você transferir a biblioteca completa (`/home/antigravity/zanolini_studio/`) + skill global para o **Antigravity rodando localmente no seu computador**.

---

## Como Passar Tudo para o Antigravity do seu PC

### Opção 1 — Via GitHub (1 Comando no PowerShell do PC)
Repositório privado criado em: `https://github.com/MagalAEP/zanolini-historias-studio`

No PowerShell do Windows, rode:
```powershell
git clone https://github.com/MagalAEP/zanolini-historias-studio.git "$env:USERPROFILE\Desktop\zanolini\zanolini_studio"
```
Depois abra `Desktop\zanolini\zanolini_studio` no Antigravity do seu PC!

### Opção 2 — Via Pacote `.zip` Local
O pacote completo já está compactado em:
```text
/home/antigravity/zanolini_studio_completo.zip
```
Basta baixar esse `.zip`, extrair no seu PC (ex.: `C:\Projetos\zanolini_studio\`) e abrir essa pasta no Antigravity do seu computador.

---

## Prompt Pronto para Colar no Antigravity do PC (Continuar Exatamente de Onde Paramos)

Depois de abrir a pasta `zanolini_studio/` no Antigravity do seu PC, cole este prompt:

```text
Leia primeiro `brain/PROJECT_BRAIN.md`, `manifest.json` e `SKILL.md` nesta pasta local.
Este é o nosso estúdio de animação vertical (9:16) no estilo FIEL ao canal @historiasdertr (referências originais em `brain/reference_library/imagens_referencia/`):
- Personagens 2D geométricos com cabeça circular, sem nariz, contorno preto limpo (#0D0D12), olhos de ponto escuro com brilho branco nas cenas calmas (e olhos brancos/brilhantes só em choque/fúria/clímax), corpo inteiro com braços/pernas em planos abertos e close-up com bokeh no fundo em cenas dramáticas. SEM caixas HUD genéricas no topo.
- Protagonista SEMPRE moldado no influenciador Lucas Zanolini: cabelo castanho arredondado abraçando a cabeça com mechas loiras naturais (sem triângulos artificiais), bigode escuro marcante (#221916), brinco prata na orelha esquerda (#D8DEE9), Roupão de ET preto com gola xale verde-neon (#66E800) e estampa de ETs/OVNIs, e óculos alien verde-neon nos clímax.
- Cenários 2.5D/3D ilustrados ricos com móveis, profundidade, film grain, vinheta e rim light integrando o personagem 2D ao cenário.
- Animações controladas por Gráfico de Velocidade (`motion/speed_graph_presets.json` e `scripts/render_zanolini_et_v2.py`).
- Salve `SKILL.md` como skill global `zanolini-historias-studio` aqui no meu PC e aguarde minha próxima instrução de episódio ou refinamento.
```

---

## Requisitos no PC para Rodar os Renders `.mp4` Localmente
```bash
pip install playwright edge-tts pillow
playwright install chromium
# Tenha o ffmpeg instalado no PATH (Windows: winget install Gyan.FFmpeg | Mac: brew install ffmpeg)
python scripts/render_zanolini_et_v2.py
```
