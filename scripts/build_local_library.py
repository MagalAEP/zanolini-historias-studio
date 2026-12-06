#!/usr/bin/env python3
"""
Builds the complete self-contained local Zanolini Animation Library:
- Modular SVGs: rosto (base, cabelo com luzes, bigode pivot, completo),
  acessórios (brincos, óculos alien, anel, pin), 6 roupas, 10 expressões, 5 mãos/poses,
  personagens secundários.
- Transparent PNG exports (512x512) ready for CapCut / Premiere / AE / Blender.
- 6 Textured 3D/2.5D vertical 1080x1920 PNG environments.
- Copies original visual references locally into brain/reference_library/imagens_referencia/.
- Generates manifest.json + 100% OFFLINE biblioteca_visual.html.
"""

import base64
import json
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

STUDIO = Path("/home/antigravity/zanolini_studio")
ZANO = STUDIO / "assets" / "zanolini"
SCRATCH = Path(
    "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/"
    "3b18c03a-f4b2-4f28-b372-6a85ead208fd/scratch"
)

DIRS = [
    ZANO / "rosto",
    ZANO / "acessorios",
    ZANO / "roupas",
    ZANO / "expressoes",
    ZANO / "poses_maos",
    ZANO / "png_transparente",
    STUDIO / "assets" / "personagens_secundarios",
    STUDIO / "assets" / "ambientes_3d",
    STUDIO / "brain" / "reference_library" / "imagens_referencia",
]
for d in DIRS:
    d.mkdir(parents=True, exist_ok=True)


def svg_wrap(body: str, vb: str = "0 0 320 320", defs: str = "") -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="320" height="320">\n'
        f"  <defs>{defs}</defs>\n"
        f"{body}\n</svg>\n"
    )


SKIN_DEFS = """
    <radialGradient id="skinShade" cx="42%" cy="38%" r="60%">
      <stop offset="0%" stop-color="#F8D4B7"/>
      <stop offset="74%" stop-color="#F2C4A2"/>
      <stop offset="100%" stop-color="#D19773"/>
    </radialGradient>
    <filter id="neonGlow" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="4" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
"""

FACE_CIRCLE = '<circle cx="160" cy="170" r="88" fill="url(#skinShade)" stroke="#0D0D12" stroke-width="6"/>'
HAIR_LUZES = """
  <g id="cabelo_luzes">
    <path d="M73,160 C68,98 114,68 166,71 C222,74 254,110 248,162 C230,140 208,134 186,143 C172,130 146,132 130,145 C106,136 88,142 73,160 Z" fill="#3A281E" stroke="#0D0D12" stroke-width="6" stroke-linejoin="round"/>
    <path d="M108,90 L132,130 L148,86 L172,132 L196,92 L214,130 C192,82 144,76 108,90 Z" fill="#E6D29B" stroke="#0D0D12" stroke-width="3" stroke-linejoin="round"/>
  </g>"""
MUSTACHE = """
  <g id="bigode_pivot">
    <path d="M126,204 C138,187 154,188 160,196 C166,188 182,187 194,204 C180,209 168,206 160,204 C152,206 140,209 126,204 Z" fill="#221916" stroke="#0D0D12" stroke-width="2.5" stroke-linejoin="round"/>
  </g>"""
BRINCO_ARGOLA = """
  <g id="brinco_argola_prata">
    <circle cx="249" cy="188" r="10" fill="none" stroke="#D8DEE9" stroke-width="5"/>
    <circle cx="249" cy="188" r="10" fill="none" stroke="#0D0D12" stroke-width="1.6"/>
  </g>"""
BRINCO_PONTO = """
  <g id="brinco_ponto_prata">
    <circle cx="248" cy="186" r="6" fill="#E2E8F0" stroke="#0D0D12" stroke-width="2.5"/>
    <circle cx="246" cy="184" r="2" fill="#FFFFFF"/>
  </g>"""
OCULOS_ALIEN = """
  <g id="oculos_alien_neon" filter="url(#neonGlow)">
    <path d="M88,158 L153,167 L155,188 C130,199 96,188 88,158 Z" fill="#0B1F06" stroke="#66E800" stroke-width="5.5"/>
    <path d="M232,158 L167,167 L165,188 C190,199 224,188 232,158 Z" fill="#0B1F06" stroke="#66E800" stroke-width="5.5"/>
    <polyline points="101,173 114,173 120,162 129,182 138,164 145,173" fill="none" stroke="#66E800" stroke-width="3.2" stroke-linecap="round"/>
    <polyline points="175,173 184,164 191,182 200,162 206,173 219,173" fill="none" stroke="#66E800" stroke-width="3.2" stroke-linecap="round"/>
    <line x1="90" y1="158" x2="70" y2="118" stroke="#66E800" stroke-width="5.5" stroke-linecap="round"/>
    <line x1="230" y1="158" x2="250" y2="118" stroke="#66E800" stroke-width="5.5" stroke-linecap="round"/>
    <circle cx="70" cy="116" r="7" fill="#66E800"/>
    <circle cx="250" cy="116" r="7" fill="#66E800"/>
  </g>"""
ANEL_DOURADO = """
  <g id="anel_dourado">
    <ellipse cx="160" cy="175" rx="54" ry="38" fill="none" stroke="#D4AF37" stroke-width="18"/>
    <ellipse cx="160" cy="175" rx="54" ry="38" fill="none" stroke="#0D0D12" stroke-width="5"/>
    <circle cx="160" cy="136" r="22" fill="#F4D03F" stroke="#0D0D12" stroke-width="5"/>
    <circle cx="160" cy="136" r="11" fill="#1E293B" stroke="#0D0D12" stroke-width="3"/>
    <circle cx="156" cy="132" r="4" fill="#FFFFFF"/>
  </g>"""
PIN_ALIEN = """
  <g id="pin_alien_peito">
    <ellipse cx="160" cy="160" rx="52" ry="64" fill="#66E800" stroke="#0D0D12" stroke-width="6"/>
    <ellipse cx="138" cy="155" rx="14" ry="22" transform="rotate(-20 138 155)" fill="#0D0D12"/>
    <ellipse cx="182" cy="155" rx="14" ry="22" transform="rotate(20 182 155)" fill="#0D0D12"/>
    <circle cx="134" cy="148" r="4" fill="#FFFFFF"/>
    <circle cx="178" cy="148" r="4" fill="#FFFFFF"/>
  </g>"""


def build_rosto_and_acessorios():
    # Rosto separado
    (ZANO / "rosto" / "rosto_base.svg").write_text(svg_wrap(FACE_CIRCLE, defs=SKIN_DEFS))
    (ZANO / "rosto" / "cabelo_luzes.svg").write_text(svg_wrap(HAIR_LUZES))
    (ZANO / "rosto" / "bigode_pivot.svg").write_text(svg_wrap(MUSTACHE))
    rosto_full = f"""  {BRINCO_ARGOLA}
  {FACE_CIRCLE}
  {HAIR_LUZES}
  <ellipse cx="130" cy="166" rx="16" ry="18" fill="#FFFFFF" stroke="#0D0D12" stroke-width="4.5"/>
  <ellipse cx="190" cy="166" rx="16" ry="18" fill="#FFFFFF" stroke="#0D0D12" stroke-width="4.5"/>
  <circle cx="133" cy="168" r="7.5" fill="#141215"/><circle cx="193" cy="168" r="7.5" fill="#141215"/>
  <circle cx="136" cy="164" r="3" fill="#FFFFFF"/><circle cx="196" cy="164" r="3" fill="#FFFFFF"/>
  <path d="M111,141 Q130,132 147,143" fill="none" stroke="#221916" stroke-width="6" stroke-linecap="round"/>
  <path d="M173,143 Q190,132 209,141" fill="none" stroke="#221916" stroke-width="6" stroke-linecap="round"/>
  {MUSTACHE}
  <path d="M135,214 Q160,238 185,214 Z" fill="#FFFFFF" stroke="#0D0D12" stroke-width="4.5" stroke-linejoin="round"/>"""
    (ZANO / "rosto" / "rosto_completo.svg").write_text(svg_wrap(rosto_full, defs=SKIN_DEFS))

    # Acessórios
    (ZANO / "acessorios" / "brinco_argola_prata.svg").write_text(svg_wrap(BRINCO_ARGOLA))
    (ZANO / "acessorios" / "brinco_ponto_prata.svg").write_text(svg_wrap(BRINCO_PONTO))
    (ZANO / "acessorios" / "oculos_alien_neon.svg").write_text(svg_wrap(OCULOS_ALIEN, defs=SKIN_DEFS))
    (ZANO / "acessorios" / "anel_dourado.svg").write_text(svg_wrap(ANEL_DOURADO))
    (ZANO / "acessorios" / "pin_alien_peito.svg").write_text(svg_wrap(PIN_ALIEN))


def build_roupas():
    base_path = "M68,300 C68,162 102,110 160,110 C218,110 252,162 252,300 Z"
    outfits = [
        (
            "roupa_01_moletom_amarelo.svg",
            """<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#F7D633"/><stop offset="100%" stop-color="#C49B0B"/></linearGradient>""",
            f"""  <path d="{base_path}" fill="url(#g)" stroke="#0D0D12" stroke-width="6" stroke-linejoin="round"/>
  <path d="M112,120 Q160,156 208,120" fill="none" stroke="#0D0D12" stroke-width="5" stroke-linecap="round"/>
  <line x1="142" y1="138" x2="140" y2="205" stroke="#0D0D12" stroke-width="4.5" stroke-linecap="round"/>
  <line x1="178" y1="138" x2="180" y2="205" stroke="#0D0D12" stroke-width="4.5" stroke-linecap="round"/>
  <ellipse cx="206" cy="186" rx="11" ry="13" fill="#66E800" stroke="#0D0D12" stroke-width="2.5"/>
  <circle cx="202" cy="185" r="2.5" fill="#0D0D12"/><circle cx="210" cy="185" r="2.5" fill="#0D0D12"/>""",
        ),
        (
            "roupa_02_listrada_laranja.svg",
            f"""<clipPath id="cp"><path d="{base_path}"/></clipPath>""",
            f"""  <path d="{base_path}" fill="#F07C19" stroke="#0D0D12" stroke-width="6"/>
  <g clip-path="url(#cp)" fill="#161319">
    <rect x="60" y="135" width="200" height="18"/><rect x="60" y="175" width="200" height="18"/>
    <rect x="60" y="215" width="200" height="18"/><rect x="60" y="255" width="200" height="18"/>
  </g>
  <path d="{base_path}" fill="none" stroke="#0D0D12" stroke-width="6"/>""",
        ),
        (
            "roupa_03_moletom_teal.svg",
            """<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#28A0B0"/><stop offset="100%" stop-color="#145863"/></linearGradient>""",
            f"""  <path d="{base_path}" fill="url(#g)" stroke="#0D0D12" stroke-width="6"/>
  <path d="M114,120 Q160,152 206,120" fill="none" stroke="#0D0D12" stroke-width="5"/>""",
        ),
        (
            "roupa_04_streetwear_marrom.svg",
            """<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#6B4229"/><stop offset="100%" stop-color="#452817"/></linearGradient>""",
            f"""  <path d="{base_path}" fill="url(#g)" stroke="#0D0D12" stroke-width="6"/>
  <!-- Gola polo branca + meio ziper (ref. real Zanolini!) -->
  <path d="M104,118 L155,148 L122,158 Z" fill="#F8FAFC" stroke="#0D0D12" stroke-width="4.5" stroke-linejoin="round"/>
  <path d="M216,118 L165,148 L198,158 Z" fill="#F8FAFC" stroke="#0D0D12" stroke-width="4.5" stroke-linejoin="round"/>
  <line x1="160" y1="146" x2="160" y2="206" stroke="#D8DEE9" stroke-width="5" stroke-linecap="round"/>
  <text x="160" y="264" text-anchor="middle" font-family="Impact, sans-serif" font-size="30" fill="#F4D03F" stroke="#1E3A8A" stroke-width="2">ZANO</text>""",
        ),
        (
            "roupa_05_camiseta_branca_oversized.svg",
            """<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#FFFFFF"/><stop offset="100%" stop-color="#E2E8F0"/></linearGradient>""",
            f"""  <path d="{base_path}" fill="url(#g)" stroke="#0D0D12" stroke-width="6"/>
  <path d="M120,114 Q160,142 200,114" fill="none" stroke="#0D0D12" stroke-width="5"/>
  <text x="160" y="218" text-anchor="middle" font-family="Impact, sans-serif" font-size="26" fill="#0D0D12">-FOCO</text>
  <text x="160" y="248" text-anchor="middle" font-family="Impact, sans-serif" font-size="24" fill="#66E800" stroke="#0D0D12" stroke-width="1.5">+ANSIEDADE</text>""",
        ),
        (
            "roupa_06_camisa_alien_neon.svg",
            f"""<clipPath id="cp"><path d="{base_path}"/></clipPath>""",
            f"""  <path d="{base_path}" fill="#12141B" stroke="#0D0D12" stroke-width="6"/>
  <g clip-path="url(#cp)">
    <ellipse cx="112" cy="186" rx="14" ry="18" fill="#66E800" stroke="#0D0D12" stroke-width="2.5"/>
    <ellipse cx="208" cy="204" rx="14" ry="18" fill="#66E800" stroke="#0D0D12" stroke-width="2.5"/>
    <ellipse cx="148" cy="258" rx="13" ry="17" fill="#66E800" stroke="#0D0D12" stroke-width="2.5"/>
    <ellipse cx="192" cy="148" rx="18" ry="8" fill="#CBD5E1" stroke="#0D0D12" stroke-width="2"/>
    <circle cx="192" cy="145" r="7" fill="#66E800"/>
  </g>
  <path d="{base_path}" fill="none" stroke="#0D0D12" stroke-width="6"/>""",
        ),
    ]
    for fname, d, body in outfits:
        (ZANO / "roupas" / fname).write_text(svg_wrap(body, defs=d))


def build_expressoes():
    expr_defs = [
        ("EXP-01_deadpan.svg", """
  <ellipse cx="130" cy="166" rx="15" ry="16" fill="#FFFFFF" stroke="#0D0D12" stroke-width="4"/>
  <ellipse cx="190" cy="166" rx="15" ry="16" fill="#FFFFFF" stroke="#0D0D12" stroke-width="4"/>
  <circle cx="132" cy="168" r="6" fill="#141215"/><circle cx="192" cy="168" r="6" fill="#141215"/>
  <rect x="112" y="148" width="96" height="17" fill="#F2C4A2"/>
  <line x1="113" y1="165" x2="147" y2="165" stroke="#0D0D12" stroke-width="4.5"/>
  <line x1="173" y1="165" x2="207" y2="165" stroke="#0D0D12" stroke-width="4.5"/>
  <line x1="142" y1="220" x2="178" y2="220" stroke="#0D0D12" stroke-width="5" stroke-linecap="round"/>"""),
        ("EXP-02_timido.svg", """
  <ellipse cx="130" cy="166" rx="15" ry="17" fill="#FFFFFF" stroke="#0D0D12" stroke-width="4"/>
  <ellipse cx="190" cy="166" rx="15" ry="17" fill="#FFFFFF" stroke="#0D0D12" stroke-width="4"/>
  <circle cx="137" cy="167" r="6.5" fill="#141215"/><circle cx="197" cy="167" r="6.5" fill="#141215"/>
  <path d="M114,146 Q130,136 146,142" fill="none" stroke="#221916" stroke-width="5.5" stroke-linecap="round"/>
  <path d="M174,142 Q190,136 206,146" fill="none" stroke="#221916" stroke-width="5.5" stroke-linecap="round"/>
  <path d="M145,222 Q160,217 175,222" fill="none" stroke="#0D0D12" stroke-width="4.5" stroke-linecap="round"/>
  <path d="M224,132 Q232,148 224,154 Q216,148 224,132 Z" fill="#38BDF8" stroke="#0D0D12" stroke-width="2.5"/>"""),
        ("EXP-03_alegre_sorriso.svg", """
  <ellipse cx="130" cy="165" rx="16" ry="18" fill="#FFFFFF" stroke="#0D0D12" stroke-width="4.5"/>
  <ellipse cx="190" cy="165" rx="16" ry="18" fill="#FFFFFF" stroke="#0D0D12" stroke-width="4.5"/>
  <circle cx="133" cy="166" r="7.5" fill="#141215"/><circle cx="193" cy="166" r="7.5" fill="#141215"/>
  <circle cx="136" cy="162" r="3" fill="#FFFFFF"/><circle cx="196" cy="162" r="3" fill="#FFFFFF"/>
  <path d="M112,138 Q130,128 148,139" fill="none" stroke="#221916" stroke-width="6" stroke-linecap="round"/>
  <path d="M172,139 Q190,128 208,138" fill="none" stroke="#221916" stroke-width="6" stroke-linecap="round"/>
  <path d="M134,214 Q160,242 186,214 Z" fill="#FFFFFF" stroke="#0D0D12" stroke-width="4.5"/>"""),
        ("EXP-04_rivalidade.svg", """
  <ellipse cx="130" cy="168" rx="15" ry="14" fill="#FFFFFF" stroke="#0D0D12" stroke-width="4.5"/>
  <ellipse cx="190" cy="168" rx="15" ry="14" fill="#FFFFFF" stroke="#0D0D12" stroke-width="4.5"/>
  <circle cx="132" cy="168" r="6" fill="#141215"/><circle cx="192" cy="168" r="6" fill="#141215"/>
  <line x1="108" y1="142" x2="148" y2="156" stroke="#221916" stroke-width="7" stroke-linecap="round"/>
  <line x1="212" y1="142" x2="172" y2="156" stroke="#221916" stroke-width="7" stroke-linecap="round"/>
  <path d="M144,225 Q160,214 176,225" fill="none" stroke="#0D0D12" stroke-width="5" stroke-linecap="round"/>"""),
        ("EXP-05_furia_8000.svg", """
  <ellipse cx="130" cy="166" rx="17" ry="18" fill="#FFFFFF" stroke="#0D0D12" stroke-width="4.5"/>
  <ellipse cx="190" cy="166" rx="17" ry="18" fill="#FFFFFF" stroke="#0D0D12" stroke-width="4.5"/>
  <circle cx="132" cy="166" r="4" fill="#141215"/><circle cx="188" cy="166" r="4" fill="#141215"/>
  <line x1="104" y1="138" x2="150" y2="154" stroke="#221916" stroke-width="8" stroke-linecap="round"/>
  <line x1="216" y1="138" x2="170" y2="154" stroke="#221916" stroke-width="8" stroke-linecap="round"/>
  <rect x="128" y="210" width="64" height="28" rx="8" fill="#FFFFFF" stroke="#0D0D12" stroke-width="4.5"/>
  <line x1="128" y1="224" x2="192" y2="224" stroke="#0D0D12" stroke-width="2.5"/>
  <line x1="144" y1="210" x2="144" y2="238" stroke="#0D0D12" stroke-width="2.5"/>
  <line x1="160" y1="210" x2="160" y2="238" stroke="#0D0D12" stroke-width="2.5"/>
  <line x1="176" y1="210" x2="176" y2="238" stroke="#0D0D12" stroke-width="2.5"/>
  <polyline points="94,92 122,138 108,144 132,170" fill="none" stroke="#FFFFFF" stroke-width="4.5" stroke-linejoin="round"/>
  <polyline points="226,92 198,138 212,144 188,170" fill="none" stroke="#FFFFFF" stroke-width="4.5" stroke-linejoin="round"/>"""),
        ("EXP-06_dominio_glow.svg", """
  <circle cx="130" cy="166" r="22" fill="#66E800" opacity="0.45" filter="url(#neonGlow)"/>
  <circle cx="190" cy="166" r="22" fill="#66E800" opacity="0.45" filter="url(#neonGlow)"/>
  <circle cx="130" cy="166" r="15" fill="#B4FF66" stroke="#0D0D12" stroke-width="4"/>
  <circle cx="190" cy="166" r="15" fill="#B4FF66" stroke="#0D0D12" stroke-width="4"/>
  <circle cx="130" cy="166" r="6" fill="#FFFFFF"/><circle cx="190" cy="166" r="6" fill="#FFFFFF"/>
  <path d="M138,220 Q160,234 182,220" fill="none" stroke="#0D0D12" stroke-width="5" stroke-linecap="round"/>"""),
        ("EXP-07_jaw_drop_gag.svg", """
  <ellipse cx="130" cy="158" rx="16" ry="13" fill="#FFFFFF" stroke="#0D0D12" stroke-width="4.5"/>
  <ellipse cx="190" cy="158" rx="16" ry="13" fill="#FFFFFF" stroke="#0D0D12" stroke-width="4.5"/>
  <circle cx="130" cy="158" r="4" fill="#141215"/><circle cx="190" cy="158" r="4" fill="#141215"/>
  <rect x="128" y="206" width="64" height="108" rx="22" fill="#180B0E" stroke="#0D0D12" stroke-width="5"/>
  <rect x="132" y="208" width="56" height="14" fill="#FFFFFF"/>
  <rect x="132" y="298" width="56" height="14" fill="#FFFFFF"/>
  <ellipse cx="160" cy="278" rx="18" ry="20" fill="#D94B64"/>"""),
        ("EXP-08_choque_pupila.svg", """
  <circle cx="130" cy="166" r="19" fill="#FFFFFF" stroke="#0D0D12" stroke-width="4.5"/>
  <circle cx="190" cy="166" r="19" fill="#FFFFFF" stroke="#0D0D12" stroke-width="4.5"/>
  <circle cx="130" cy="166" r="3.5" fill="#141215"/><circle cx="190" cy="166" r="3.5" fill="#141215"/>
  <path d="M114,136 Q130,128 146,136" fill="none" stroke="#221916" stroke-width="4.5" stroke-linecap="round"/>
  <path d="M174,136 Q190,128 206,136" fill="none" stroke="#221916" stroke-width="4.5" stroke-linecap="round"/>
  <ellipse cx="160" cy="224" rx="14" ry="17" fill="#7A1C24" stroke="#0D0D12" stroke-width="4.5"/>"""),
        ("EXP-09_ternura.svg", """
  <path d="M116,166 Q130,180 144,166" fill="none" stroke="#0D0D12" stroke-width="5.5" stroke-linecap="round"/>
  <path d="M176,166 Q190,180 204,166" fill="none" stroke="#0D0D12" stroke-width="5.5" stroke-linecap="round"/>
  <ellipse cx="112" cy="186" rx="14" ry="8" fill="#F25CA2" opacity="0.32"/>
  <ellipse cx="208" cy="186" rx="14" ry="8" fill="#F25CA2" opacity="0.32"/>
  <circle cx="160" cy="222" r="9" fill="#7A1C24" stroke="#0D0D12" stroke-width="4"/>"""),
        ("EXP-10_caos_ansioso.svg", """
  <ellipse cx="130" cy="165" rx="18" ry="20" fill="#FFFFFF" stroke="#0D0D12" stroke-width="4.5"/>
  <ellipse cx="190" cy="165" rx="18" ry="20" fill="#FFFFFF" stroke="#0D0D12" stroke-width="4.5"/>
  <circle cx="126" cy="162" r="4" fill="#141215"/><circle cx="195" cy="169" r="4" fill="#141215"/>
  <path d="M108,132 Q128,120 148,136" fill="none" stroke="#221916" stroke-width="6" stroke-linecap="round"/>
  <line x1="172" y1="146" x2="212" y2="140" stroke="#221916" stroke-width="6" stroke-linecap="round"/>
  <rect x="132" y="212" width="56" height="22" rx="10" fill="#FFFFFF" stroke="#0D0D12" stroke-width="4.5"/>
  <line x1="132" y1="223" x2="188" y2="223" stroke="#0D0D12" stroke-width="2.5"/>"""),
    ]
    for fname, overlay in expr_defs:
        full_svg = f"  {BRINCO_ARGOLA}\n  {FACE_CIRCLE}\n  {HAIR_LUZES}\n{overlay}\n  {MUSTACHE}"
        (ZANO / "expressoes" / fname).write_text(svg_wrap(full_svg, defs=SKIN_DEFS))


def build_maos_and_cast():
    poses = [
        ("mao_pilula_idle.svg", '<rect x="122" y="100" width="76" height="120" rx="38" fill="url(#skinShade)" stroke="#0D0D12" stroke-width="6"/>'),
        ("mao_pode_passar.svg", '<path d="M90,190 L130,115 Q145,95 160,112 L168,140 L215,118 Q232,115 232,135 L195,215 Q160,245 105,220 Z" fill="url(#skinShade)" stroke="#0D0D12" stroke-width="6" stroke-linejoin="round"/>'),
        ("mao_mudra_dominio.svg", """
  <rect x="144" y="62" width="26" height="128" rx="13" fill="url(#skinShade)" stroke="#0D0D12" stroke-width="5.5"/>
  <rect x="150" y="68" width="26" height="122" rx="13" transform="rotate(14 163 140)" fill="url(#skinShade)" stroke="#0D0D12" stroke-width="5.5"/>
  <ellipse cx="158" cy="214" rx="44" ry="48" fill="url(#skinShade)" stroke="#0D0D12" stroke-width="6"/>
  <circle cx="192" cy="196" r="16" fill="url(#skinShade)" stroke="#0D0D12" stroke-width="5"/>"""),
        ("mao_joinha.svg", """
  <rect x="142" y="66" width="32" height="92" rx="16" fill="url(#skinShade)" stroke="#0D0D12" stroke-width="6"/>
  <rect x="108" y="140" width="106" height="92" rx="28" fill="url(#skinShade)" stroke="#0D0D12" stroke-width="6"/>
  <line x1="168" y1="168" x2="212" y2="168" stroke="#0D0D12" stroke-width="5"/>
  <line x1="168" y1="198" x2="212" y2="198" stroke="#0D0D12" stroke-width="5"/>"""),
        ("mao_soco_impacto.svg", """
  <rect x="86" y="106" width="148" height="114" rx="34" fill="url(#skinShade)" stroke="#0D0D12" stroke-width="6.5"/>
  <line x1="124" y1="106" x2="124" y2="166" stroke="#0D0D12" stroke-width="5.5"/>
  <line x1="160" y1="106" x2="160" y2="166" stroke="#0D0D12" stroke-width="5.5"/>
  <line x1="196" y1="106" x2="196" y2="166" stroke="#0D0D12" stroke-width="5.5"/>
  <rect x="98" y="164" width="112" height="36" rx="16" fill="url(#skinShade)" stroke="#0D0D12" stroke-width="5.5"/>"""),
    ]
    for fname, body in poses:
        (ZANO / "poses_maos" / fname).write_text(svg_wrap(body, defs=SKIN_DEFS))

    # Personagens secundários reutilizáveis (Pérola, Tonhão, Kragão, Lúcia)
    cast = [
        ("rival_perola.svg", """
  <circle cx="160" cy="175" r="82" fill="#F6C8B0" stroke="#0D0D12" stroke-width="6"/>
  <path d="M78,162 C78,94 242,94 242,162 L222,146 L202,164 L182,144 L160,164 L138,144 L118,164 L98,146 Z" fill="#F25CA2" stroke="#0D0D12" stroke-width="5.5" stroke-linejoin="round"/>
  <ellipse cx="132" cy="116" rx="22" ry="12" fill="#3B1D36" stroke="#0D0D12" stroke-width="4"/>
  <ellipse cx="188" cy="116" rx="22" ry="12" fill="#3B1D36" stroke="#0D0D12" stroke-width="4"/>
  <circle cx="134" cy="174" r="7" fill="#0D0D12"/><circle cx="186" cy="174" r="7" fill="#0D0D12"/>
  <path d="M148,214 Q160,206 172,214" fill="none" stroke="#0D0D12" stroke-width="5" stroke-linecap="round"/>"""),
        ("vilao_kragao.svg", """
  <circle cx="160" cy="168" r="92" fill="#C98C5B" stroke="#0D0D12" stroke-width="6.5"/>
  <line x1="106" y1="126" x2="148" y2="144" stroke="#1E1410" stroke-width="10" stroke-linecap="round"/>
  <line x1="214" y1="126" x2="172" y2="144" stroke="#1E1410" stroke-width="10" stroke-linecap="round"/>
  <circle cx="128" cy="162" r="14" fill="#FFFFFF" stroke="#0D0D12" stroke-width="4.5"/>
  <circle cx="128" cy="162" r="7" fill="#141215"/>
  <rect x="164" y="142" width="66" height="40" rx="8" fill="#D91E1E" fill-opacity="0.86" stroke="#E2E8F0" stroke-width="6"/>
  <text x="171" y="167" font-family="monospace" font-weight="700" font-size="16" fill="#FFFFFF">8.000</text>
  <path d="M114,218 C132,190 188,190 206,218 C186,212 134,212 114,218 Z" fill="#181210"/>"""),
        ("valentao_tonhao.svg", """
  <circle cx="160" cy="176" r="84" fill="#D9A77E" stroke="#0D0D12" stroke-width="6"/>
  <path d="M76,154 C76,94 244,94 244,154 Z" fill="#1A1A1E" stroke="#0D0D12" stroke-width="6"/>
  <line x1="112" y1="160" x2="148" y2="170" stroke="#0D0D12" stroke-width="8" stroke-linecap="round"/>
  <line x1="208" y1="160" x2="172" y2="170" stroke="#0D0D12" stroke-width="8" stroke-linecap="round"/>
  <circle cx="134" cy="182" r="7" fill="#0D0D12"/><circle cx="186" cy="182" r="7" fill="#0D0D12"/>
  <path d="M144,224 Q160,214 176,224" fill="none" stroke="#0D0D12" stroke-width="5" stroke-linecap="round"/>"""),
        ("mae_lucia.svg", """
  <circle cx="96" cy="138" r="28" fill="#7A4B2A" stroke="#0D0D12" stroke-width="5"/>
  <line x1="68" y1="162" x2="122" y2="128" stroke="#F2C811" stroke-width="8" stroke-linecap="round"/>
  <circle cx="160" cy="174" r="82" fill="#F4C7B2" stroke="#0D0D12" stroke-width="6"/>
  <path d="M78,158 C82,92 238,92 242,158 C210,136 110,136 78,158 Z" fill="#7A4B2A" stroke="#0D0D12" stroke-width="5.5"/>
  <path d="M120,174 Q134,186 148,174" fill="none" stroke="#0D0D12" stroke-width="5" stroke-linecap="round"/>
  <path d="M172,174 Q186,186 200,174" fill="none" stroke="#0D0D12" stroke-width="5" stroke-linecap="round"/>
  <circle cx="160" cy="214" r="9" fill="#7A1C24" stroke="#0D0D12" stroke-width="4"/>"""),
    ]
    for fname, body in cast:
        (STUDIO / "assets" / "personagens_secundarios" / fname).write_text(svg_wrap(body))


def export_pngs_and_envs():
    """Render transparent PNGs of key Zanolini SVGs + 6 textured 1080x1920 3D environments."""
    env_html = r"""<!DOCTYPE html><html><body style="margin:0;background:transparent">
<canvas id="bg" width="1080" height="1920"></canvas>
<script>
window.renderBg = function(kind) {
  const c = document.getElementById('bg'), ctx = c.getContext('2d'), w = 1080, h = 1920;
  ctx.clearRect(0,0,w,h);
  if (kind === 'amb_01_dominio_cosmico_3d') {
    const g = ctx.createLinearGradient(0,0,0,h);
    g.addColorStop(0,'#02010A'); g.addColorStop(0.55,'#1E1B3A'); g.addColorStop(1,'#34476E');
    ctx.fillStyle=g; ctx.fillRect(0,0,w,h);
    const mg = ctx.createRadialGradient(w/2,h*0.44,30,w/2,h*0.44,410);
    mg.addColorStop(0,'#FFFCE8'); mg.addColorStop(0.55,'rgba(252,246,216,0.52)'); mg.addColorStop(1,'rgba(252,246,216,0)');
    ctx.fillStyle=mg; ctx.beginPath(); ctx.arc(w/2,h*0.44,410,0,Math.PI*2); ctx.fill();
    ctx.strokeStyle='rgba(102,232,0,0.24)'; ctx.lineWidth=3;
    const hz=h*0.66;
    for(let i=-6;i<=6;i++){ctx.beginPath();ctx.moveTo(w/2+i*54,hz);ctx.lineTo(w/2+i*280,h);ctx.stroke();}
    for(let r=0;r<7;r++){const y=hz+Math.pow(r/6,1.8)*(h-hz);ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(w,y);ctx.stroke();}
  } else if (kind === 'amb_02_arena_sunburst_3d') {
    const g = ctx.createRadialGradient(w/2,h*0.5,50,w/2,h*0.5,h*0.7);
    g.addColorStop(0,'#E39D43'); g.addColorStop(0.55,'#7A461C'); g.addColorStop(1,'#1C0D07');
    ctx.fillStyle=g; ctx.fillRect(0,0,w,h);
    ctx.save(); ctx.translate(w/2,h*0.5);
    for(let i=0;i<18;i++){ctx.rotate(Math.PI/9);ctx.fillStyle='rgba(255,215,120,0.12)';
      ctx.beginPath();ctx.moveTo(0,0);ctx.lineTo(-65,-1300);ctx.lineTo(65,-1300);ctx.closePath();ctx.fill();}
    ctx.restore();
  } else if (kind === 'amb_03_quarto_noturno_neon_3d') {
    const g = ctx.createLinearGradient(0,0,0,h);
    g.addColorStop(0,'#070712'); g.addColorStop(1,'#221938');
    ctx.fillStyle=g; ctx.fillRect(0,0,w,h);
    ctx.fillStyle='rgba(217,75,114,0.28)'; ctx.fillRect(120,310,250,520);
    ctx.fillStyle='rgba(43,179,192,0.28)'; ctx.fillRect(710,360,250,470);
    const lg=ctx.createRadialGradient(w/2,h*0.52,30,w/2,h*0.52,500);
    lg.addColorStop(0,'rgba(253,234,157,0.36)'); lg.addColorStop(1,'rgba(253,234,157,0)');
    ctx.fillStyle=lg; ctx.fillRect(0,0,w,h);
  } else if (kind === 'amb_04_pista_militar_3d') {
    const g=ctx.createLinearGradient(0,0,0,h);
    g.addColorStop(0,'#081326'); g.addColorStop(0.58,'#1D3C68'); g.addColorStop(0.58,'#181C26'); g.addColorStop(1,'#0B0D14');
    ctx.fillStyle=g; ctx.fillRect(0,0,w,h);
    ctx.strokeStyle='rgba(255,230,0,0.52)'; ctx.lineWidth=9; ctx.setLineDash([42,42]);
    ctx.beginPath(); ctx.moveTo(w/2,h*0.58); ctx.lineTo(w/2,h); ctx.stroke(); ctx.setLineDash([]);
  } else if (kind === 'amb_05_deserto_perspectiva_3d') {
    const g=ctx.createLinearGradient(0,0,0,h);
    g.addColorStop(0,'#28619B'); g.addColorStop(0.54,'#EC9E4A'); g.addColorStop(0.54,'#B55B24'); g.addColorStop(1,'#52230B');
    ctx.fillStyle=g; ctx.fillRect(0,0,w,h);
    ctx.fillStyle='rgba(255,238,175,0.6)'; ctx.beginPath(); ctx.arc(w*0.75,h*0.24,140,0,Math.PI*2); ctx.fill();
  } else {
    // Sala / Escola 3D clara
    const g=ctx.createLinearGradient(0,0,0,h);
    g.addColorStop(0,'#ECE3CE'); g.addColorStop(0.68,'#D8CBB0'); g.addColorStop(0.68,'#8C5A3C'); g.addColorStop(1,'#5A3622');
    ctx.fillStyle=g; ctx.fillRect(0,0,w,h);
    ctx.fillStyle='#4C7EB8'; ctx.fillRect(90,460,180,680);
    ctx.fillStyle='#5C9E75'; ctx.fillRect(290,460,180,680);
    ctx.fillStyle='#E5B82E'; ctx.fillRect(490,460,180,680);
  }
  // Film grain + vignette
  ctx.fillStyle='rgba(255,255,255,0.035)';
  for(let i=0;i<1600;i++){ctx.fillRect((i*317)%w,(i*521)%h,3,3);}
  const vg=ctx.createRadialGradient(w/2,h/2,w*0.35,w/2,h/2,h*0.65);
  vg.addColorStop(0,'rgba(0,0,0,0)'); vg.addColorStop(1,'rgba(4,5,10,0.46)');
  ctx.fillStyle=vg; ctx.fillRect(0,0,w,h);
  return c.toDataURL('image/png').split(',')[1];
};
</script></body></html>"""

    tmp_html = STUDIO / "scripts" / "_bg_exporter.html"
    tmp_html.write_text(env_html)

    svg_to_png = [
        ZANO / "rosto" / "rosto_completo.svg",
        ZANO / "rosto" / "rosto_base.svg",
        ZANO / "rosto" / "cabelo_luzes.svg",
        ZANO / "rosto" / "bigode_pivot.svg",
        ZANO / "acessorios" / "brinco_argola_prata.svg",
        ZANO / "acessorios" / "oculos_alien_neon.svg",
        ZANO / "roupas" / "roupa_01_moletom_amarelo.svg",
        ZANO / "roupas" / "roupa_04_streetwear_marrom.svg",
        ZANO / "roupas" / "roupa_05_camiseta_branca_oversized.svg",
        ZANO / "roupas" / "roupa_06_camisa_alien_neon.svg",
        ZANO / "expressoes" / "EXP-01_deadpan.svg",
        ZANO / "expressoes" / "EXP-05_furia_8000.svg",
        ZANO / "expressoes" / "EXP-06_dominio_glow.svg",
        ZANO / "expressoes" / "EXP-07_jaw_drop_gag.svg",
        ZANO / "expressoes" / "EXP-10_caos_ansioso.svg",
        ZANO / "poses_maos" / "mao_mudra_dominio.svg",
        STUDIO / "assets" / "characters" / "zanolini_rig.svg",
    ]

    bg_names = [
        "amb_01_dominio_cosmico_3d",
        "amb_02_arena_sunburst_3d",
        "amb_03_quarto_noturno_neon_3d",
        "amb_04_pista_militar_3d",
        "amb_05_deserto_perspectiva_3d",
        "amb_06_sala_escola_3d",
    ]

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        # 1. Transparent PNGs of modular SVGs
        page = browser.new_page(viewport={"width": 512, "height": 512})
        for sp in svg_to_png:
            svg_text = sp.read_text()
            page.set_content(
                f'<html><body style="margin:0;background:transparent;display:flex;align-items:center;justify-content:center;width:512px;height:512px">'
                f'<div style="width:480px;height:480px">{svg_text.replace("width=\"320\" height=\"320\"", "width=\"480\" height=\"480\"").replace("width=\"320\" height=\"420\"", "width=\"366\" height=\"480\"")}</div></body></html>'
            )
            out_png = ZANO / "png_transparente" / f"{sp.stem}.png"
            page.screenshot(path=str(out_png), omit_background=True)

        # 2. 6 Textured 3D 1080x1920 PNG backgrounds
        bg_page = browser.new_page(viewport={"width": 1080, "height": 1920})
        bg_page.goto(tmp_html.as_uri())
        for bn in bg_names:
            b64 = bg_page.evaluate("(k) => window.renderBg(k)", bn)
            (STUDIO / "assets" / "ambientes_3d" / f"{bn}.png").write_bytes(base64.b64decode(b64))
        browser.close()
    tmp_html.unlink(missing_ok=True)


def copy_local_references():
    ref_dst = STUDIO / "brain" / "reference_library" / "imagens_referencia"
    for src_dir in [SCRATCH / "zanolini", SCRATCH / "thumbs"]:
        if src_dir.exists():
            for fp in src_dir.glob("*.jpg"):
                if "maxresdefault" in fp.name or src_dir.name == "zanolini":
                    shutil.copy2(fp, ref_dst / fp.name)


def build_manifest_and_offline_viewer():
    def rel_list(path: Path):
        return sorted(str(p.relative_to(STUDIO)) for p in path.glob("*") if p.is_file())

    manifest = {
        "library_name": "Zanolini Animation Studio — Biblioteca Local Completa",
        "style": "Personagens 2D contorno preto sobre cenários 3D texturizados (@historiasdertr)",
        "protagonist": "Lucas Zanolini (@Zanolini1 / @zanoliniii)",
        "zanolini": {
            "rosto": rel_list(ZANO / "rosto"),
            "acessorios": rel_list(ZANO / "acessorios"),
            "roupas": rel_list(ZANO / "roupas"),
            "expressoes": rel_list(ZANO / "expressoes"),
            "poses_maos": rel_list(ZANO / "poses_maos"),
            "png_transparente": rel_list(ZANO / "png_transparente"),
        },
        "personagens_secundarios": rel_list(STUDIO / "assets" / "personagens_secundarios"),
        "ambientes_3d": rel_list(STUDIO / "assets" / "ambientes_3d"),
        "motion": rel_list(STUDIO / "motion"),
        "projects": rel_list(STUDIO / "projects"),
        "rendered_videos": sorted(str(p.relative_to(STUDIO)) for p in (STUDIO / "output").glob("*.mp4")),
        "reference_images": rel_list(STUDIO / "brain" / "reference_library" / "imagens_referencia"),
    }
    (STUDIO / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False))

    # Build 100% OFFLINE HTML viewer (zero external CDNs!)
    sections_html = []
    groups = [
        ("Rosto do Zanolini (Base, Cabelo c/ Luzes, Bigode Pivô)", manifest["zanolini"]["rosto"]),
        ("Acessórios (Brincos, Óculos Alien, Anel, Pin)", manifest["zanolini"]["acessorios"]),
        ("Roupas do Zanolini (6 Figurinos)", manifest["zanolini"]["roupas"]),
        ("Expressões Faciais (10 Módulos EXP-01 a EXP-10)", manifest["zanolini"]["expressoes"]),
        ("Mãos & Gestos (5 Poses)", manifest["zanolini"]["poses_maos"]),
        ("Personagens Secundários", manifest["personagens_secundarios"]),
        ("Cenários 3D Texturizados (1080×1920)", manifest["ambientes_3d"]),
    ]
    for title, files in groups:
        cards = []
        for f in files:
            label = Path(f).stem.replace("_", " ")
            cards.append(
                f'<div class="card"><div class="thumb"><img src="{f}" alt="{label}"/></div>'
                f'<div class="lbl">{label}</div><div class="path">{f}</div></div>'
            )
        sections_html.append(f'<section><h2>{title}</h2><div class="grid">{"".join(cards)}</div></section>')

    vel_presets = json.loads((STUDIO / "motion" / "speed_graph_presets.json").read_text())["presets"]
    vel_rows = "".join(
        f"<tr><td><strong>{p['id']} · {p['name']}</strong></td><td>{p['speed_profile']}</td>"
        f"<td><code>{p.get('cubic_bezier', p.get('spring'))}</code></td><td>{', '.join(p['use_cases'])}</td></tr>"
        for p in vel_presets
    )

    offline_html = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>Zanolini Studio — Biblioteca Local 100% Offline</title>
<style>
  :root {{ --bg:#0d0f16; --card:#161a26; --border:#272e42; --fg:#f1f5f9; --muted:#94a3b8; --neon:#66E800; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; padding:24px; background:var(--bg); color:var(--fg); font-family:system-ui,-apple-system,sans-serif; }}
  header {{ display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:16px; border:1px solid var(--border); background:var(--card); padding:16px 20px; border-radius:14px; margin-bottom:24px; }}
  header img {{ height:52px; }}
  h1 {{ margin:0; font-size:20px; }}
  h2 {{ font-size:16px; margin:26px 0 12px; color:var(--neon); border-bottom:1px solid var(--border); padding-bottom:6px; }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(170px,1fr)); gap:12px; }}
  .card {{ background:var(--card); border:1px solid var(--border); border-radius:12px; padding:10px; display:flex; flex-direction:column; gap:6px; }}
  .thumb {{ height:140px; display:flex; align-items:center; justify-content:center; background:repeating-conic-gradient(#1f2433 0% 25%, #181c28 0% 50%) 50%/16px 16px; border-radius:8px; overflow:hidden; }}
  .thumb img {{ max-width:94%; max-height:94%; object-fit:contain; }}
  .lbl {{ font-size:12px; font-weight:700; text-transform:capitalize; }}
  .path {{ font-size:10px; font-family:monospace; color:var(--muted); word-break:break-all; }}
  table {{ width:100%; border-collapse:collapse; background:var(--card); border:1px solid var(--border); border-radius:10px; overflow:hidden; font-size:12px; }}
  th, td {{ text-align:left; padding:10px; border-bottom:1px solid var(--border); }}
  th {{ color:var(--neon); }}
  code {{ background:#0b0d14; padding:2px 6px; border-radius:4px; color:#fde047; }}
</style>
</head>
<body>
<header>
  <div style="display:flex;align-items:center;gap:14px">
    <img src="assets/logo_zanolini_studio.svg" alt="Zanolini Studio"/>
    <div>
      <h1>Biblioteca Local 100% Offline — Protagonista Lucas Zanolini</h1>
      <div style="font-size:12px;color:var(--muted)">Personagens 2D (contorno preto) sobre Cenários 3D Texturizados · Assets SVG + PNG Transparente + Speed Graph</div>
    </div>
  </div>
  <div style="font-size:12px;font-family:monospace;color:var(--neon)">/home/antigravity/zanolini_studio/</div>
</header>
{"".join(sections_html)}
<section>
  <h2>Gráficos de Velocidade (Speed Graph — motion/speed_graph_presets.json)</h2>
  <table><thead><tr><th>Preset</th><th>Perfil de Velocidade</th><th>Curva / Parâmetros</th><th>Uso</th></tr></thead><tbody>{vel_rows}</tbody></table>
</section>
</body>
</html>"""
    (STUDIO / "biblioteca_visual.html").write_text(offline_html)


def main():
    build_rosto_and_acessorios()
    build_roupas()
    build_expressoes()
    build_maos_and_cast()
    export_pngs_and_envs()
    copy_local_references()
    build_manifest_and_offline_viewer()
    print("LOCAL LIBRARY BUILT SUCCESSFULLY!")


if __name__ == "__main__":
    main()
