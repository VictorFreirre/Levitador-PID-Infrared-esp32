# -*- coding: utf-8 -*-
"""
Gera o bocal adaptador (FreeCAD).

Reconstrucao a partir do STL original (cad/levitador/stl/bocal.stl):
adaptador da saida retangular do blower para o tubo de acrilico Ø50 mm.

  - flange    : placa quadrada 112 x 112 x 4 mm, com furo retangular
                central 57,5 x 32,2 mm (passagem do ar) e 4 furos Ø3,4
                nos cantos (±50, ±50) para os parafusos do blower;
  - funil     : hull (loft regido) do retangulo 62,3 x 37,0 (z=4) para o
                circulo Ø54 (z=49) por fora; por dentro, do retangulo
                57,5 x 32,2 (z=4) para o circulo Ø50,4 (z=49). As secoes
                intermediarias sao retangulos arredondados (soma de
                Minkowski retangulo + circulo), o que o loft regido
                reproduz exatamente;
  - soquete   : tubo retilineo Ø54 ext. / Ø50,4 int. de z=49 a z=69,
                onde o tubo de acrilico Ø50 encaixa (folga 0,4 mm).

Uso (headless):
    freecadcmd.exe gerar_bocal.py
"""

import math
import os

import FreeCAD
import Part

V = FreeCAD.Vector

# ----------------------------- Parametros (mm) -----------------------------
P = {
    "fl_lado": 112.0,       # flange quadrado
    "fl_esp": 4.0,          # espessura do flange
    "furo_l": 57.5,         # furo retangular central (eixo X)
    "furo_a": 32.2,         # furo retangular central (eixo Y)
    "d_furo_canto": 3.4,    # furos dos parafusos do blower
    "pos_canto": 50.0,      # distancia do furo ao centro (X e Y)
    "loft_ext_x": 62.3,     # funil por fora: retangulo na base (X)
    "loft_ext_y": 37.0,     # funil por fora: retangulo na base (Y)
    "d_tubo_ext": 54.0,     # soquete: diametro externo
    "d_tubo_int": 50.4,     # soquete: diametro interno (recebe o tubo Ø50)
    "z_funil": 49.0,        # altura em que o funil termina / soquete comeca
    "h_total": 69.0,        # altura total
}


def rr_wire(a, b, r, z):
    """Retangulo arredondado centrado na origem, no plano z: meias-dimensoes
    a, b e raio de canto r (4 retas + 4 arcos, topologia fixa)."""
    e = []
    e.append(Part.makeLine(V(-(a - r), b, z), V(a - r, b, z)))
    e.append(Part.makeCircle(r, V(a - r, b - r, z), V(0, 0, 1), 0, 90))
    e.append(Part.makeLine(V(a, b - r, z), V(a, -(b - r), z)))
    e.append(Part.makeCircle(r, V(a - r, -(b - r), z), V(0, 0, 1), 270, 360))
    e.append(Part.makeLine(V(a - r, -b, z), V(-(a - r), -b, z)))
    e.append(Part.makeCircle(r, V(-(a - r), -(b - r), z), V(0, 0, 1), 180, 270))
    e.append(Part.makeLine(V(-a, -(b - r), z), V(-a, b - r, z)))
    e.append(Part.makeCircle(r, V(-(a - r), b - r, z), V(0, 0, 1), 90, 180))
    return Part.Wire(Part.__sortEdges__(e))


def hull_ret_para_circulo(a0, b0, r_circ, z0, z1, t_fim=0.995):
    """Loft regido do retangulo (meias-dimensoes a0 x b0) em z0 para o
    circulo de raio r_circ em z1. A secao a altura t e o retangulo
    arredondado com meias-dimensoes e raio lineares em t (exato para o
    hull). Retorna (solid_loft, z_topo) — o topo em t_fim fica logo abaixo
    de z1; quem chama funde um cilindro ate z1."""
    ts = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.94, 0.97,
          0.99, t_fim]
    secs = []
    for t in ts:
        a = a0 + t * (r_circ - a0)
        b = b0 + t * (r_circ - b0)
        r = t * r_circ
        if r < 0.002:
            r = 0.002
        r = min(r, min(a, b) - 0.002)
        secs.append(rr_wire(a, b, r, z0 + t * (z1 - z0)))
    solid = Part.makeLoft(secs, True, True)
    z_topo = z0 + t_fim * (z1 - z0)
    return solid, z_topo


def bocal(p):
    hx = p["furo_l"] / 2.0
    hy = p["furo_a"] / 2.0
    r_ext = p["d_tubo_ext"] / 2.0
    r_int = p["d_tubo_int"] / 2.0

    # ---- corpo externo ----
    flange = Part.makeBox(p["fl_lado"], p["fl_lado"], p["fl_esp"],
                          V(-p["fl_lado"] / 2, -p["fl_lado"] / 2, 0))
    loft_ext, z_topo = hull_ret_para_circulo(
        p["loft_ext_x"] / 2.0, p["loft_ext_y"] / 2.0, r_ext,
        p["fl_esp"], p["z_funil"])
    tubo = Part.makeCylinder(r_ext, p["h_total"] - z_topo,
                             V(0, 0, z_topo), V(0, 0, 1))
    externo = flange.fuse(loft_ext).fuse(tubo)

    # ---- ferramenta de corte (interior) ----
    furo_flange = Part.makeBox(p["furo_l"], p["furo_a"], p["fl_esp"] + 2,
                               V(-hx, -hy, -1))
    loft_int, z_topo_int = hull_ret_para_circulo(hx, hy, r_int,
                                                 p["fl_esp"], p["z_funil"])
    furo_tubo = Part.makeCylinder(r_int, p["h_total"] + 1 - z_topo_int,
                                  V(0, 0, z_topo_int), V(0, 0, 1))
    interior = furo_flange.fuse(loft_int).fuse(furo_tubo)

    shape = externo.cut(interior)

    # ---- furos dos parafusos do blower ----
    for sx in (-1, 1):
        for sy in (-1, 1):
            furo = Part.makeCylinder(p["d_furo_canto"] / 2.0,
                                     p["fl_esp"] + 2,
                                     V(sx * p["pos_canto"],
                                       sy * p["pos_canto"], -1), V(0, 0, 1))
            shape = shape.cut(furo)

    return shape.removeSplitter()


def build(salvar_como):
    doc = FreeCAD.newDocument("bocal")
    obj = doc.addObject("Part::Feature", "bocal")
    obj.Shape = bocal(P)
    doc.recompute()
    bb = obj.Shape.BoundBox
    print("bocal X[%.2f, %.2f] Y[%.2f, %.2f] Z[%.2f, %.2f] vol=%.1f mm3"
          % (bb.XMin, bb.XMax, bb.YMin, bb.YMax, bb.ZMin, bb.ZMax,
             obj.Shape.Volume))
    doc.saveAs(salvar_como)
    print("salvo:", salvar_como)
    return doc


stl_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       os.pardir, "levitador", "stl")
stl_dir = os.path.normpath(stl_dir)
doc = build(os.path.join(stl_dir, "bocal.FCStd"))

# exportacao de verificacao contra o STL original
import Mesh
import MeshPart
mesh = Mesh.Mesh(MeshPart.meshFromShape(Shape=doc.Objects[0].Shape,
                                        LinearDeflection=0.05,
                                        AngularDeflection=0.3))
mesh.write(os.path.join(r"C:\Projetos", "bocal_check.stl"))
print("stl: C:\\Projetos\\bocal_check.stl")

FreeCAD.closeDocument(doc.Name)