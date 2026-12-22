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
| `gerar_carretel.py` | `cad/carretel/carretel.FCStd` | v1 (usada nos ensaios): discos Ø44,6×2 com chanfro 0,6, eixo oco Ø10/Ø6, vão 30 mm, pino Ø5,7×3 numa metade. Os parâmetros `d_disco`, `e_eixo` etc. permitem ajustar folgas e dimensões. |
| `gerar_pino_clip.py` | `cad/levitador/stl/pino.FCStd` e `clipe.FCStd` | pino (×4): cabeça Ø16×4 + haste Ø7×124,3 + sulco Ø5,2×3,6 + ponta Ø7×3 (total 134,9). clipe (×4): arruela Ø20×4, furo Ø5,9, fenda 3,4 só na metade de baixo. |
| `gerar_tampa_case.py` | `cad/levitador/stl/tampa_case.FCStd` | tampa do case do blower: 112×112×~14, rebordo de encaixe, 4 furos de parafuso Ø3,4 e passagens para os fios. |
| `gerar_bocal.py` | `cad/levitador/stl/bocal.FCStd` | bocal do blower: loft circular→quadrado arredondado, saída 26×26, encaixe Ø36 no case. |
| `gerar_corpo.py` | `cad/levitador/stl/corpo.FCStd` | corpo do levitador: tubo 100×100×130, janela frontal 99,5×99,5 (z 12,15–112,15), colunas r 6,8 embutidas na parede, furo Ø16 para o bocal, base para a grade 108×108×1,6. |
| `gerar_grade.py` | `cad/levitador/stl/grade.FCStd` | grade de proteção da janela: rebaixo 108×108×1,6 + placa 99,5×99,5×4 com 264 furos hexagonais (R 3) recortados no campo de 88×88. |
| `gerar_suporte_sensor.py` | `cad/levitador/stl/suporte_sensor.FCStd` | suporte do sensor VL53L0X: copo Ø55,1×59,8, encaixe Ø50×20, 6 janelas com nervuras, piso com furos escalonados para M3, abertura em U e topo com rebaixos. |
| `gerar_tampa_sensor.py` | `cad/levitador/stl/tampa_sensor.FCStd` | tampa do suporte do sensor: disco Ø55,1×3, com flare na base, saia tubular (Ø49,9 ext./Ø45,9 int.) e 3 nervuras de grip. Versão **lisa** — a gravação em estrela do logo e a borda serrilhada (knurl) do STL original não são modeladas, de propósito. |

## Validação

Cada peça gerada foi comparada com o STL original impresso (bounding box,
perfil de raios por nível de Z e volume). Exemplos: carretel 7731,7 mm³
original vs 7719,6 mm³ do modelo; corpo 243598,6 vs 243610,6 mm³ (0,015%);
grade 20586,5 vs 20585,7 mm³ (0,004%); suporte_sensor 33783,1 vs 33818,2 mm³
(0,1%) — diferenças só de tesselação da malha. A tampa_sensor fica 4,8% acima
(7570,9 → 7934,8 mm³) porque a gravação em estrela e o knurl do original não
são modelados (decisão "tudo liso"); as seções da saia e das nervuras batem.