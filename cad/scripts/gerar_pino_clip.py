# -*- coding: utf-8 -*-
"""
Gera o pino de fixacao do case e o clipe de trava (FreeCAD).

Reconstrucao a partir dos STLs originais (cad/levitador/stl/pino.stl e
clip.stl) e do relatorio (Fig. 13 e Fig. 18):

PINO (imprimir 4) -- atravesessa o canto do case e a tampa; a cabeca oca
eleva o case 4 mm acima da mesa e o clipe trava a ponta acima da tampa:
  - cabeca: Ø16 x 4 mm (a "pe" que levanta o case)
  - haste : Ø7 x 124,3 mm
  - sulco : Ø5,2 x 3,6 mm (onde o clipe encaixa)
  - ponta : Ø7 x 3,0 mm (segura o clipe no lugar)
  - comprimento total: 134,9 mm
Orientacao igual ao STL: eixo do pino ao longo de X, cabeca em x=0.

CLIPE (imprimir 4) -- arruela elastomerica que encaixa a forca no sulco do
pino (furo Ø5,9 > sulco Ø5,2; a folga da fenda permite fechar no sulco):
  - disco Ø20 x 4 mm
  - furo central Ø5,9
  - fenda de 3,4 mm de largura do furo ate a borda (x de -5 ate a borda)

Uso (headless):
    freecadcmd.exe gerar_pino_clip.py
"""

import os

import FreeCAD
import Part

V = FreeCAD.Vector

# ----------------------------- Parametros (mm) -----------------------------
P_PINO = {
    "d_cabeca": 16.0,
    "e_cabeca": 4.0,
    "d_haste": 7.0,
    "l_haste": 124.3,
    "d_sulco": 5.2,
    "l_sulco": 3.6,
    "l_ponta": 3.0,
}
P_CLIPE = {
    "d_disco": 20.0,
    "e_disco": 4.0,
    "d_furo": 5.9,
    "l_fenda": 3.4,
    "x_fim_fenda": -5.0,  # onde a fenda comeca (do lado oposto a borda)
}


def pino(p):
    """Pino ao longo de +X, eixo em z=8 (igual ao STL original, Z[0,16])."""
    r_cab = p["d_cabeca"] / 2.0
    r_haste = p["d_haste"] / 2.0
    r_sulco = p["d_sulco"] / 2.0
    x0 = p["e_cabeca"]
    x1 = x0 + p["l_haste"]              # comeca o sulco
    x2 = x1 + p["l_sulco"]              # termina o sulco
    x3 = x2 + p["l_ponta"]              # ponta da haste

    cabeca = Part.makeCylinder(r_cab, x0, V(0, 0, r_cab), V(1, 0, 0))
    # haste = cilindro grande menos o anel do sulco
    haste = Part.makeCylinder(r_haste, x3 - x0, V(x0, 0, r_cab), V(1, 0, 0))
    sulco = Part.makeCylinder(r_haste + 1, p["l_sulco"], V(x1, 0, r_cab), V(1, 0, 0))
    sulco = sulco.cut(Part.makeCylinder(r_sulco, p["l_sulco"], V(x1, 0, r_cab), V(1, 0, 0)))
    haste = haste.cut(sulco)
    return cabeca.fuse(haste).removeSplitter()


def clipe(p):
    """Arruela de trava, eixo Z, base em z=0 (igual ao STL original).

    A fenda atravessa so a metade de baixo (0 ate e_disco/2): a metade de
    cima fica com o anel completo, que da rigidez e impede o clipe de abrir.
    """
    r_disco = p["d_disco"] / 2.0
    r_furo = p["d_furo"] / 2.0
    disco = Part.makeCylinder(r_disco, p["e_disco"], V(0, 0, 0), V(0, 0, 1))
    furo = Part.makeCylinder(r_furo, p["e_disco"] + 2, V(0, 0, -1), V(0, 0, 1))
    # fenda: caixa da posicao x_fim_fenda ate a borda (+X), largura l_fenda,
    # profundidade metade da espessura
    fenda = Part.makeBox(r_disco + 1 - p["x_fim_fenda"], p["l_fenda"],
                         p["e_disco"] / 2.0 + 1,
                         V(p["x_fim_fenda"], -p["l_fenda"] / 2.0, -1))
    return disco.cut(furo).cut(fenda).removeSplitter()


def build(doc_name, shape, salvar_como):
    doc = FreeCAD.newDocument(doc_name)
    obj = doc.addObject("Part::Feature", doc_name)
    obj.Shape = shape
    doc.recompute()
    bb = obj.Shape.BoundBox
    print("%-8s X[%.2f, %.2f] Y[%.2f, %.2f] Z[%.2f, %.2f] vol=%.1f mm3"
          % (doc_name, bb.XMin, bb.XMax, bb.YMin, bb.YMax, bb.ZMin, bb.ZMax,
             obj.Shape.Volume))
    doc.saveAs(salvar_como)
    print("salvo:", salvar_como)
    return doc


aqui = os.path.dirname(os.path.abspath(__file__))
stl_dir = os.path.join(os.path.dirname(aqui), "levitador", "stl")
doc1 = build("pino", pino(P_PINO), os.path.join(stl_dir, "pino.FCStd"))
doc2 = build("clipe", clipe(P_CLIPE), os.path.join(stl_dir, "clipe.FCStd"))
FreeCAD.closeDocument(doc1.Name)
FreeCAD.closeDocument(doc2.Name)

# exportacao de verificacao (so para comparar com os STLs originais)
import Mesh
import MeshPart
for nome, shape in (("pino_check", pino(P_PINO)), ("clipe_check", clipe(P_CLIPE))):
    m = MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.05,
                               AngularDeflection=0.3)
    mesh = Mesh.Mesh(m)
    caminho = os.path.join(r"C:\Projetos", nome + ".stl")
    mesh.write(caminho)
    print("stl:", caminho)