# Modelos 3D

Todas as peças impressas do levitador, prontas para imprimir.

Além dos STLs, a pasta [`scripts/`](scripts/) traz os **modelos paramétricos
em FreeCAD** (`.FCStd`) das peças e os scripts Python que os geram — carretel,
pino, clipe, tampa do case, bocal, corpo, grade, suporte do sensor e tampa do
sensor — todos verificados contra os STLs originais (volume e contornos).

![Montagem completa](levitador/montagem.png)

## `levitador/stl/`: estrutura do levitador

| Arquivo | Peça |
|---|---|
| `corpo.stl` | Corpo do case do blower (com fundo e janela para a grade) |
| `tampa_case.stl` | Tampa do case, com o furo de saída do blower |
| `bocal.stl` | Bocal adaptador (saída retangular do blower → tubo Ø50 mm) |
| `grade.stl` | Grade hexagonal frontal (encaixe por pressão) |
| `suporte_sensor.stl` | Suporte do sensor VL53L0X no topo do tubo |
| `tampa_sensor.3mf` | Tampa do suporte do sensor, com o logo do Ramo em 3 cores (veja abaixo) |
| `tampa_sensor.stl`, `tampa_sensor_branco.stl`, `tampa_sensor_amarelo.stl` | A mesma tampa em STL: corpo azul, logo branco e logo amarelo |
| `pino.stl` | Pino de fixação do case (imprimir 4) |
| `clip.stl` | Clipe de trava do pino (imprimir 4) |
| `eletroduto.stl` | Eletroduto dos fios do sensor, em segmentos encaixáveis (todos os segmentos lado a lado; cada um tem no máximo 175 mm) |
| `regua.stl` | Régua antiga, em 4 segmentos impressos em pé (para mesa de 180 mm). Substituída pela régua abaixo |
| `marcas_regua.stl` | Linhas e números da régua antiga, para colar nos rebaixos |

Peças compradas: blower Delta BFB1012EH (9733), tubo de acrílico Ø50 mm × 500 mm, sensor VL53L0X e 2 parafusos M3 com porca.

### Tampa do sensor com o logo

![Tampa do sensor com o logo do Ramo](levitador/tampa_sensor.png)

Encaixa no `suporte_sensor.stl` de sempre (o suporte não mudou), com trava baioneta de 3 garras:

1. Alinhe os 3 triângulos brancos da borda com os 3 rasgos na borda do copo.
2. Empurre até a tampa assentar.
3. Gire no sentido anti-horário (visto de cima) até parar, uns 20°.

Para tirar, gire no sentido horário e levante.

O que mudou em relação à tampa anterior:

- **Saia com mais folga:** 0,2 mm por lado. Antes era 0,075 mm, justo demais para impressão FDM.
- **Garras mais justas no canal:** 0,1 mm de folga na altura. Antes eram 0,5 mm, o que deixava a tampa solta.
- **Saia em anel:** o centro fica livre para os fios.
- **Borda com estrias:** dá para girar com os dedos.

Imprima com o logo para baixo, na mesa, sem suporte, com camada de 0,2 mm. As cores ficam só nas 4 primeiras camadas (0,8 mm). No `tampa_sensor.3mf`, use azul no slot 1, branco no 2 e amarelo no 3.

## `levitador/stl/regua_a1/`: régua 0-50 cm para impressora de 256 mm (Bambu Lab A1)

![Pedaços da régua na mesa da A1](levitador/regua_impressao.png)

A régua é impressa **deitada**, em 2 pedaços (294 e 306 mm) na diagonal da mesa, mais uma sapata. Os números saem **na própria régua**, com o AMS, sem nada para colar.

- **Números embutidos nas duas faces:** as marcações ocupam só as 3 primeiras e as 3 últimas camadas (0,6 mm). A troca de cor acontece em ~6 camadas, não na régua inteira, então gasta pouca purga e imprime rápido.
- **Sem suporte:** a junta é de meia espessura (cada pedaço guarda, na ponta, só a metade que fica na mesa). Os pedaços se sobrepõem 30 mm e são travados por 2 pinos de filamento 1,75 mm (ou parafusos M2): encaixe, passe o filamento pelos furos e corte rente.
- **Sapata separada:** encaixa na ponta de baixo da régua e apoia na flange do bocal, ao lado do tubo.
- **Zero no meio do carretel em repouso:** a régua lê a mesma "Posicao" do firmware (centro do carretel, em cm acima do repouso). Parado, o carretel apoia no retificador de fluxo, na base do tubo, então o 0 cm fica 17 mm acima da base do tubo (metade da altura do carretel).

| Arquivo | Uso |
|---|---|
| `regua_1.3mf`, `regua_2.3mf` | **Recomendado.** Abra direto na Bambu Studio: cada um é um objeto com 2 partes, corpo no filamento 1 e números no filamento 2. Coloque branco no slot 1 e amarelo no 2, como na montagem (ou outra combinação com bom contraste). O aviso de "configuração inválida" é normal: ele só carrega a geometria e usa os perfis da sua impressora. |
| `regua_N_corpo.stl` + `regua_N_marcas.stl` | As mesmas peças em STL. Importe os dois **juntos**, responda "sim" para carregar como um objeto com várias partes e escolha branco para o corpo e amarelo para as marcas. |
| `regua_base.stl` | Sapata, impressa em pé, numa cor só (azul na montagem), com a abertura para cima. |

Use camada de 0,2 mm e nenhum suporte. As peças já vêm giradas 45° e centradas na mesa. `ferramentas/stl_para_3mf.py` gera os 3MF a partir dos STLs.

## `logo/`: logo do Ramo Estudantil IEEE UFPR

Placa redonda de Ø100 × 3 mm, colada na face do case oposta à grade, centralizada.

| Arquivo | Uso |
|---|---|
| `logo_ramo_ieee_ufpr.3mf` | Projeto da Bambu Studio, já com as 3 cores (branco `#F3F3F3`, amarelo `#FDD215` e azul `#0F629C`). |
| `logo_branco.stl`, `logo_amarelo.stl`, `logo_azul.stl` | Uma parte por cor, centradas no mesmo ponto. Importe as 3 juntas como um objeto com várias partes. |

## `carretel/`: objeto que levita

Dois discos ligados por um eixo oco. Funciona como pistão, e o disco de cima é plano para o sensor medir melhor. Imprime em duas metades, sem suporte, com 100% de preenchimento, e as metades são coladas com cola CA.

| Arquivo | Versão |
|---|---|
| `carretel.stl` | v1: usado nos ensaios do relatório e nas simulações de CFD |

## Licença

Os arquivos de design desta pasta (STL, 3MF e `.FCStd`) são licenciados sob a
CERN-OHL-P v2 (permissiva), veja [`LICENSES/CERN-OHL-P-v2.txt`](../LICENSES/CERN-OHL-P-v2.txt)
na raiz do repositório. As peças decorativas com o logo do Ramo Estudantil IEEE
UFPR (`logo/`, `regua_a1/`, tampas coloridas do sensor) não fazem parte do
design aberto — o logo é marca da Estudância.
