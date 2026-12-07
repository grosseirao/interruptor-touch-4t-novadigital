# Firmware original (Tuya)

Análise do dump `backup/ztu-firmware-original-1MB.bin`. O SHA-256 é `6cebf1e04c05561326dd73a4e854c65a2b7be44d8022529811f5b1de2123134e`, conferido em duas leituras completas e numa terceira no modo rápido.

## Chip e flash

| Item | Valor |
|---|---|
| SOC ID (`0x7e`) | `0x5562`, família TLSR825x |
| Flash (JEDEC) | `c86014`, GigaDevice GD25Q80, 1 MB |

## Mapa da flash

| Endereço | Tamanho | Conteúdo |
|---|---|---|
| `0x000000` | 28 KB | Bootloader Telink (assinatura `KNLT`, imagem de 0x6A0C bytes) |
| `0x007000` | 4 KB | vazio |
| `0x008000` | 292 KB | Firmware principal (`KNLT`, imagem de 0x48254 bytes) |
| `0x051000` | 620 KB | vazio (espaço para a imagem de OTA) |
| `0x0EC000` | 12 KB | Dados do Zigbee, com o nome do fabricante em duas cópias |
| `0x0F8000` | 8 KB | **Configuração de fábrica** (pinagem e opções) |
| `0x0FB000` | 4 KB | Autorização da Tuya: PID, uuid e chave. **Não publicar.** |
| `0x0FE000` | 8 KB | dados (provavelmente calibração ou estado) |

## Firmware

- Nome interno `oem_telink_zf_switch`. É o firmware genérico da Tuya para interruptores Zigbee com Telink, feito sobre o SDK Zigbee da Telink.
- O mesmo binário atende de 1 a 7 canais. O comportamento vem da configuração de fábrica.
- **Fabricante Zigbee:** `_TZ3000_lwthnp7j`. O código também traz o padrão `_TZ3000_nPGIPl5D`. Em 02/12/2026 esse ID não aparecia em nenhuma base pública.
- **Modelo:** o código só traz `TS0001` e `TS0000` como texto. O modelo de 4 canais deve ser montado a partir de `ch_num` e tem que ser confirmado pareando o aparelho.
- Usa a chave padrão do Zigbee 3.0 (`ZigBeeAlliance09`).
- Tem um modo de produção por JSON na UART (pinos 15 e 16). Com ele a fábrica grava a autorização (`auzKey`, `uuid`, `PID`), lê a versão (`firmName`/`firmVer`) e testa o RSSI.

## Configuração de fábrica (0x0F800A)

```
ch_num:4  module:ZTU  jv:1.1.0  crc:105
bt_type:1  backlit_select:1  zero_select:0  dctrl_select:0
total_stat:0  total_led_st:1  net_trig:0  reset_t:5
bt1_pin:6  bt2_pin:9  bt3_pin:12  bt4_pin:1    (bt*_lv:0)
rl1_pin:5  rl2_pin:4  rl3_pin:13  rl4_pin:11   (rl*_lv:1)
led1_pin:14 led2_pin:16 led3_pin:8 led4_pin:10 (led*_lv:0)
backlit_io_pin:0  backlit_io_lv:0
```

### Como os números viram GPIOs

O número é a **posição na lista ordenada dos GPIOs que o ZTU expõe**:

| Índice | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| GPIO | PA0 | PA1 | PA7 | PB1 | PB4 | PB5 | PB6 | PB7 | PC0 | PC1 | PC2 | PC3 | PC4 | PD2 | PD3 | PD4 | PD7 |

Os quatro relés traduzidos assim batem com o que foi medido com o multímetro (A1/A2/A3/A6 → CN2), e os GPIOs que sobram são justamente o SWS, a UART e o PD4. Daí a regra.

### Pinagem resultante

| Função | Índice | GPIO | Pino ZTU | Nível ativo | Conferido na placa |
|---|---|---|---|---|---|
| Relé 1 | 5 | PB5 | 12 | alto | A6 → CN2-1 |
| Relé 2 | 4 | PB4 | 11 | alto | A3 → CN2-3 |
| Relé 3 | 13 | PD2 | 10 | alto | A2 → CN2-5 |
| Relé 4 | 11 | PC3 | 9 | alto | A1 → CN2-7 |
| Tecla 1 | 6 | PB6 | 5 | baixo | trilha para o U2 (foto) |
| Tecla 2 | 9 | PC1 | 19 | baixo | — |
| Tecla 3 | 12 | PC4 | 17 | baixo | — |
| Tecla 4 | 1 | PA1 | 7 | baixo | trilha para o U2 (foto) |
| LED 1 | 14 | PD3 | 1 | baixo | — |
| LED 2 | 16 | PD7 | 2 | baixo | — |
| LED 3 | 8 | PC0 | 3 | baixo | — |
| LED 4 | 10 | PC2 | 8 | baixo | — |
| Backlight | 0 | PA0 | 6 | baixo | — |
| Livres | — | PA7, PB1, PB7, PD4 | 4, 15, 16, 20 | — | SWS, UART TX/RX, sem uso |

O backlight no PA0 (pino 6) ajuda a explicar a tentativa com o FT232: o floader do pvvx usa o PA0 como RX, e esse pino está ligado ao circuito do backlight.

### Outras opções

| Chave | Valor | Leitura provável |
|---|---|---|
| `bt_type` | 1 | tecla de toque |
| `zero_select` | 0 | sem detecção de passagem por zero |
| `dctrl_select` | 0 | sem interruptor paralelo |
| `total_stat` / `total_led_st` | 0 / 1 | estado ao ligar / comportamento dos LEDs |
| `reset_t` | 5 | segundos segurando a tecla para resetar o pareamento |
| `rl_type` | ausente | relé comum, de um pino só (sem `rl_on`/`rl_off`) |
