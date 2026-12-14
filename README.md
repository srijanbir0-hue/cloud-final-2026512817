# Cloud Final: SenseCloud Scenario S12 (Pharmacy Storage)

## 1. Student information
- Name: Bir Srijan
- Student ID: 2026512817
- Scenario: S12
- Customer: Pharmacy storeroom (keep medicines below 25 °C)

## 2. Architecture
ESP32-S3 + DHT22 (Wokwi) → Azure IoT Hub → (event-route, IoT Hub built-in Event Hub-compatible endpoint) → processTelemetry (Function) → Cosmos DB → getReadings (HTTP Function) → Dashboard
IoT Hub → (archive-route) → Blob Storage
Event Grid → Logic App → Gmail SMTP (email alert)
Azure Monitor → silent-device alert email

Note: The Event Hub trigger reads from the IoT Hub built-in Event Hub-compatible endpoint. No separate Event Hub namespace was created in resource group rg-s12-pharmacy.

## 3. Resource inventory
| Name | Type | Tier | Region | Tags |
|---|---|---|---|---|
| iothub-s12-2026512817 | IoT Hub | F1 | Korea Central | course=cloud-final, scenario=S12 |
| rgs12pharmacy9803 | Storage (Blob) | Standard LRS | UAE North | course=cloud-final, scenario=S12 |
| (no separate namespace) | Event Hub (via IoT Hub built-in endpoint) | Uses IoT Hub endpoint | Korea Central (IoT Hub region) | course=cloud-final, scenario=S12 |
| func-s12-2026512817 | Function App | Flex Consumption | UAE North | course=cloud-final, scenario=S12 |
| cosmos-s12-2026512817 | Cosmos DB | Provisioned throughput (free tier not used) | Korea Central | course=cloud-final, scenario=S12 |
| la-s12-alert-2026512817 | Logic App | Consumption | Korea Central | course=cloud-final, scenario=S12 |

Notes:
- The Function App and Storage account are in UAE North. The IoT Hub, Cosmos DB, and Logic App are in Korea Central. Both regions are in the same resource group.
- The Logic App tier is listed as Consumption from the original plan; verify in Portal before final submission.
- The IoT Hub tier F1 is from the original plan; verify in Portal before final submission.

## 4. Derived metric
Humidex:
e = 6.112 × 10^(7.5 × T / (237.7 + T)) × RH / 100
humidex = T + 0.5555 × (e − 10), rounded to 2 decimals.

Status: < 20 COOL, 20 to < 30 NORMAL, ≥ 30 HOT.

| Test vector | T (°C) | RH (%) | Expected | Result | Status | Alert |
|---|---|---|---|---|---|---|
| 1 | 22 | 50 | 23.78 | 23.78 | NORMAL | No |
| 2 | 27 | 60 | 33.30 | 33.30 | HOT | Yes |
| 3 | 26 | 65 | 32.56 | 32.56 | HOT | Yes |

Test vector 3 (26 °C / 65 %) is the Wokwi fallback/test value used in the end-to-end pipeline run. It is not a DHT22 sensor reading (see Problem 1).

## 5. Extension
Not yet implemented. (Planned: C3 or C4. This section will be updated when the extension is complete.)

## 6. Problems and solutions
1. DHT22 read failure in Wokwi (RAW nan): The DHT22 returned nan repeatedly in the Wokwi simulator. Wiring was checked (VCC to 3V3, SDA to GPIO4, GND to GND), the sketch used DHTPIN 4 and DHTTYPE DHT22, and dht.begin() plus a retry loop were added. The sensor still returned nan. Because of this, the firmware sends a fallback test value of 26.0 °C / 65.0 % when the read fails. The 26.0 / 65.0 values in the dashboard and Cosmos DB come from this fallback, not from the DHT22.
2. IoT Hub hostname duplicated `.azure-devices.net`: corrected to the Portal hostname; MQTT connected.
3. Gmail connector 403: switched to Gmail SMTP in Logic App.
4. Cosmos DB query returned old readings: The API sorted with `ORDER BY c.timestamp DESC`, but timestamps were stored as a mix of strings and numbers, so the newest rows were not returned. The query was changed to `ORDER BY c._ts DESC`, and the API then returned the latest rows.
5. Dashboard timestamp display: Numeric Unix timestamps were not parsed correctly. `parseTs` and `formatTs` were changed to handle both numeric and string timestamps, and the dashboard then showed the latest values.

## 7. Demo video
Demo video: https://drive.google.com/file/d/1TGvAIjjMKpWdua8fWhoKDWPLgixuR8YB/view?usp=drivesdk

## Known limitations
- Dashboard uses HTTP polling every 5 seconds (readings) and 1 second (clock/timer), not SignalR.
- The DHT22 did not return valid readings in Wokwi. The 26.0 / 65.0 values are fallback/test data. curl and the Wokwi fallback were used to test the pipeline end to end.
- Dashboard summary (last 20 records) can include earlier 22 °C test readings and 26 °C fallback readings.
- The Blob archive route and the silent-device alert (Azure Monitor, 10-minute no-telemetry test) are not yet verified.
- An alert email screenshot was captured, but Logic App run history success has not yet been separately verified.
- Logic App HOT email threshold is temperature > 25 °C. A negative test (22 °C should not send email) is not yet verified.