# O que este projeto aplicou no Zigbee2MQTT da casa

Registro de tudo o que foi colocado no Zigbee2MQTT por causa do interruptor. Cada item tem o comando para aplicar de novo e para desfazer. As mudanças foram feitas pela API MQTT do Zigbee2MQTT, sem acesso de root. A instância é o Zigbee2MQTT 2.14.2 em Docker (`zigbee2mqtt-coex`) no host do Home Assistant, com o coordenador no [hub Zigbee](../../Hub-Zigbee-JM-SMWG01/README.md).

Os tópicos ficam sob `zigbee2mqtt/bridge/request/…`. A resposta chega no mesmo caminho em `…/response/…`.

## Obrigatório para o firmware customizado funcionar

1. **O script `switch_novadigital.js` carregado como conversor externo.** Sem ele, o Zigbee2MQTT trata o interruptor convertido como "Generated support" e manda os comandos para o endpoint 1, que passou a ser a tecla 1. Os relés não respondem ("Delivery failed"), e as opções do firmware (`switch_N_relay_mode`, modo *detached*, clique longo) não aparecem.
2. **`advanced.enable_external_js: true`**, para o Zigbee2MQTT carregar conversores em JavaScript. Na instância da casa, ele já está ligado.
3. Depois de carregar o script: **Interview** e **Reconfigure** em cada interruptor convertido.

Em 07/12/2026, os dois scripts carregados no Zigbee2MQTT (`zigbee2mqtt/bridge/converters`) eram idênticos aos arquivos deste repositório.

## Situação em 07/12/2026

| IEEE | Modelo no Z2M | Firmware | OTA |
|---|---|---|---|
| `0xa4c138ebebba930f` | `TS0004-NDT` | romasku 1.1.3‑c02f5ff5 | Sem atualização (versão `0xFFFFFFFF`) |
| `0xa4c138fd379d2aed` | `TS0004-NDT` | romasku 1.1.3‑c02f5ff5 | Sem atualização |
| `0xa4c138d063b6c197` | `TS0004-NDT` | romasku 1.1.3‑c02f5ff5 | Sem atualização |
| `0xa4c1382a73b8da72` | `TS0004` | Tuya de fábrica | Oferece o `-from_tuya.zigbee`, não instalado |

## Conversores externos

### `switch_novadigital.js` (02/12/2026)

Definição `TS0004-NDT` gerada pelo romasku, só para este modelo. Sem ela, o Z2M usa "Generated support" e manda os comandos de relé para o endpoint errado: os relés ficam nos endpoints 5 a 8.

- Aplicar: `converter/save` com `{"name": "switch_novadigital.js", "code": <conteúdo do arquivo>}`. Depois, **Interview** e **Reconfigure** nos interruptores.
- Desfazer: `converter/remove` com `{"name": "switch_novadigital.js"}`.

### `tuya_ts0004_lwthnp7j_ota.js` (07/12/2026)

Libera o OTA no interruptor que ainda roda o firmware da Tuya. É a definição nativa `TS0004` ("Smart light switch - 4 gang with neutral wire") com `ota: true`, presa ao fabricante `_TZ3000_lwthnp7j` por fingerprint. Substitui o `tuya_with_ota.js` do romasku, que liga o OTA em dezenas de modelos Tuya, inclusive tomadas.

- Aplicar: `converter/save` com `{"name": "tuya_ts0004_lwthnp7j_ota.js", "code": <conteúdo do arquivo>}`. Não precisa reiniciar.
- Desfazer: `converter/remove` com `{"name": "tuya_ts0004_lwthnp7j_ota.js"}`.
- Verificar: `device/ota_update/check` com `{"id": "0xa4c1382a73b8da72"}` deve responder `update_available: true` com o `-from_tuya.zigbee`.

Os arquivos ficam em [firmware/custom-romasku](../firmware/custom-romasku/). Para enviar um arquivo pela API, gere o JSON com o código numa string e publique com `mosquitto_pub -f`.

## Índice OTA (07/12/2026)

```yaml
ota:
  zigbee_ota_override_index_location: https://raw.githubusercontent.com/grosseirao/interruptor-touch-4t-novadigital/main/firmware/custom-romasku/index-novadigital-github.json
```

- Aplicar: `options` com `{"options":{"ota":{"zigbee_ota_override_index_location":"<URL acima>"}}}`. A resposta traz `restart_required: true`, e depois vem `restart` com `{}`. Com o adaptador `ember`, o Z2M voltou em cerca de 6 s.
- Desfazer: `options` com `{"options":{"ota":{"zigbee_ota_override_index_location":null}}}` e `restart`.
- O índice só oferece imagens para `_TZ3000_lwthnp7j` e `lwthnp7j`. Os outros aparelhos continuam usando só o índice oficial.

## Cuidados

- A conversão de fábrica para o romasku **não tem volta por OTA**. Voltar ao firmware da Tuya só é possível pelo fio SWS, com o `backup/ztu-firmware-original-1MB.bin`.
- Depois da conversão, o aparelho reaparece como `TS0004-NDT`. Faça **Interview** e **Reconfigure**.
- Os interruptores convertidos mostram a versão `0xFFFFFFFF`. Para instalar uma build nova, marque **Downgrade** na tela de OTA.
