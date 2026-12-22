# -*- coding: utf-8 -*-
"""
Gera a grade de protecao do blower (FreeCAD).

Reconstrucao a partir do STL original (cad/levitador/stl/grade.stl):
grade quadrada que cobre a janela frontal do corpo (100 x 100).

  - rebaixo : placa 108 x 108 x 1,6 mm (z = 0 a 1,6);
  - placa   : 99,5 x 99,5 mm de z = 0 a 4,0 (topo da grade);
  - furos   : favo de hexagonos regulares (circunscrito R=3, vertices nos
              angulos 0/60/.../300 graus) em linhas:
                y = 3,098 * k            (k inteiro)
                x = 10,732 * i           (linhas pares de k)
                x = 5,366 + 10,732 * i   (linhas impares de k)
              recortados pelo quadrado de 88 x 88 (borda a +-44),
              atravessando toda a espessura da placa.

Uso (headless):
    freecadcmd.exe gerar_grade.py
"""

import os
import math

import FreeCAD
import Part

V = FreeCAD.Vector

# ----------------------------- Parametros (mm) -----------------------------
P = {
    "lado_reb": 108.0,
    "esp_reb": 1.6,
    "lado_placa": 99.5,
    "esp_placa": 4.0,
    "hex_R": 3.0,           # raio circunscrito do hexagono
    "pitch_y": 3.098,
    "pitch_x": 10.732,
    "campo": 88.0,          # furos recortados no quadrado de 88 x 88
}


def hex_wire(cx, cy, R):
    pts = []
    for a in range(6):
        th = math.radians(60 * a)
        pts.append(V(cx + R * math.cos(th), cy + R * math.sin(th), 0))
    pts.append(pts[0])
    return Part.makePolygon(pts)


def grade(p):
    reb = Part.makeBox(p["lado_reb"], p["lado_reb"], p["esp_reb"],
                       V(-p["lado_reb"]/2, -p["lado_reb"]/2, 0))
    placa = Part.makeBox(p["lado_placa"], p["lado_placa"], p["esp_placa"],
                         V(-p["lado_placa"]/2, -p["lado_placa"]/2, 0))
    shape = reb.fuse(placa)

    # favo de hexagonos, recortado no campo de 88 x 88
    hexs = []
    lim = p["campo"]/2 + p["hex_R"]
    k = -16
    while k * p["pitch_y"] <= lim:
        cy = k * p["pitch_y"]
        i = -6
        while i * p["pitch_x"] <= lim:
            cx = (p["pitch_x"]/2 if k % 2 else 0) + i * p["pitch_x"]
            if abs(cx) <= lim and abs(cy) <= lim:
                hexs.append(Part.Face(hex_wire(cx, cy, p["hex_R"])))
            i += 1
        k += 1
    favo = Part.makeCompound(hexs)
    favo = favo.extrude(V(0, 0, p["esp_placa"] + 2))
    favo.translate(V(0, 0, -1))
    campo = Part.makeBox(p["campo"], p["campo"], p["esp_placa"] + 4,
                         V(-p["campo"]/2, -p["campo"]/2, -2))
    favo = favo.common(campo)
    shape = shape.cut(favo)

    return shape.removeSplitter()


def build(salvar_como):
    doc = FreeCAD.newDocument("grade")
    obj = doc.addObject("Part::Feature", "grade")
    obj.Shape = grade(P)
    doc.recompute()
    bb = obj.Shape.BoundBox
    print("grade X[%.2f, %.2f] Y[%.2f, %.2f] Z[%.2f, %.2f] vol=%.1f mm3"
          % (bb.XMin, bb.XMax, bb.YMin, bb.YMax, bb.ZMin, bb.ZMax,
             obj.Shape.Volume))
    doc.saveAs(salvar_como)
    print("salvo:", salvar_como)
    return doc


stl_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       os.pardir, "levitador", "stl")
stl_dir = os.path.normpath(stl_dir)
doc = build(os.path.join(stl_dir, "grade.FCStd"))

import Mesh
import MeshPart
mesh = Mesh.Mesh(MeshPart.meshFromShape(Shape=doc.Objects[0].Shape,
                                        LinearDeflection=0.05,
                                        AngularDeflection=0.3))
mesh.write(os.path.join(r"C:\Projetos", "grade_check.stl"))
print("stl: C:\\Projetos\\grade_check.stl")

FreeCAD.closeDocument(doc.Name)