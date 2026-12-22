# -*- coding: utf-8 -*-
"""
Gera a tampa do case do blower (FreeCAD).

Reconstrucao a partir do STL original (cad/levitador/stl/tampa_case.stl):
placa quadrada 148 x 148 x 3 mm (impressao em PETG), com:
  - furo retangular central 58,5 x 33,2 mm (saida do blower; em cima dela
    encaixa o bocal adaptador);
  - 4 furos Ø7,6 nos cantos (±66,3, ±66,3) por onde passam os pinos de
    fixacao (a tampa e presa pelos clipes na ponta dos pinos).

Uso (headless):
    freecadcmd.exe gerar_tampa_case.py
"""

import os

import FreeCAD
import Part

V = FreeCAD.Vector

P = {
    "lado": 148.0,          # lado da placa quadrada
    "espessura": 3.0,
    "furo_largura": 58.5,   # furo retangular central (eixo X)
    "furo_altura": 33.2,    # furo retangular central (eixo Y)
    "d_furo_pino": 7.6,     # furos dos pinos nos cantos
    "pos_pino": 66.3,       # distancia do centro do furo ao centro da placa
}


def build(salvar_como):
    p = P
    doc = FreeCAD.newDocument("tampa_case")

    placa = Part.makeBox(p["lado"], p["lado"], p["espessura"],
                         V(-p["lado"]/2, -p["lado"]/2, 0))
    furo = Part.makeBox(p["furo_largura"], p["furo_altura"], p["espessura"] + 2,
                        V(-p["furo_largura"]/2, -p["furo_altura"]/2, -1))
    shape = placa.cut(furo)
    for sx in (-1, 1):
        for sy in (-1, 1):
            furo_pino = Part.makeCylinder(
                p["d_furo_pino"]/2, p["espessura"] + 2,
                V(sx*p["pos_pino"], sy*p["pos_pino"], -1), V(0, 0, 1))
            shape = shape.cut(furo_pino)
    shape = shape.removeSplitter()

    obj = doc.addObject("Part::Feature", "tampa_case")
    obj.Shape = shape
    doc.recompute()
    bb = obj.Shape.BoundBox
    print("tampa_case X[%.2f, %.2f] Y[%.2f, %.2f] Z[%.2f, %.2f] vol=%.1f mm3"
          % (bb.XMin, bb.XMax, bb.YMin, bb.YMax, bb.ZMin, bb.ZMax, obj.Shape.Volume))
    doc.saveAs(salvar_como)
    print("salvo:", salvar_como)
    return doc


stl_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       os.pardir, "levitador", "stl")
doc = build(os.path.join(os.path.normpath(stl_dir), "tampa_case.FCStd"))

# exportacao de verificacao contra o STL original
import Mesh
import MeshPart
shape = doc.Objects[0].Shape
mesh = Mesh.Mesh(MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.05,
                                        AngularDeflection=0.3))
mesh.write(os.path.join(r"C:\Projetos", "tampa_case_check.stl"))
print("stl: C:\\Projetos\\tampa_case_check.stl")

FreeCAD.closeDocument(doc.Name)