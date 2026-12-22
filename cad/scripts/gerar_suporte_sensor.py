# -*- coding: utf-8 -*-
"""
Gera o suporte do sensor VL53L0X no topo do tubo (FreeCAD).

Reconstrucao a partir do STL original (cad/levitador/stl/suporte_sensor.stl):

  - copo externo O 55,1 (r 27,55), altura 59,8;
  - bore inferior r 25,15 (z 0..20): encaixe do tubo de acrilico O 50;
  - degrau para bore r 21,5 (z 20..34,2): passagem de luz/aria;
  - janelas na parede (z 23,5..32,5): 6 vãos, deixando 6 nervuras radiais
    de +-13,4 graus em 0/60/.../300;
  - piso solido (z 34,2..39,2) com:
      * furo central O 8 (atravessa);
      * 2 furos escalonados em (-2,1; +-9,95): hexagono R 3,464 (z 34,2..
        36,69, rebaixo por baixo) + circulo r 1,7 (z 36,69..39,2);
      * fenda 2,4 x 14,5 (x -7,35..-4,95) de z 35,8 ao topo;
  - abertura em U (z 38,3..56,8): duas caixas removidas do copo:
      A: x <= 10,3 com |y| <= 16,3 (morsa frontal, alcanca o eixo);
      B: x <= -22,23 (remove tambem o segmento esquerdo do anel);
    no piso (38,3..39,2) isso deixa o "C" solido visto no STL;
  - parede superior (z 39,2..56,8): anel r 25,15..27,55 recortado pela
    abertura em U;
  - topo (z 56,8..59,8): anel com 3 rebaixos internos ate r 26,35
    (z 56,8..58,8) e ate r 25,7 (z 58,8..59,8) nos setores -5..20,
    112..137, 227..257 graus, mais uma fenda de 8 mm (x +-4) que
    atravessa a parede em +y do fundo ao topo.

Uso (headless):
    freecadcmd.exe gerar_suporte_sensor.py
"""

import os
import math

import FreeCAD
import Part

V = FreeCAD.Vector

# ----------------------------- Parametros (mm) -----------------------------
P = {
    "r_out": 27.55,
    "h": 59.8,
    "r_bore_inf": 25.15,   # encaixe do tubo O50
    "z_encaixe": 20.0,     # fim do bore grande / comece o degrau
    "r_bore_sup": 21.5,    # passagem de luz
    "z_piso": 34.2,        # face inferior do piso
    "z_piso_top": 39.2,    # face superior do piso
    "z_groove": 38.3,      # inicio da abertura em U (tambem no piso)
    # janelas da parede
    "z_jan_bot": 23.5,
    "z_jan_top": 32.5,
    "nervura_meia": 13.4,  # graus, meia-largura da nervura radial
    "abj_z0": 20.0,        # abjetas internas do bore (reforco)
    "abj_z1": 22.0,
    "abj_ang": [45.0, 135.0, 225.0, 315.0],
    "abj_r0": 8.0,
    "abj_larg": 3.5,
    # abertura em U
    "x_corte": -22.23,   # caixa B: remove tudo com x <= -22,23
    "gro_x1": 10.3,      # caixa A: morsa x <= 10,3
    "gro_y": 16.3,       # caixa A: |y| <= 16,3
    # topo
    "z_topo": 56.8,
    "z_reb2": 58.8,      # degrau dos rebaixos (fundos -> rasos)
    "r_reb_topo": 26.35,
    "r_reb_raso": 25.7,
    "setores_reb": [(-5.0, 25.0), (112.0, 25.0), (227.0, 30.0)],  # (inicio, amplitude)
    "slot_meia": 4.0,    # meia-largura da fenda do topo (x +-4)
    # furos do piso
    "r_furo_centro": 4.0,
    "hex_R": 3.464,               # hexagono "ponta para cima"
    "hex_pos": (-2.1, 9.95),     # y = +-9,95
    "z_hex_top": 36.69,
    "r_furo_peq": 1.7,
    "fenda_piso": (-7.35, -4.95, -7.25, 7.25),  # x0,x1,y0,y1
    "z_fenda_piso": 35.8,
}


def setor(r, h, a0, da, z0):
    """Setor cilindrico (pie) de raio r, angulo inicial a0 e amplitude da."""
    c = Part.makeCylinder(r, h, V(0, 0, z0), V(0, 0, 1), da)
    c.rotate(V(0, 0, 0), V(0, 0, 1), a0)
    return c


def hex_wire(cx, cy, R, z):
    pts = []
    for a in range(6):
        th = math.radians(90 + 60 * a)  # ponta para +y
        pts.append(V(cx + R * math.cos(th), cy + R * math.sin(th), z))
    pts.append(pts[0])
    return Part.Face(Part.makePolygon(pts))


def suporte(p):
    r_out, h = p["r_out"], p["h"]
    shape = Part.makeCylinder(r_out, h)

    # bores
    shape = shape.cut(Part.makeCylinder(p["r_bore_inf"], p["z_encaixe"]))
    shape = shape.cut(Part.makeCylinder(p["r_bore_sup"],
                                        p["z_piso"] - p["z_encaixe"],
                                        V(0, 0, p["z_encaixe"])))
    # cavidade do sensor (do piso ao topo): anel externo + piso remain
    shape = shape.cut(Part.makeCylinder(p["r_bore_inf"],
                                        h - p["z_piso_top"],
                                        V(0, 0, p["z_piso_top"])))

    # 4 abjetas radiais dentro do bore (reforcos, z 20..22)
    for a in p["abj_ang"]:
        abj = Part.makeBox(p["r_bore_sup"] - p["abj_r0"] + 1.0,
                           p["abj_larg"], p["abj_z1"] - p["abj_z0"],
                           V(p["abj_r0"], -p["abj_larg"] / 2, p["abj_z0"]))
        abj.rotate(V(0, 0, 0), V(0, 0, 1), a)
        shape = shape.fuse(abj)

    # janelas: 6 setores cortando a parede entre as nervuras
    h_jan = p["z_jan_top"] - p["z_jan_bot"]
    meia_jan = 30.0 - p["nervura_meia"]  # amplitude de cada vaO (30 - 11)
    for k in range(6):
        a0 = 30.0 + 60.0 * k - meia_jan
        shape = shape.cut(setor(r_out + 2, h_jan, a0, 2 * meia_jan,
                                p["z_jan_bot"]))

    # abertura em U (z_groove..z_topo): caixa A (morsa) + caixa B (lado -x)
    h_u = p["z_topo"] - p["z_groove"]
    caja_a = Part.makeBox(p["gro_x1"] + 40, 2 * p["gro_y"], h_u,
                          V(-40, -p["gro_y"], p["z_groove"]))
    shape = shape.cut(caja_a)
    caja_b = Part.makeBox(40 + p["x_corte"], 80, h_u,
                          V(-40, -40, p["z_groove"]))
    shape = shape.cut(caja_b)

    # topo: rebaixos fundos (56,8..58,8) e rasos (58,8..59,8) + fenda
    h_topo = h - p["z_topo"]
    for a0, da in p["setores_reb"]:
        shape = shape.cut(setor(p["r_reb_topo"],
                                p["z_reb2"] - p["z_topo"], a0, da, p["z_topo"]))
        shape = shape.cut(setor(p["r_reb_raso"],
                                h - p["z_reb2"] + 0.5, a0, da, p["z_reb2"]))
    # fenda de 8 mm atravessando a parede em +y (x -4..4)
    shape = shape.cut(Part.makeBox(2 * p["slot_meia"], 40, h_topo + 0.5,
                                   V(-p["slot_meia"], 10, p["z_topo"])))

    # furos do piso
    shape = shape.cut(Part.makeCylinder(p["r_furo_centro"],
                                        p["z_piso_top"] - p["z_piso"] + 1,
                                        V(0, 0, p["z_piso"] - 0.5)))
    for s in (1, -1):
        cy = s * p["hex_pos"][1]
        cara = hex_wire(p["hex_pos"][0], cy, p["hex_R"], p["z_piso"] - 0.5)
        shape = shape.cut(cara.extrude(V(0, 0, p["z_hex_top"] - p["z_piso"] + 0.5)))
        shape = shape.cut(Part.makeCylinder(p["r_furo_peq"],
                                            p["z_piso_top"] - p["z_hex_top"] + 1,
                                            V(p["hex_pos"][0], cy, p["z_hex_top"])))
    x0, x1, y0, y1 = p["fenda_piso"]
    shape = shape.cut(Part.makeBox(x1 - x0, y1 - y0,
                                   p["z_piso_top"] - p["z_fenda_piso"] + 1,
                                   V(x0, y0, p["z_fenda_piso"])))

    return shape.removeSplitter()


def build(salvar_como):
    doc = FreeCAD.newDocument("suporte_sensor")
    obj = doc.addObject("Part::Feature", "suporte_sensor")
    obj.Shape = suporte(P)
    doc.recompute()
    bb = obj.Shape.BoundBox
    print("suporte X[%.2f, %.2f] Y[%.2f, %.2f] Z[%.2f, %.2f] vol=%.1f mm3"
          % (bb.XMin, bb.XMax, bb.YMin, bb.YMax, bb.ZMin, bb.ZMax,
             obj.Shape.Volume))
    doc.saveAs(salvar_como)
    print("salvo:", salvar_como)
    return doc


stl_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       os.pardir, "levitador", "stl")
stl_dir = os.path.normpath(stl_dir)
doc = build(os.path.join(stl_dir, "suporte_sensor.FCStd"))

import Mesh
import MeshPart
mesh = Mesh.Mesh(MeshPart.meshFromShape(Shape=doc.Objects[0].Shape,
                                        LinearDeflection=0.05,
                                        AngularDeflection=0.3))
mesh.write(os.path.join(r"C:\Projetos", "suporte_check.stl"))
print("stl: C:\\Projetos\\suporte_check.stl")

FreeCAD.closeDocument(doc.Name)