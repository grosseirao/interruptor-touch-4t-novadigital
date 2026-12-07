# Código de terceiros

| Caminho | Origem | Licença | No repositório |
|---|---|---|---|
| `firmware/custom-romasku/` (firmware `.bin`/`.zigbee` e conversores `.js`) | [romasku/tuya-zigbee-switch](https://github.com/romasku/tuya-zigbee-switch), commit `c02f5ff5`, compilado para esta placa | Permissiva, no estilo MIT (arquivo `LICENSE` do projeto) | Sim |
| `tools/telinkdebugger/` | [davidgiven/telinkdebugger](https://github.com/davidgiven/telinkdebugger) | MIT | Não, só o clone local |
| `tools/TlsrComProg825x/` | [pvvx/TlsrComProg825x](https://github.com/pvvx/TlsrComProg825x) | Sem licença declarada | Não, só o clone local |

O `tools/sws-esp32/sws-esp32.ino` é deste projeto. Ele se baseia no protocolo e na temporização do telinkdebugger (MIT), conforme o cabeçalho do arquivo.
