# -*- coding: utf-8 -*-
"""
Gera o carretel (objeto levitado) como modelo parametrico no FreeCAD.

Reconstrucao a partir das medidas do STL original (cad/carretel/carretel.stl)
e do Relatorio do projeto (Fig. 7): dois discos de 44,6 mm de diametro e 2 mm
de espessura, ligados por um eixo oco (Ø10 externo, Ø6 interno), vao de 30 mm
entre os discos (15 mm de eixo por metade), folga de 0,7 mm para o tubo de
acrilico (Ø46 interno). Metade esquerda leva pino solido Ø5,7 x 3 mm no topo
do eixo; metade direita leva o furo Ø6 aberto no topo (encaixe com folga
de 0,15 mm por lado para cola).

Uso (headless):
    freecadcmd.exe gerar_carretel.py [saida.FCStd]
"""

import os
import sys

import FreeCAD
import Part

# ----------------------------- Parametros (mm) -----------------------------
P = {
    "d_disco": 44.6,     # diametro do disco
    "e_disco": 2.0,      # espessura do disco
    "chanfro": 0.6,      # chanfro nas duas bordas do disco
    "d_eixo": 10.0,      # diametro externo do eixo
    "d_furo": 6.0,       # diametro do furo (oco) no eixo
    "e_eixo": 15.0,      # altura do eixo por metade (vao montado = 30)
    "d_pino": 5.7,       # diametro do pino de uniao (metade esquerda)
    "e_pino": 3.0,       # altura do pino
    "separacao": 49.6,   # distancia entre centros das metades no layout de impressao
}

V = FreeCAD.Vector


def perfil_metade(p):
    """Perfil (r, z) de UMA metade do carretel, girado 360 em torno de Z.

    Regera de baixo para cima: disco com chanfro nas duas bordas + tubo do
    eixo (furo nao atravessa o disco).
    """
    r_disco = p["d_disco"] / 2.0
    e = p["e_disco"]
    c = p["chanfro"]
    r_eixo = p["d_eixo"] / 2.0
    r_furo = p["d_furo"] / 2.0
    h_eixo = e + p["e_eixo"]

    pts = [
        (0.0, 0.0),
        (r_disco - c, 0.0),      # borda inferior apos chanfro
        (r_disco, c),            # chanfro inferior
        (r_disco, e - c),        # borda superior do chanfro inferior
        (r_disco - c, e),        # chanfro superior
        (r_eixo, e),             # face de cima do disco ate o eixo
        (r_eixo, h_eixo),        # parede externa do eixo
        (r_furo, h_eixo),        # topo do eixo (boca do furo)
        (r_furo, e),             # parede interna do furo (fundo = face do disco)
        (0.0, e),                # fundo do furo
    ]
    wire = Part.makePolygon([V(r, 0.0, z) for r, z in pts] + [V(0.0, 0.0, 0.0)])
    face = Part.Face(wire)
    return face.revolve(V(0, 0, 0), V(0, 0, 1), 360)


def metade_esquerda(p):
    """Metade com o pino solido no topo do eixo."""
    base = perfil_metade(p)
    r_pino = p["d_pino"] / 2.0
    pino = Part.makeCylinder(r_pino, p["e_pino"], V(0, 0, p["e_disco"] + p["e_eixo"]))
    return base.fuse(pino).removeSplitter()


def metade_direita(p):
    """Metade so com o furo (o furo ja vem aberto no perfil)."""
    return perfil_metade(p)


def build(doc_name="carretel", salvar_como=None, exportar_stl=None):
    p = P
    doc = FreeCAD.newDocument(doc_name)

    for nome, shape, x in (
        ("metade_esquerda", metade_esquerda(p), 0.0),
        ("metade_direita", metade_direita(p), p["separacao"]),
    ):
        obj = doc.addObject("Part::Feature", nome)
        obj.Shape = shape
        obj.Placement.Base = V(x, 0, 0)

    doc.recompute()

    # verificacao rapida
    for obj in doc.Objects:
        bb = obj.Shape.BoundBox
        print(
            "%-18s X[%.2f, %.2f] Y[%.2f, %.2f] Z[%.2f, %.2f] vol=%.1f mm3"
            % (obj.Name, bb.XMin, bb.XMax, bb.YMin, bb.YMax, bb.ZMin, bb.ZMax,
               obj.Shape.Volume)
        )

    if salvar_como:
        doc.saveAs(salvar_como)
        print("salvo:", salvar_como)
    if exportar_stl:
        import Mesh
        import MeshPart
        # obj.Shape ja traz o Placement aplicado, entao e só fundir como estao
        forma = doc.Objects[0].Shape.fuse(doc.Objects[1].Shape)
        m = doc.addObject("Mesh::Feature", "export")
        m.Mesh = MeshPart.meshFromShape(Shape=forma,
                                        LinearDeflection=0.05, AngularDeflection=0.3)
        Mesh.export([m], exportar_stl)
        print("stl exportado:", exportar_stl)
    return doc


# freecadcmd executa o script com __name__ = nome do modulo (nao "__main__")
# e passa o proprio caminho como argv[1], entao ignoramos argv.
aqui = os.path.dirname(os.path.abspath(__file__))
repo_cad = os.path.dirname(aqui)  # .../cad
saida = os.path.join(repo_cad, "carretel", "carretel.FCStd")
build(salvar_como=saida)
FreeCAD.closeDocument("carretel")