# -*- coding: utf-8 -*-
"""
Gera a tampa do suporte do sensor (FreeCAD).

Reconstrucao a partir do STL original (cad/levitador/stl/tampa_sensor.stl),
versao LISA (a decisao do projeto foi nao modelar a gravacao em estrela do
logo no fundo nem a borda serrilhada/knurl da borda):

  - flare: cone r 26,95 (z 0) -> 27,55 (z 0,6);
  - parede externa continua r 27,55 de z 0,6 a 3,0 (topo do disco);
    no original a borda e serrilhada (cristas 27,55 / corpo ~27,42) e o
    fundo tem gravacao em estrela ate ~z 0,9 -- ambas omitidas de proposito;
  - saia: tubo interno r 22,95 (z 3,0 a 5,8), externo r 24,95 ate z 5,0
    e cone de afunilamento ate r 24,15 no topo (z 5,8);
  - 3 nervuras radiais de grip (105/225/345 graus): estagio 1 r 26,1 de
    z 4,2 a 5,3; estagio 2 afinando de 26,1 ate 25,7 entre z 5,3 e 5,75
    (termino da nervura) -- apertam a parede interna do copo do suporte
    (r 25,15).

Verificacao vs STL original (7570,9 mm3): modelo liso 7934,8 mm3 (+4,8%),
diferenca toda explicada pela gravacao em estrela e pelo knurl (~360 mm3
removidos no original, nao modelados). Secoes da saia/nervuras batem
(z 3,1: 300,6 vs 301,0; z 4,5: 312,7 vs 311,6; z 5,5: 238,9 vs 238,4;
z 5,7: 207,1 vs 205,2) e o perfil do tubo e exato (z 5,3-5,8). Secoes do
disco (z < 3,0) sao ~0,8% maiores (corpo do knurl 27,42 vs cristas 27,55)
e muito maiores em z < 0,9 (sem a gravacao) -- esperado.

Uso (headless):
    freecadcmd.exe gerar_tampa_sensor.py
"""

import os
import math

import FreeCAD
import Part

V = FreeCAD.Vector

# ----------------------------- Parametros (mm) -----------------------------
P = {
    "h": 5.8,
    "r_borda0": 26.95,    # raio do flare na base
    "r_borda": 27.55,     # raio maximo do flare = parede continua
    "z_flare": 0.6,       # fim do flare / inicio da parede reta
    "z_saia": 3.0,        # topo do disco / comeco da saia
    "r_saia_in": 22.95,
    "r_saia": 24.95,
    "z_cone": 5.0,        # comeca o afunilamento externo
    "r_saia_top": 24.15,
    "nerv_ang": [105.0, 225.0, 345.0],
    "larg_nerv": 3.2,
    "z_nerv0": 4.2,
    "r_nerv": 26.1,       # estagio 1 (constante)
    "z_nerv1": 5.3,       # fim do estagio 1 / comeco do afinamento
    "r_nerv2": 25.7,      # raio da nervura no topo
    "z_nerv2": 5.75,      # topo da nervura
}


def _ret_wire(p, r_ext, z):
    """Retangulo da seccao da nervura (embutida 1 mm na saia)."""
    r_in = p["r_saia"] - 1.0
    h = p["larg_nerv"] / 2
    return Part.makePolygon([V(r_in, -h, z), V(r_ext, -h, z),
                             V(r_ext, h, z), V(r_in, h, z), V(r_in, -h, z)])


def _nervura(p, a):
    """Nervura radial de grip: estagio 1 constante + estagio 2 afinando."""
    corpo = Part.makeBox(p["r_nerv"] - p["r_saia"] + 1.0,
                         p["larg_nerv"], p["z_nerv1"] - p["z_nerv0"],
                         V(p["r_saia"] - 1.0, -p["larg_nerv"] / 2,
                           p["z_nerv0"]))
    topo = Part.makeLoft([_ret_wire(p, p["r_nerv"], p["z_nerv1"]),
                          _ret_wire(p, p["r_nerv2"], p["z_nerv2"])], True)
    nerv = corpo.fuse(topo)
    nerv.rotate(V(0, 0, 0), V(0, 0, 1), a)
    return nerv


def tampa(p):
    # flare + parede externa continua (sem degrau; knurl nao modelado)
    shape = Part.makeCone(p["r_borda0"], p["r_borda"], p["z_flare"])
    shape = shape.fuse(Part.makeCylinder(p["r_borda"],
                                         p["z_saia"] - p["z_flare"],
                                         V(0, 0, p["z_flare"])))
    # saia: tubo + cone de afunilamento do topo
    shape = shape.fuse(Part.makeCylinder(p["r_saia"],
                                         p["z_cone"] - p["z_saia"],
                                         V(0, 0, p["z_saia"])))
    shape = shape.fuse(Part.makeCone(p["r_saia"], p["r_saia_top"],
                                     p["h"] - p["z_cone"],
                                     V(0, 0, p["z_cone"])))
    # nervuras de grip (estagio constante + topo afinado)
    for a in p["nerv_ang"]:
        shape = shape.fuse(_nervura(p, a))
    # furo interno da saia
    shape = shape.cut(Part.makeCylinder(p["r_saia_in"],
                                        p["h"] - p["z_saia"] + 0.5,
                                        V(0, 0, p["z_saia"])))
    return shape.removeSplitter()


def build(salvar_como):
    doc = FreeCAD.newDocument("tampa_sensor")
    obj = doc.addObject("Part::Feature", "tampa_sensor")
    obj.Shape = tampa(P)
    doc.recompute()
    bb = obj.Shape.BoundBox
    print("tampa X[%.2f, %.2f] Y[%.2f, %.2f] Z[%.2f, %.2f] vol=%.1f mm3"
          % (bb.XMin, bb.XMax, bb.YMin, bb.YMax, bb.ZMin, bb.ZMax,
             obj.Shape.Volume))
    doc.saveAs(salvar_como)
    print("salvo:", salvar_como)
    return doc


stl_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       os.pardir, "levitador", "stl")
stl_dir = os.path.normpath(stl_dir)
doc = build(os.path.join(stl_dir, "tampa_sensor.FCStd"))

import Mesh
import MeshPart
mesh = Mesh.Mesh(MeshPart.meshFromShape(Shape=doc.Objects[0].Shape,
                                        LinearDeflection=0.05,
                                        AngularDeflection=0.3))
mesh.write(os.path.join(r"C:\Projetos", "tampa_check.stl"))
print("stl: C:\\Projetos\\tampa_check.stl")

FreeCAD.closeDocument(doc.Name)