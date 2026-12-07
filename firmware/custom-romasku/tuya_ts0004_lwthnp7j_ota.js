// Libera o OTA só no interruptor Nova Digital TS0004 (_TZ3000_lwthnp7j) que ainda
// roda o firmware de fábrica da Tuya. É a definição nativa do Zigbee2MQTT
// ("Smart light switch - 4 gang with neutral wire") com ota: true, presa a este
// fabricante por fingerprint. Os outros modelos Tuya, como as tomadas TS011F,
// continuam com a definição nativa.
//
// Versão enxuta do tuya_with_ota.js do romasku, que liga o OTA em dezenas de modelos.
let tuya = require("zigbee-herdsman-converters/devices/tuya");
tuya = tuya.definitions ?? tuya;

const base = tuya.find(
    (d) => d.model === "TS0004" && d.description === "Smart light switch - 4 gang with neutral wire",
);
if (!base) {
    throw new Error("definição nativa TS0004 não encontrada");
}

const {zigbeeModel, fingerprint, whiteLabel, ...rest} = base;

module.exports = [
    {
        ...rest,
        fingerprint: [{modelID: "TS0004", manufacturerName: "_TZ3000_lwthnp7j"}],
        ota: true,
    },
];
