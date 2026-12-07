# Interruptor touch 4 teclas Nova Digital (ZTU)

Interruptor touch Zigbee de 4 teclas da Nova Digital. O rádio é o módulo Tuya **ZTU**, com SoC **Telink TLSR8258**. O objetivo é trocar o firmware Tuya por um firmware próprio que funcione direto com Zigbee2MQTT/ZHA e com o [hub Zigbee](../Hub-Zigbee-JM-SMWG01/README.md).

## Identificação

| Item | Valor |
|---|---|
| Marca | Nova Digital |
| Modelo comercial | a confirmar (candidatos no Zigbee2MQTT: [FZB-4](https://www.zigbee2mqtt.io/devices/FZB-4.html), [TPZ-4](https://www.zigbee2mqtt.io/devices/TPZ-4.html)) |
| Placa de toque | `US-01Z-04B MESH`, `REV:2.1.1 NX`, data `20250527`, marcada "ONLY ZIGBEE" |
| Módulo | Tuya ZTU, P/N `BR268-4L`, Anatel `01731-25-15596` |
| Placa de potência | a fotografar |
| Neutro | a confirmar |

Fotos em [docs/fotos](docs/fotos/).

## O que já se sabe pela foto

Itens marcados com **(hipótese)** ainda precisam ser medidos.

- **ZTU com 21 pinos.** Pinos 1–7 na borda de cima, 8–14 na lateral esquerda e 15–21 na borda de baixo. A antena fica à direita, fora da placa.
- **U1 e U2: chips de toque de 8 pinos**, marcação parecida com `B2400` (ler de perto). Cada um fica entre duas trilhas de eletrodo. **(hipótese)** Cada chip lê 2 teclas e entrega um sinal digital ao ZTU. U2 cuida das teclas de cima e U1 das de baixo.
- **CN2: conector 2×4** para a placa de potência. **(hipótese)** Leva 3,3 V, GND e os 4 sinais dos relés.
- **Pontos de teste A1, A2, A3, A6** no topo e **A4, A5** ao lado do CN2. **(medido)** A1/A2/A3/A6 são os GPIOs PWM PC3, PD2, PB4 e PB5 (pinos 9, 10, 11, 12), A4 é GND e A5 é VCC. Eles não dão acesso ao SWS.
- **R5 e R7.** **(hipótese)** Resistores de LED de status ou de iluminação de fundo.
- **U3** fica perto do pino 14 do ZTU. A função ainda não foi identificada.

A pinagem completa fica em [docs/pinagem.md](docs/pinagem.md), que tem a tabela de continuidade a preencher. O [esquema de medição](docs/esquema-medicao.svg) mostra a placa com todos os pinos numerados.

## Plano

1. **Fotos que faltam:** close de U1/U2, verso da placa de toque e as duas faces da placa de potência.
2. **Mapear a pinagem com multímetro** (continuidade) e preencher [docs/pinagem.md](docs/pinagem.md).
3. ~~Datasheet do ZTU~~: a pinagem oficial já está em [docs/pinagem.md](docs/pinagem.md) ([fonte](https://developer.tuya.com/en/docs/iot/ztu-module-datasheet?id=Ka45nl4ywgabp)). SWS = pino 4, TX = 15, RX = 16, RST = 18, GND = 13, VCC = 14. Flash de 1 MB.
4. **Montar o gravador SWS** ([docs/gravacao.md](docs/gravacao.md): ESP32-S3 com `tools/sws-esp32`, script `tools/sws_dump.py`) e **fazer o backup da flash original (1 MB) antes de gravar qualquer coisa.** Ler duas vezes e conferir o SHA-256, como foi feito no hub.
5. ~~Escolher o firmware~~: [romasku/tuya-zigbee-switch](https://github.com/romasku/tuya-zigbee-switch) 1.1.3, compilado para esta placa (`SWITCH_NOVADIGITAL_TOUCH_TS0004`). Arquivos em [firmware/custom-romasku](firmware/custom-romasku/), passo a passo em [docs/firmware-custom-ota.md](docs/firmware-custom-ota.md).
6. Instalar por OTA no Zigbee2MQTT e testar as 4 teclas, os relés, os LEDs, o backlight e o modo *detached*.

**Para o firmware customizado funcionar no Zigbee2MQTT, é obrigatório carregar o script [`switch_novadigital.js`](firmware/custom-romasku/switch_novadigital.js) como conversor externo.** Sem ele, os relés não respondem. Tudo o que foi aplicado no Zigbee2MQTT da casa (conversores e índice OTA), com os comandos para desfazer, está em [docs/zigbee2mqtt.md](docs/zigbee2mqtt.md).

## Segurança

A placa de potência trabalha ligada à rede elétrica (127/220 V). Para medir e gravar, **desligue o interruptor da rede** e alimente só a placa de toque com os 3,3 V do gravador.

## Estrutura

```
Interruptor-Touch-4T-NovaDigital/
├── docs/        fotos, pinagem e datasheets
├── firmware/    firmware alternativo compilado para esta placa
├── tools/       scripts de gravação e backup
└── backup/      dumps da flash original (fora do git, exceto os .sha256)
```
