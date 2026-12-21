# Scripts de geração do CAD (FreeCAD)

Modelos paramétricos das peças, gerados por script e salvos como `.FCStd`
(abo no FreeCAD e edita as primitives normally; os parâmetros de cada peça
estão no topo do script correspondente).

Os `.stl` em `cad/` continuam sendo os arquivos prontos para impressão —
os scripts **não** os sobrescrevem.

## Como rodar (headless)

```powershell
& "C:\Program Files\FreeCAD 1.1\bin\freecadcmd.exe" gerar_carretel.py
```

ou dentro do FreeCAD: `Macro → Executar` (os scripts também imprimem as
medidas de verificação no console).

## Peças

| Script | Saída | Observações |
|---|---|---|
| `gerar_carretel.py` | `cad/carretel/carretel.FCStd` | v1 (usada nos ensaios): discos Ø44,6×2 com chanfro 0,6, eixo oco Ø10/Ø6, vão 30 mm, pino Ø5,7×3 numa metade. Os parâmetros `d_disco`, `e_eixo` etc. reproduzem as versões v2/v3/v4. |

## Validação

Cada peça gerada foi comparada com o STL original impresso (bounding box,
perfil de raios por nível de Z e volume do carretel: 7731,7 mm³ original
vs 7719,6 mm³ do modelo — diferença só de tesselação da malha).