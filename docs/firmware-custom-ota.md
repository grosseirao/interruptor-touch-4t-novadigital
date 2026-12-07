# Firmware alternativo por OTA

Troca do firmware de fábrica pelo [romasku/tuya-zigbee-switch](https://github.com/romasku/tuya-zigbee-switch), versão 1.1.3, **compilado para esta placa**. Com ele, as teclas podem funcionar soltas dos relés (modo *detached*), mandar clique longo, fazer *binding* direto com outros aparelhos Zigbee etc.

## A build

Este modelo (`_TZ3000_lwthnp7j`) não está na lista do projeto. Por isso foi criada uma entrada própria no `device_db.yaml` dele ([device_db-entry.patch](../firmware/custom-romasku/device_db-entry.patch)), e o firmware foi compilado no WSL (Ubuntu 24.04) a partir do commit `c02f5ff5`.

| Campo | Valor |
|---|---|
| Nome da build | `SWITCH_NOVADIGITAL_TOUCH_TS0004` |
| Tipo | router (precisa de neutro) |
| Fabricante / modelo no Zigbee | `lwthnp7j` / `TS0004-NDT` |
| Tipo de imagem OTA | `47119` (nas atualizações seguintes) |
| String de configuração | `lwthnp7j;TS0004-NDT;LA0i;SB6u;RB5;ID3i;SC1u;RB4;ID7i;SC4u;RD2;IC0i;SA1u;RC3;IC2i;M;` |

| Parte da string | Significado |
|---|---|
| `LA0i` | backlight no PA0, aceso em nível baixo, usado como LED de rede |
| `SB6u;RB5;ID3i` | tecla 1 (PB6, pull-up) → relé 1 (PB5) → LED 1 (PD3, aceso em baixo) |
| `SC1u;RB4;ID7i` | tecla 2 (PC1) → relé 2 (PB4) → LED 2 (PD7) |
| `SC4u;RD2;IC0i` | tecla 3 (PC4) → relé 3 (PD2) → LED 3 (PC0) |
| `SA1u;RC3;IC2i` | tecla 4 (PA1) → relé 4 (PC3) → LED 4 (PC2) |
| `M` | teclas no modo momentâneo (botão) |

**Confirmação independente:** o interruptor Nova Digital de 3 teclas (`SWITCH_NOVADIGITAL_TS0003`, `_TZ3000_785olaiq`), já suportado pelo projeto, usa exatamente `SB6u;RB5;ID3i;SC1u;RB4;ID7i;SC4u;RD2;IC0i` nas três primeiras teclas. Esta placa é da mesma família, com a 4ª tecla e o backlight a mais.

## Arquivos (`firmware/custom-romasku/`)

| Arquivo | Uso |
|---|---|
| `tlc_switch-1.1.3-c02f5ff5-from_tuya.zigbee` | OTA de conversão: cabeçalho com tipo `54179` e fabricante `4417`, os mesmos do firmware de fábrica (conferidos em `0x50048` do dump), versão `0xFFFFFFFF` |
| `tlc_switch-1.1.3-c02f5ff5.zigbee` | OTA das reinstalações seguintes (tipo `47119`) |
| `tlc_switch-1.1.3-c02f5ff5.bin` | imagem para gravar por fio, se um dia for preciso |
| `index-novadigital.json` | índice OTA local: só oferece o firmware para `_TZ3000_lwthnp7j` / `lwthnp7j` |
| `tuya_with_ota.js` | conversor do romasku que libera o OTA em dezenas de modelos Tuya (não usado na casa) |
| `tuya_ts0004_lwthnp7j_ota.js` | conversor enxuto que libera o OTA só no TS0004 `_TZ3000_lwthnp7j` de fábrica |
| `switch_custom.js` | conversor gerado com o modelo `TS0004-NDT` |
| `device_db-entry.patch` | a entrada nova, para recompilar ou mandar como PR |

SHA-256:
```
d887e0a8b637a43b8ebd4c564599fb6c99c892304ae3e9d493a89248ad953a0f  tlc_switch-1.1.3-c02f5ff5-from_tuya.zigbee
f70affa3c6a9878fe93963de63a1667bf2a970c938fae4949ffaa04127ef80d7  tlc_switch-1.1.3-c02f5ff5.zigbee
831b323fc1a594a05d79422b89430e34b278986bcbeb0cea4031b0760fb22c77  tlc_switch-1.1.3-c02f5ff5.bin
```

## Índice OTA pelo GitHub

O que está aplicado no Zigbee2MQTT da casa, com os comandos para refazer e desfazer, fica em [zigbee2mqtt.md](zigbee2mqtt.md).


O [index-novadigital-github.json](../firmware/custom-romasku/index-novadigital-github.json) traz as mesmas entradas do índice local, mas com URLs completas para as imagens neste repositório. Com ele, o Zigbee2MQTT baixa o índice e o firmware pela internet, sem copiar arquivos para a pasta de dados:

```yaml
ota:
  zigbee_ota_override_index_location: https://raw.githubusercontent.com/grosseirao/interruptor-touch-4t-novadigital/main/firmware/custom-romasku/index-novadigital-github.json
```

A mesma opção pode ser mudada pela API, sem acesso de root: publique em `zigbee2mqtt/bridge/request/options` a mensagem `{"options":{"ota":{"zigbee_ota_override_index_location":"<URL acima>"}}}` e reinicie o Zigbee2MQTT.

O `.gitattributes` marca `.zigbee` e `.bin` como binários, para o Git não alterar os bytes que o SHA‑512 do índice confere.

## O que precisa

- Zigbee2MQTT com um coordenador (dongle Sonoff, SMLight etc.).
- O interruptor pareado no Zigbee2MQTT, ainda com o firmware de fábrica, **ligado na rede elétrica com neutro** (a build é router).
- O backup `backup/ztu-firmware-original-1MB.bin` guardado. Não há OTA de volta para o firmware da Tuya: a volta é pelo fio SWS, e o gravador ainda só lê.

## Passo a passo

1. **Conversores:** copie `tuya_with_ota.js` e `switch_custom.js` para a pasta `external_converters/` dentro da pasta de dados do Zigbee2MQTT.
2. **Índice e firmware:** copie `index-novadigital.json` e os dois arquivos `.zigbee` para a pasta de dados do Zigbee2MQTT (a mesma do `configuration.yaml`).
3. Aponte o índice em **Configurações → OTA updates → OTA index override file name** = `index-novadigital.json`, ou no `configuration.yaml`:
   ```yaml
   ota:
     zigbee_ota_override_index_location: index-novadigital.json
   ```
4. **Reinicie** o Zigbee2MQTT.
5. Deixe o interruptor **perto do coordenador**.
6. Na aba **OTA**, clique em **Check for updates** no interruptor. Deve aparecer a atualização.
7. Clique em **Update**. Demora alguns minutos. A barra pode parar em 100%: é normal.
8. **Permit join**. O backlight pisca enquanto ele procura a rede.
9. Depois que ele entrar, faça **Interview** e **Reconfigure**. Ele deve aparecer como `TS0004-NDT`, fabricante `Tuya-custom`.

## Instalação feita (02/12/2026)

- OTA pela tela **OTA → Custom firmware** do aparelho no Zigbee2MQTT, enviando o `-from_tuya.zigbee`. Não precisou de índice nem de mexer no `configuration.yaml`.
- Resultado: modelo `TS0004-NDT`, fabricante `lwthnp7j`, Firmware ID `1.1.3`. As teclas acionaram os relés logo depois.
- Sem conversor, o Zigbee2MQTT mostra "Generated support" e o comando de relé falha ("Delivery failed"), porque manda para o endpoint 1, que agora é a tecla 1. Os relés ficam nos endpoints 5 a 8.
- O conversor enxuto [`switch_novadigital.js`](../firmware/custom-romasku/switch_novadigital.js) (só a definição `TS0004-NDT`, 26 KB) foi enviado pela API do Zigbee2MQTT (`bridge/request/converter/save`), sem reiniciar. Depois: Interview e Reconfigure.
- Conferido pelo MQTT: `state_relay_0` a `state_relay_3` ligam e desligam os relés 1 a 4. Todas as opções (`switch_N_relay_mode` etc.) aparecem.
- A versão aparece como `4294967295` (`0xFFFFFFFF`), herdada do arquivo de conversão. Para instalar uma build nova depois, marque **Downgrade** na tela de OTA.

## Teclas soltas dos relés

Para cada tecla, mude **switch_N_relay_mode** (N = 0 a 3) para **detached**. A tecla passa a só mandar o evento (`action`) para o Zigbee2MQTT, e o relé fica parado, sendo controlado só pelo Zigbee. Os outros valores escolhem quando o relé muda: `press_start` (ao encostar), `short_press` ou `long_press`. Clique longo e *binding* ficam na mesma tela.

Se alguma tecla, LED ou o backlight não se comportar como esperado, a pinagem pode ser ajustada no campo **device_config** sem regravar nada.

## Recompilar

No WSL, com o projeto em `~/tuya-zigbee-switch` e a entrada já aplicada:

```bash
cd ~/tuya-zigbee-switch && . .venv/bin/activate
export PATH=~/.local/bin:$PATH LD_LIBRARY_PATH=~/.local/root/usr/lib/x86_64-linux-gnu
export BOARD=SWITCH_NOVADIGITAL_TOUCH_TS0004 DEVICE_TYPE=router
make board/build-firmware board/generate-ota-files board/update-indexes tools/update_converters
```

`unzip`, `jq` e `yq` foram instalados só no usuário (`~/.local`, sem sudo); por isso o `PATH` e o `LD_LIBRARY_PATH`.
