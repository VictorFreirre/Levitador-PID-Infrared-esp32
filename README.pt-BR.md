# Levitador PID: Infrared + ESP32

Códigos e dados do projeto da disciplina de Instrumentação Eletrônica (TE331, UFPR): um carretel impresso em 3D levita dentro de um tubo de acrílico. A altura é medida por um sensor laser infravermelho de tempo de voo (VL53L0X) e controlada pela rotação de um *blower* Delta BFB1012EH, comandado por PWM a partir de um ESP32-C3.

O controle final combina PID, preditor de Smith, *feedforward* de equilíbrio e de trajetória, *overdrive* e *reset* do integrador. Em malha fechada, nas referências de 15 e 33 cm (30% e 70% da faixa), o erro de regime ficou abaixo de 0,31% da faixa e o sobressinal entre 1,8% e 7,0%.

![Levitador em voo](docs/media/levitador_em_voo.jpg)

[Assista ao vídeo](docs/media/levitador_em_voo.mp4) dele levitando.

Autores: Victor Lima Freire e Matheus Freitas dos Santos (Engenharia Elétrica, UFPR). O programa do ESP32-C3, as simulações e os scripts de análise foram desenvolvidos com auxílio do Claude Code (Anthropic).

English version: [README.md](README.md).

## Estrutura

| Pasta | Conteúdo |
|---|---|
| `firmware/levitador_uso_ble/` | Programa final do ESP32-C3, usado em todos os ensaios (modos 1 a 7, do P ao controle completo). Abrir na Arduino IDE. |
| `simulacao/wokwi_v2/` | Simulação no Wokwi com o carretel, o *blower* identificado na bancada e o mesmo controle do firmware. Para rodar: novo projeto ESP32-C3 em wokwi.com, colar o `.ino` e iniciar; a saída serial é CSV. |
| `simulacao/wokwi_v1/` | Primeira versão da simulação no Wokwi (disco e PID simples), feita antes da montagem. |
| `simulacao/cfd/` | Geração da geometria do domínio de CFD (tubo com o carretel), resultados do SimScale e ajuste da força em função da velocidade do ar. |
| `analise/` | Scripts em Python para gravar ensaios pela serial, gerar as métricas e as figuras do relatório, e a regressão polinomial de calibração do sensor. |
| `cad/` | Modelos 3D do levitador: STL/3MF prontos para imprimir (case do blower e sua tampa, bocal, grade, suporte do sensor e tampa, eletroduto, régua, pinos e clipes, logo do Ramo Estudantil IEEE UFPR, carretel) **e os modelos paramétricos em FreeCAD (`.FCStd`), com os scripts que os geram em `cad/scripts/`**. Veja `cad/README.md`. |
| `dados/` | CSVs dos ensaios usados no relatório (colunas: tempo em ms, referência, posição em cm, PWM em %). |
| `docs/` | Lista de materiais ([`BOM.md`](docs/BOM.md)), guia de montagem ([`ASSEMBLY_GUIDE.md`](docs/ASSEMBLY_GUIDE.md)), diagrama de ligações ([`wiring_diagram.svg`](docs/wiring_diagram.svg) / [PDF](docs/wiring_diagram.pdf)) e foto/vídeo da montagem (`media/`). |
| `LICENSES/` | Textos integrais das licenças CERN-OHL-P v2 e CC BY 4.0. |

## Comandos do firmware (Serial Monitor, 115200 baud)

- número (ex.: `25`): referência em cm acima do repouso (2 a 46); `0` desliga o *blower*;
- `modo 1` a `modo 7`: P, PI, PID, PID+Smith, +Overdrive, +Trajetória, Completo (padrão);
- `pwm 40`: PWM manual em %; `auto` volta ao controle;
- `csv 1`: saída em CSV (`t_ms,setpoint,posicao,pwm`) para gravar ensaios;
- a lista completa de comandos está no cabeçalho do `.ino`. A linha do monitor mostra `Setpoint`, `Posicao`, `PWM` e o nome do controle ativo.

Os comandos principais também funcionam por Bluetooth LE (dispositivo `Levitador`, app Serial Bluetooth Terminal): número, `0`, `sp X`, `auto` e `modo`.

Bibliotecas: VL53L0X (Pololu) e NimBLE-Arduino 2.x. Placa "ESP32C3 Dev Module", com USB CDC On Boot.

## Como gerar as figuras

Os scripts são executados a partir da raiz do repositório e gravam as figuras em `relatorio/figuras/`:

```
pip install numpy matplotlib pandas pyserial
mkdir relatorio\figuras
python analise/figuras_relatorio.py
python analise/figura_zoom_serialplot.py
```

## Licenças

O repositório tem três licenças, cada uma cobrindo um conteúdo:

| Conteúdo | Licença | Texto |
|---|---|---|
| Software (`firmware/`, `simulacao/`, `analise/`) | MIT | [`LICENSE`](LICENSE) |
| Design de hardware (`cad/`: STL/3MF e modelos FreeCAD) | CERN-OHL-P v2 (permissiva) | [`LICENSES/CERN-OHL-P-v2.txt`](LICENSES/CERN-OHL-P-v2.txt) |
| Documentação (READMEs, guia de montagem, BOM, imagens) | CC BY 4.0 | [`LICENSES/CC-BY-4.0.txt`](LICENSES/CC-BY-4.0.txt) |

A CERN-OHL-P v2 é permissiva: o design de hardware pode ser usado, modificado e distribuído, com ou sem fins comerciais, mantidos os avisos de direitos autorais e a licença. A documentação pode ser compartilhada e adaptada com crédito ao autor.

As peças com o logo do Ramo Estudantil IEEE UFPR (`cad/logo/`, `tampa_sensor_amarelo/branco.stl`, `tampa_sensor.3mf`, `regua_a1/`) são decorativas e ficam de fora: o logo é marca da Estudância, e os arquivos paramétricos (`cad/scripts/`) cobrem apenas as peças funcionais do levitador.

Parte do código foi desenvolvida com auxílio do Claude Code (Anthropic).