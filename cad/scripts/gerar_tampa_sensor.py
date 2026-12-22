# -*- coding: utf-8 -*-
"""
Gera a tampa do suporte do sensor (FreeCAD).

Reconstrucao a partir do STL original (cad/levitador/stl/tampa_sensor.stl),
versao LISA (a decisao do projeto foi nao modelar a gravacao em estrela do
logo nem a borda serrilhada do STL original):

  - borda flare: cone r 26,9 (z 0) -> 27,55 (z 0,6) + cilindro 27,55 ate
    z 0,8;
  - disco: r 27,42 de z 0,8 a 2,9;
  - saia: tubo interno r 22,95 (z 2,9 a 5,8), externo r 24,95 ate z 4,95
    e cone de afunilamento ate r 24,15 no topo (z 5,8);
  - 3 nervuras radiais de grip (105/225/345 graus), z 4,0..5,7, r ate 26,0:
    apertam a parede interna do copo do suporte (r 25,15).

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
    "r_borda0": 26.9,     # raio do flare na base
    "r_borda": 27.55,     # raio maximo do flare
    "z_flare": 0.6,       # fim do flare
    "z_disc0": 0.8,       # fim da borda / comeo do disco
    "r_disc": 27.42,
    "z_saia": 2.9,        # disco -> saia
    "r_saia_in": 22.95,
    "r_saia": 24.95,
    "z_cone": 4.95,       # comeca o afunilamento externo
    "r_saia_top": 24.15,
    "nerv_ang": [105.0, 225.0, 345.0],
    "r_nerv": 26.0,
    "larg_nerv": 3.4,
    "z_nerv0": 4.0,
    "z_nerv1": 5.7,
}


def tampa(p):
    shape = Part.makeCone(p["r_borda0"], p["r_borda"], p["z_flare"])
    shape = shape.fuse(Part.makeCylinder(p["r_borda"],
                                         p["z_disc0"] - p["z_flare"],
                                         V(0, 0, p["z_flare"])))
    shape = shape.fuse(Part.makeCylinder(p["r_disc"],
                                         p["z_saia"] - p["z_disc0"],
                                         V(0, 0, p["z_disc0"])))
    shape = shape.fuse(Part.makeCylinder(p["r_saia"],
                                         p["z_cone"] - p["z_saia"],
                                         V(0, 0, p["z_saia"])))
    shape = shape.fuse(Part.makeCone(p["r_saia"], p["r_saia_top"],
                                     p["h"] - p["z_cone"],
                                     V(0, 0, p["z_cone"])))
    # nervuras de grip
    for a in p["nerv_ang"]:
        nerv = Part.makeBox(p["r_nerv"] - p["r_saia"] + 1.0,
                            p["larg_nerv"], p["z_nerv1"] - p["z_nerv0"],
                            V(p["r_saia"] - 1.0, -p["larg_nerv"] / 2,
                              p["z_nerv0"]))
        nerv.rotate(V(0, 0, 0), V(0, 0, 1), a)
        shape = shape.fuse(nerv)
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