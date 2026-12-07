# Dump e gravação do ZTU com o ESP32-S3

O TLSR8258 é lido e gravado pelo pino **SWS** (Single Wire Slave). O gravador é um ESP32-S3 com o firmware [tools/sws-esp32](../tools/sws-esp32/sws-esp32.ino). Ele gera e lê o protocolo SWS direto no pino e acessa a flash pelo controlador SPI do próprio TLSR8258, sem carregar nenhum programa no alvo.

O firmware é baseado no protocolo e nos tempos do [telinkdebugger](https://github.com/davidgiven/telinkdebugger) de David Given (MIT), adaptado para endereços de 24 bits (TLSR825x) e reescrito em bit-bang para o ESP32.

![Ligação ESP32-S3 → ZTU](ligacao-dump.svg)

## Ligação

| ESP32-S3 (DevKitC-1) | ZTU / placa |
|---|---|
| **3V3** | A5 (VCC, = pino 14) |
| **GPIO4** | pino 4 (SWS) |
| **GPIO5** | pino 18 (RST) |
| **GND** | A4 (GND, = pino 13) |

- Fios diretos, **sem resistor**.
- Use o **3V3** do ESP32, **nunca o 5V**.
- Interruptor desligado da rede e placa de toque separada da placa de potência.
- O ESP32 fica ligado ao PC pela porta **COM** (CH343), que neste PC aparece como COM13.
- Os mesmos quatro fios servem para gravar a flash depois.

## Gravar o firmware no ESP32

Com o Arduino IDE 2 instalado (core `esp32` 3.3.8):

```powershell
$cli = "C:\Program Files\Arduino IDE\resources\app\lib\backend\resources\arduino-cli.exe"
& $cli compile --fqbn esp32:esp32:esp32s3 tools\sws-esp32
& $cli upload  --fqbn esp32:esp32:esp32s3 -p COM13 tools\sws-esp32
```

## Dump

```powershell
python tools\sws_dump.py --port COM13 info
python tools\sws_dump.py --port COM13 dump
```

- `info`: reinicia e para o chip, mostra o SOC ID, o JEDEC da flash e os primeiros bytes.
- `dump`: lê 1 MB **duas vezes**, compara os SHA-256 e só então grava `backup/ztu-firmware-original-1MB.bin` e o `.sha256`.
- `diag`: mostra os tempos brutos de uma leitura SWS, para ajuste se a comunicação falhar.
- `--lento`: lê byte a byte (comando `F`, ~1,5 KB/s). O padrão é o modo automático do SPI (comando `A`, ~16 KB/s, 1 MB em ~1 min). Os dois modos geraram o mesmo SHA-256.

### Ajustes que fizeram funcionar

- Bits do ESP32 de 4 µs (unidade de 0,8 µs).
- Velocidade do SWS do alvo, no registrador `0xb2`, em `0x0c`. O padrão `0x05` gera pulsos de 0,2 µs e perde bits "1". De `0x08` a `0x20` a leitura funcionou sem erros.
- O `init` reinicia e para o chip e tenta ler o SOC ID (`0x5562`) até 8 vezes, porque logo após o reset a resposta é instável.

### Resultado

`backup/ztu-firmware-original-1MB.bin`, SHA-256 `6cebf1e04c05561326dd73a4e854c65a2b7be44d8022529811f5b1de2123134e`. Análise em [firmware-original.md](firmware-original.md).

## Por que não o FT232RL

A primeira tentativa usou o [TlsrComProg825x](https://github.com/pvvx/TlsrComProg825x), que simula o SWS pela UART de um adaptador USB-serial. Com o FT232RL o chip respondia no SWS, mas o floader nunca respondia. O autor da ferramenta explica no [issue #2 do TLSRPGM](https://github.com/pvvx/TLSRPGM/issues/2) que adaptadores FTDI não funcionam com essa emulação, porque filtram os caracteres UART inválidos. Ele recomenda adaptadores chineses (CH340 e similares).

Durante essa tentativa também ficou registrado que o floader do pvvx usa **PA0 (pino 6)** como RX e **PB1 (pino 15)** como TX, e não o RX padrão do módulo (pino 16).
