# Cloud Final: SenseCloud Scenario S12 (Pharmacy Storage)

## 1. Student information
- Name: Bir Srijan
- Student ID: 2026512817
- Scenario: S12
- Customer: Pharmacy storeroom (keep medicines below 25 °C)

## 2. Architecture
ESP32-S3 + DHT22 (Wokwi) → Azure IoT Hub → (event-route) Event Hub → processTelemetry (Function) → Cosmos DB → getReadings (HTTP Function) → Dashboard
IoT Hub → (archive-route) → Blob Storage
Event Grid → Logic App → Gmail SMTP (email alert)
Azure Monitor → silent-device alert email

## 3. Resource inventory
| Name | Type | Tier | Region | Tags |
|---|---|---|---|---|
| iothub-s12-2026512817 | IoT Hub | F1 | Korea Central | course=cloud-final, scenario=S12 |
| (fill) | Storage (Blob) | Standard LRS | Korea Central | course=cloud-final, scenario=S12 |
| (fill) | Event Hub namespace | Basic/Standard | Korea Central | course=cloud-final, scenario=S12 |
| func-s12-2026512817 | Function App | Consumption | Korea Central | course=cloud-final, scenario=S12 |
| (fill) | Cosmos DB | Free tier | Korea Central | course=cloud-final, scenario=S12 |
| la-s12-alert-2026512817 | Logic App | Consumption | Korea Central | course=cloud-final, scenario=S12 |

## 4. Derived metric
Humidex:
e = 6.112 × 10^(7.5 × T / (237.7 + T)) × RH / 100
humidex = T + 0.5555 × (e − 10), rounded to 2 decimals.

Status: < 20 COOL, 20 to < 30 NORMAL, ≥ 30 HOT.

| Test vector | T (°C) | RH (%) | Expected | Result | Status | Alert |
|---|---|---|---|---|---|---|
| 1 | 22 | 50 | 23.78 | 23.78 | NORMAL | No |
| 2 | 27 | 60 | 33.30 | 33.30 | HOT | Yes |

## 5. Extension
(C3 or C4 — explain what it does, how, and why.)

## 6. Problems and solutions
1. DHT22 read failure in Wokwi (RAW nan): (describe what was tried)
2. IoT Hub hostname duplicated `.azure-devices.net`: corrected to the Portal hostname; MQTT connected.
3. Gmail connector 403: switched to Gmail SMTP in Logic App.
4. (Add: Python/runtime or Azure CLI issue.)

## 7. Demo video
(unlisted link)

## Known limitations
- Dashboard uses HTTP polling every 5 seconds, not SignalR.
- DHT22 read in Wokwi was not reliable (if still applicable); curl used for pipeline test.
- Archive/silent-device/Event Grid status: (state honestly what was verified).