# Pinagem da placa US-01Z-04B (ZTU)

![Esquema de medição](esquema-medicao.svg)

Os números das tabelas abaixo são os do [esquema de medição](esquema-medicao.svg). Medir com o multímetro em continuidade e **sem alimentação**. A numeração do ZTU segue a serigrafia da placa:

- pinos **1–7** na borda de cima, com o 1 à direita e o 7 à esquerda;
- pinos **8–14** na lateral esquerda, com o 8 em cima e o 14 embaixo;
- pinos **15–21** na borda de baixo, com o 15 à esquerda e o 21 à direita.

A coluna "Função (datasheet)" vem do [datasheet oficial do ZTU](https://developer.tuya.com/en/docs/iot/ztu-module-datasheet?id=Ka45nl4ywgabp) (atualizado em 03/07/2025). A coluna "Ligado a" é o que se mede na placa.

## Pinos do ZTU

| Pino ZTU | Função (datasheet) | GPIO TLSR8258 | Ligado a (medido) | Observação |
|---|---|---|---|---|
| 1 | I/O | PD3 | | |
| 2 | I/O | PD7 | | |
| 3 | I/O | PC0 | | |
| 4 | **SWS** (gravação) | SWS | | Usado no dump e na gravação |
| 5 | I/O, ADC | PB6 | | |
| 6 | I/O | PA0 | | |
| 7 | I/O | PA1 | | |
| 8 | I/O, PWM | PC2 | | |
| 9 | I/O, PWM | PC3 | A1 | Medido |
| 10 | I/O, PWM | PD2 | A2 | Medido |
| 11 | I/O, PWM | PB4 | A3 | Medido |
| 12 | I/O, PWM | PB5 | A6 | Medido |
| 13 | GND | — | A4 | Medido |
| 14 | VCC 3,3 V | — | A5 | Medido |
| 15 | UART TXD | PB1 | | |
| 16 | UART RXD | PB7 | | |
| 17 | I/O, ADC | PC4 | | |
| 18 | RST (ativo em nível baixo) | RESET | | |
| 19 | I/O | PC1 | | |
| 20 | I/O | PD4 | | |
| 21 | NC | — | | Sem ligação |

## Pontos de teste

| Ponto | Pino ZTU | Função |
|---|---|---|
| A1 | 9 | PC3 (PWM) — provável comando de relé ou LED |
| A2 | 10 | PD2 (PWM) — provável comando de relé ou LED |
| A3 | 11 | PB4 (PWM) — provável comando de relé ou LED |
| A4 | 13 | GND |
| A5 | 14 | VCC 3,3 V |
| A6 | 12 | PB5 (PWM) — vai para o CN2-1; provável comando de relé |

Os pontos de teste **não** dão acesso ao SWS, ao TX nem ao RX. Para o dump, o fio do SWS vai direto no **pino 4** do ZTU (borda de cima). GND e VCC podem ser pegos em A4 e A5.

## Conector CN2 (para a placa de potência)

Numerar com o pino 1 marcado na serigrafia, ou anotar a convenção usada.

| Pino CN2 | Ponto / pino ZTU | Sinal | Observação |
|---|---|---|---|
| 1 | A6 / 12 | PB5 | Medido. Provável comando de relé |
| 2 | — | ? | Medido: não liga a nenhum ponto A nem a nenhum pino do ZTU. Pode ir para U1/U2 ou ser NC |
| 3 | A3 / 11 | PB4 | Medido. Provável comando de relé |
| 4 | — | ? | Medido: não liga a nenhum ponto A nem a nenhum pino do ZTU. Pode ir para U1/U2 ou ser NC |
| 5 | A2 / 10 | PD2 | Medido. Provável comando de relé |
| 6 | A5 / 14 | VCC 3,3 V | Medido |
| 7 | A1 / 9 | PC3 | Medido. Provável comando de relé |
| 8 | A4 / 13 | GND | Medido |

Os 4 pontos PWM (A1, A2, A3 e A6) vão para os furos ímpares do CN2 (7, 5, 3 e 1): devem ser os comandos dos 4 relés.

## Chips de toque U1 e U2

Marcação completa: `__________`

| Chip | Pino | Ligado a | Tecla |
|---|---|---|---|
| U1 | | | |
| U2 | | | |

## Resumo para o firmware

Tirado da configuração de fábrica do firmware original ([firmware-original.md](firmware-original.md)) e conferido com as medições acima.

| Função | Pino ZTU | GPIO TLSR8258 | Nível ativo |
|---|---|---|---|
| Tecla 1 | 5 | PB6 | baixo |
| Tecla 2 | 19 | PC1 | baixo |
| Tecla 3 | 17 | PC4 | baixo |
| Tecla 4 | 7 | PA1 | baixo |
| Relé 1 | 12 | PB5 | alto |
| Relé 2 | 11 | PB4 | alto |
| Relé 3 | 10 | PD2 | alto |
| Relé 4 | 9 | PC3 | alto |
| LED 1 | 1 | PD3 | baixo |
| LED 2 | 2 | PD7 | baixo |
| LED 3 | 3 | PC0 | baixo |
| LED 4 | 8 | PC2 | baixo |
| Backlight | 6 | PA0 | baixo |
| SWS (gravação) | 4 | PA7 (SWS) | — |
| UART TX / RX | 15 / 16 | PB1 / PB7 | — |
| Livre | 20 | PD4 | — |
