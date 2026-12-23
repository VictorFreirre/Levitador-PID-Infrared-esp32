# -*- coding: utf-8 -*-
"""
Gera o diagrama de Ligacao (wiring diagram) do levitador em SVG.

Saida: docs/wiring_diagram.svg  (fonte do diagrama)
Conversao para PDF/PNG (fora deste script, via Edge headless):
    msedge --headless --print-to-pdf=wiring_diagram.pdf wiring_diagram.svg
    msedge --headless --screenshot=wiring_diagram.png --window-size=1500,880 wiring_diagram.svg

Pinos conforme firmware/levitador_uso_ble/levitador_uso_ble.ino:
    PIN_PWM=10 (blower, 25 kHz), PIN_SDA=8, PIN_SCL=9 (I2C do VL53L0X).
"""
import math
import os

# ----------------------------------------------------------------------------
# Geometria / layout
# ----------------------------------------------------------------------------
W, H = 1500, 880

# Paleta
C_RED    = "#D32F2F"   # +12 V
C_BLACK  = "#212121"   # GND
C_BLUE   = "#1976D2"   # PWM
C_ORANGE = "#F57C00"   # 3V3
C_GREEN  = "#2E7D32"   # SDA
C_PURPLE = "#6A1B9A"   # SCL
C_YELLOW = "#F9A825"   # tach (unused)
C_BOX_F  = "#FFFFFF"
C_BOX_S  = "#37474F"
C_TXT    = "#263238"
C_SUB    = "#546E7A"
C_PIN    = "#37474F"
C_BG     = "#FFFFFF"
C_LEG_F  = "#F5F7F8"

svg = []
def add(s): svg.append(s)

def esc(t):
    return (t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))

# ----------------------------------------------------------------------------
# Helpers
# ----------------------------------------------------------------------------
def box(x, y, w, h, title, sub=None, fill=C_BOX_F):
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" '
        f'fill="{fill}" stroke="{C_BOX_S}" stroke-width="2.5"/>')
    cx = x + w / 2
    if sub:
        add(f'<text x="{cx}" y="{y+30}" text-anchor="middle" '
            f'font-size="19" font-weight="700" fill="{C_TXT}">{esc(title)}</text>')
        add(f'<text x="{cx}" y="{y+52}" text-anchor="middle" '
            f'font-size="13.5" fill="{C_SUB}">{esc(sub)}</text>')
        # linha separadora
        add(f'<line x1="{x+12}" y1="{y+62}" x2="{x+w-12}" y2="{y+62}" '
            f'stroke="{C_BOX_S}" stroke-width="1" opacity="0.25"/>')
    else:
        add(f'<text x="{cx}" y="{y+30}" text-anchor="middle" '
            f'font-size="19" font-weight="700" fill="{C_TXT}">{esc(title)}</text>')

def pin(x, y, label=None, anchor="middle", dx=0, dy=0, color=C_PIN):
    add(f'<circle cx="{x}" cy="{y}" r="4.5" fill="{C_BG}" stroke="{color}" stroke-width="2"/>')
    if label:
        add(f'<text x="{x+dx}" y="{y+dy}" text-anchor="{anchor}" '
            f'font-size="12.5" fill="{C_SUB}">{esc(label)}</text>')

def ortho_path(pts, r=12):
    """Caminho ortogonal com cantos arredondados (Bezier quadratico)."""
    if len(pts) == 2:
        return f"M {pts[0][0]},{pts[0][1]} L {pts[1][0]},{pts[1][1]}"
    d = f"M {pts[0][0]},{pts[0][1]}"
    for i in range(1, len(pts) - 1):
        x0, y0 = pts[i-1]; x1, y1 = pts[i]; x2, y2 = pts[i+1]
        d1 = math.hypot(x1-x0, y1-y0)
        d2 = math.hypot(x2-x1, y2-y1)
        if d1 == 0 or d2 == 0:
            continue
        rr = min(r, d1/2, d2/2)
        ax = x1 - (x1-x0)/d1*rr; ay = y1 - (y1-y0)/d1*rr
        bx = x1 + (x2-x1)/d2*rr; by = y1 + (y2-y1)/d2*rr
        d += f" L {ax:.2f},{ay:.2f} Q {x1},{y1} {bx:.2f},{by:.2f}"
    d += f" L {pts[-1][0]},{pts[-1][1]}"
    return d

def wire(pts, color, width=3.5, dash=None, label=None, lx=None, ly=None,
         anchor="middle", lcolor=None):
    d = ortho_path(pts)
    da = f' stroke-dasharray="{dash}"' if dash else ""
    add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" '
        f'stroke-linecap="round"{da}/>')
    if label:
        lc = lcolor or color
        add(f'<text x="{lx}" y="{ly}" text-anchor="{anchor}" '
            f'font-size="13" font-weight="600" fill="{lc}">{esc(label)}</text>')

def gnd_symbol(x, y, scale=1.0):
    """Simbolo de terra (3 barras horizontais decrescentes)."""
    s = scale
    add(f'<line x1="{x}" y1="{y}" x2="{x}" y2="{y+8*s}" stroke="{C_BLACK}" stroke-width="3"/>')
    for i, wdt in enumerate([22, 14, 6]):
        yy = y + 8*s + i*7*s
        add(f'<line x1="{x-wdt*s/2}" y1="{yy}" x2="{x+wdt*s/2}" y2="{yy}" '
            f'stroke="{C_BLACK}" stroke-width="3"/>')

def wrap(text, maxchars):
    """Quebra de linha simples por numero de caracteres (aprox.)."""
    words = text.split()
    lines, cur = [], ""
    for w_ in words:
        if cur and len(cur) + 1 + len(w_) > maxchars:
            lines.append(cur); cur = w_
        else:
            cur = (cur + " " + w_).strip()
    if cur: lines.append(cur)
    return lines

# ----------------------------------------------------------------------------
# Cabecalho
# ----------------------------------------------------------------------------
add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
    f'viewBox="0 0 {W} {H}" font-family="Segoe UI, Arial, Helvetica, sans-serif">')
add(f'<rect x="0" y="0" width="{W}" height="{H}" fill="{C_BG}"/>')
add(f'<rect x="14" y="14" width="{W-28}" height="{H-28}" fill="none" '
    f'stroke="{C_BOX_S}" stroke-width="2" rx="6"/>')

add(f'<text x="40" y="58" font-size="30" font-weight="800" fill="{C_TXT}">'
    f'Air Levitator — Wiring Diagram</text>')
add(f'<text x="40" y="86" font-size="15" fill="{C_SUB}">'
    f'ESP32-C3 · VL53L0X time-of-flight sensor (I²C) · 12 V PWM blower · '
    f'Electronic Instrumentation — UFPR</text>')

# ----------------------------------------------------------------------------
# Blocos
# ----------------------------------------------------------------------------
# --- Blower (topo esquerda) ---
BX, BY, BW, BH = 330, 130, 230, 170
box(BX, BY, BW, BH, "Delta Blower", "BFB1012EH · 12 V · 4-wire (PWM)")
# terminais na borda inferior (y = BY+BH = 300); fios saem para baixo,
# entao os rotulos de pino vao PARA DENTRO da caixa (acima do terminal).
by_bot = BY + BH
pin(375, by_bot, "+12 V", "middle", 0, -12, C_RED)
pin(432, by_bot, "GND", "middle", 0, -12, C_BLACK)
pin(489, by_bot, "PWM", "middle", 0, -12, C_BLUE)
pin(540, by_bot, "tach", "middle", 0, -12, C_YELLOW)

# --- Fonte 12 V (baixo esquerda) ---
PX, PY, PW, PH = 70, 520, 180, 130
box(PX, PY, PW, PH, "12 V / 5 A", "Power supply (P4 plug)")
pin(135, PY, "+12 V", "end", -12, -6, C_RED)   # rotulo a esquerda do fio
pin(160, PY+PH, "GND", "middle", 0, -14, C_BLACK)  # rotulo dentro da caixa

# --- ESP32-C3 (centro) ---
EX, EY, EW, EH = 640, 320, 250, 250
box(EX, EY, EW, EH, "ESP32-C3", "Dev Module")
add(f'<text x="{EX+EW/2}" y="{EY+EH-30}" text-anchor="middle" font-size="12.5" '
    f'fill="{C_SUB}">Powered &amp; programmed via USB</text>')
# pinos (ordem de cima p/ baixo = ordem dos pinos do VL53L0X, sem cruzamentos)
pin(640, 410)                     # GPIO10 PWM (borda esquerda)
pin(890, 410)                     # GPIO8 SDA (borda direita)
pin(890, 465)                     # GPIO9 SCL
pin(890, 520)                     # 3V3
pin(700, EY+EH)                   # GND (borda inferior)
pin(652, 410, "GPIO10", "start", 8, 4, C_BLUE)
pin(878, 410, "GPIO8", "end", -8, 4, C_GREEN)
pin(878, 465, "GPIO9", "end", -8, 4, C_PURPLE)
pin(878, 520, "3V3", "end", -8, 4, C_ORANGE)
add(f'<text x="690" y="596" text-anchor="end" font-size="12.5" '
    f'fill="{C_SUB}">GND</text>')   # abaixo da caixa, a esq. do fio

# --- VL53L0X (topo direita) ---
# Pinos na mesma ordem de cima p/ baixo que os do ESP32 (SDA, SCL, VIN)
# para o cabeamento nao cruzar. Caixa mais alta p/ rotulos nao colidirem
# com o subtitulo.
VX, VY, VW, VH = 960, 140, 210, 200
box(VX, VY, VW, VH, "VL53L0X", "ToF distance sensor (I²C)")
pin(960, 225)                     # SDA (borda esquerda)
pin(960, 270)                     # SCL
pin(960, 315)                     # VIN
pin(1010, VY+VH)                  # GND (borda inferior)
pin(972, 225, "SDA", "start", 8, 4, C_GREEN)
pin(972, 270, "SCL", "start", 8, 4, C_PURPLE)
pin(972, 315, "VIN", "start", 8, 4, C_ORANGE)
add(f'<text x="998" y="364" text-anchor="end" font-size="12.5" '
    f'fill="{C_SUB}">GND</text>')   # fora da caixa, a esq. do fio

# ----------------------------------------------------------------------------
# Aterramento (rail inferior)
# ----------------------------------------------------------------------------
RAIL_Y = 780
add(f'<line x1="130" y1="{RAIL_Y}" x2="1120" y2="{RAIL_Y}" '
    f'stroke="{C_BLACK}" stroke-width="4" stroke-linecap="round"/>')
gnd_symbol(620, RAIL_Y)
add(f'<text x="620" y="{RAIL_Y+52}" text-anchor="middle" font-size="13" '
    f'font-weight="600" fill="{C_BLACK}">Common ground (GND)</text>')

# ----------------------------------------------------------------------------
# Fios
# ----------------------------------------------------------------------------
# Vermelho +12 V: fonte (+12V topo) -> blower (red, borda inf)
wire([(135, 520), (135, 470), (375, 470), (375, 300)], C_RED,
     label="+12 V", lx=250, ly=462, anchor="middle", lcolor=C_RED)

# Preto GND do blower: desce reto ate o rail
wire([(432, 300), (432, RAIL_Y)], C_BLACK,
     label="GND", lx=444, ly=560, anchor="start", lcolor=C_BLACK)

# Azul PWM: blower PWM (borda inf) -> ESP32 GPIO10 (borda esq.)
wire([(489, 300), (489, 410), (640, 410)], C_BLUE,
     label="PWM · GPIO10 · 25 kHz", lx=566, ly=436, anchor="middle", lcolor=C_BLUE)

# I2C e 3V3: cada fio usa um canal vertical proprio (x=905/920/935) e os
# pinos estao na mesma ordem nos dois lados -> sem cruzamentos.
# (os rotulos ja estao nas caixas e na legenda; nada no meio dos fios)
wire([(890, 410), (905, 410), (905, 225), (960, 225)], C_GREEN)   # SDA  <- GPIO8
wire([(890, 465), (920, 465), (920, 270), (960, 270)], C_PURPLE)  # SCL  <- GPIO9
wire([(890, 520), (935, 520), (935, 315), (960, 315)], C_ORANGE)  # VIN  <- 3V3

# Amarelo tach (unused): pende com circulo aberto
wire([(540, 300), (540, 345)], C_YELLOW, width=3, dash="6,5")
add(f'<circle cx="540" cy="352" r="5" fill="none" stroke="{C_YELLOW}" stroke-width="2.5"/>')
add(f'<text x="548" y="376" text-anchor="middle" font-size="12" fill="{C_SUB}">'
    f'unused — insulate</text>')

# GND drops ate o rail
wire([(160, 650), (160, RAIL_Y)], C_BLACK, width=3)     # fonte
wire([(700, 570), (700, RAIL_Y)], C_BLACK, width=3)     # ESP32
wire([(1010, 340), (1010, RAIL_Y)], C_BLACK, width=3)   # VL53L0X

# ----------------------------------------------------------------------------
# Legenda (coluna direita)
# ----------------------------------------------------------------------------
LX, LY, LW = 1200, 130, 270
add(f'<rect x="{LX}" y="{LY}" width="{LW}" height="310" rx="10" '
    f'fill="{C_LEG_F}" stroke="{C_BOX_S}" stroke-width="1.5"/>')
add(f'<text x="{LX+16}" y="{LY+30}" font-size="17" font-weight="700" '
    f'fill="{C_TXT}">Legend</text>')
legend = [
    (C_RED,    "+12 V — blower power"),
    (C_BLACK,  "GND — common (all boards)"),
    (C_BLUE,   "PWM — GPIO10 (25 kHz)"),
    (C_ORANGE, "3.3 V — sensor power"),
    (C_GREEN,  "I²C SDA — GPIO8"),
    (C_PURPLE, "I²C SCL — GPIO9"),
    (C_YELLOW, "Tachometer — unused"),
]
lyy = LY + 58
for color, txt in legend:
    dash = ' stroke-dasharray="6,5"' if color == C_YELLOW else ""
    add(f'<line x1="{LX+16}" y1="{lyy}" x2="{LX+52}" y2="{lyy}" '
        f'stroke="{color}" stroke-width="4" stroke-linecap="round"{dash}/>')
    add(f'<text x="{LX+62}" y="{lyy+4}" font-size="13" fill="{C_TXT}">{esc(txt)}</text>')
    lyy += 36

# ----------------------------------------------------------------------------
# Notas (coluna direita, abaixo da legenda)
# ----------------------------------------------------------------------------
NY = LY + 330
add(f'<rect x="{LX}" y="{NY}" width="{LW}" height="330" rx="10" '
    f'fill="{C_LEG_F}" stroke="{C_BOX_S}" stroke-width="1.5"/>')
add(f'<text x="{LX+16}" y="{NY+30}" font-size="17" font-weight="700" '
    f'fill="{C_TXT}">Notes</text>')
notes = [
    "Common ground: join the 12 V supply GND to the ESP32-C3 GND — the PWM "
    "signal needs a shared reference.",
    "The VL53L0X runs at 3.3 V, so its I²C pull-ups go to 3.3 V — safe for the "
    "ESP32-C3 (not 5 V tolerant).",
    "PWM (25 kHz, 10-bit) is driven directly from GPIO10 (PWM_INVERTIDO = 0).",
    "The ESP32-C3 is powered and programmed over USB.",
    "Blower tach wire (yellow) is unused — insulate it.",
]
nyy = NY + 56
for note in notes:
    lines = wrap(note, 40)
    # marcador
    add(f'<circle cx="{LX+20}" cy="{nyy-4}" r="2.5" fill="{C_SUB}"/>')
    for ln in lines:
        add(f'<text x="{LX+30}" y="{nyy}" font-size="12.5" fill="{C_TXT}">{esc(ln)}</text>')
        nyy += 17
    nyy += 8

add('</svg>')

# ----------------------------------------------------------------------------
# Escrever arquivo
# ----------------------------------------------------------------------------
out_dir = os.path.dirname(os.path.abspath(__file__))
out_path = os.path.join(out_dir, "wiring_diagram.svg")
with open(out_path, "w", encoding="utf-8") as f:
    f.write("\n".join(svg))
print("SVG escrito em:", out_path)