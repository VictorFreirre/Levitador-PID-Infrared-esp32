# -*- coding: utf-8 -*-
"""
Gera o corpo do case do blower (FreeCAD).

Reconstrucao a partir do STL original (cad/levitador/stl/corpo.stl):
case quadrado que hospeda o blower; a tampa (tampa_case) fecha o topo e o
bocal encaixa no furo da tampa.

  - fundo   : placa 148 x 148 x 3 mm;
  - paredes : anel externo 148 x 148, espessura 2,4 mm, de z=3 a z=121,3;
  - colunas : 4 cilindros Ø13,6 (r=6,8, embutidos 1,5 mm na parede) nos
              cantos (±66,3, ±66,3), com furo Ø7,6 de ponta a ponta por
              onde passa o pino de fixacao da tampa;
  - janela  : parede frontal (y=-74) com abertura 100 x 100 mm
              (x de -50 a 50, z de 12 a 112) para a grade hexagonal;
  - furos   : na parede direita (x=+74), furo Ø14 em (y=-36, z=15) e
              furo retangular 34 x 18 (y de -17 a 17, z de 6 a 24) para
              a fiação do blower.

Uso (headless):
    freecadcmd.exe gerar_corpo.py
"""

import os

import FreeCAD
import Part

V = FreeCAD.Vector

# ----------------------------- Parametros (mm) -----------------------------
P = {
    "lado": 148.0,
    "esp_parede": 2.4,
    "h": 121.3,
    "esp_fundo": 3.0,
    "r_coluna": 6.8,          # colunas embutidas 1,5 mm na parede (nao tocam a face externa)
    "pos_coluna": 66.3,
    "d_furo_pino": 7.6,       # furo do pino nas colunas
    "janela_l": 100.0,        # janela da grade (eixo X)
    "janela_z0": 12.15,
    "janela_z1": 112.15,
    "d_fio_circ": 16.0,       # furo circular da fiação (parede direita)
    "fio_circ_y": -40.0,
    "fio_circ_z": 15.0,
    "fio_ret_l": 32.5,        # furo retangular da fiação (eixo Y)
    "fio_ret_z0": 5.75,
    "fio_ret_z1": 24.25,
}


def corpo(p):
    h_int = p["lado"] - 2 * p["esp_parede"]

    fundo = Part.makeBox(p["lado"], p["lado"], p["esp_fundo"],
                         V(-p["lado"]/2, -p["lado"]/2, 0))
    parede = Part.makeBox(p["lado"], p["lado"], p["h"] - p["esp_fundo"],
                          V(-p["lado"]/2, -p["lado"]/2, p["esp_fundo"]))
    interior = Part.makeBox(h_int, h_int, p["h"],
                            V(-h_int/2, -h_int/2, p["esp_fundo"] - 0.5))
    shape = fundo.fuse(parede.cut(interior))

    # colunas nos cantos
    for sx in (-1, 1):
        for sy in (-1, 1):
            col = Part.makeCylinder(p["r_coluna"], p["h"] - p["esp_fundo"],
                                    V(sx*p["pos_coluna"], sy*p["pos_coluna"],
                                      p["esp_fundo"]), V(0, 0, 1))
            shape = shape.fuse(col)

    # janela frontal
    janela = Part.makeBox(p["janela_l"], p["esp_parede"] + 2,
                          p["janela_z1"] - p["janela_z0"],
                          V(-p["janela_l"]/2,
                            -p["lado"]/2 - 1, p["janela_z0"]))
    shape = shape.cut(janela)

    # furos de fiação na parede direita (x = +lado/2)
    x0 = p["lado"]/2 - p["esp_parede"] - 1
    x1 = p["lado"]/2 + 1
    f_circ = Part.makeCylinder(p["d_fio_circ"]/2, x1 - x0,
                               V(x0, p["fio_circ_y"], p["fio_circ_z"]),
                               V(1, 0, 0))
    f_ret = Part.makeBox(x1 - x0, p["fio_ret_l"],
                         p["fio_ret_z1"] - p["fio_ret_z0"],
                         V(x0, -p["fio_ret_l"]/2, p["fio_ret_z0"]))
    shape = shape.cut(f_circ).cut(f_ret)

    # furos dos pinos (atravessam fundo e colunas)
    for sx in (-1, 1):
        for sy in (-1, 1):
            furo = Part.makeCylinder(p["d_furo_pino"]/2, p["h"] + 2,
                                     V(sx*p["pos_coluna"], sy*p["pos_coluna"],
                                       -1), V(0, 0, 1))
            shape = shape.cut(furo)

    return shape.removeSplitter()


def build(salvar_como):
    doc = FreeCAD.newDocument("corpo")
    obj = doc.addObject("Part::Feature", "corpo")
    obj.Shape = corpo(P)
    doc.recompute()
    bb = obj.Shape.BoundBox
    print("corpo X[%.2f, %.2f] Y[%.2f, %.2f] Z[%.2f, %.2f] vol=%.1f mm3"
          % (bb.XMin, bb.XMax, bb.YMin, bb.YMax, bb.ZMin, bb.ZMax,
             obj.Shape.Volume))
    doc.saveAs(salvar_como)
    print("salvo:", salvar_como)
    return doc


stl_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       os.pardir, "levitador", "stl")
stl_dir = os.path.normpath(stl_dir)
doc = build(os.path.join(stl_dir, "corpo.FCStd"))

import Mesh
import MeshPart
mesh = Mesh.Mesh(MeshPart.meshFromShape(Shape=doc.Objects[0].Shape,
                                        LinearDeflection=0.05,
                                        AngularDeflection=0.3))
mesh.write(os.path.join(r"C:\Projetos", "corpo_check.stl"))
print("stl: C:\\Projetos\\corpo_check.stl")

FreeCAD.closeDocument(doc.Name)