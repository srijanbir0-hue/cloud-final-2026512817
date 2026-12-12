# S12 Pharmacy Monitoring

Azure-based pharmacy temperature and humidity monitoring pipeline.

## Architecture

Device (`device.py`) → Azure IoT Hub → Event Hub → Azure Function `processTelemetry` → Cosmos DB → `getReadings` HTTP API → `dashboard.html`

- IoT Hub routes: `event-route` (Event Hub) and `archive-route` (Blob storage)
- Function App: `func-s12-2026512817`, Resource Group: `rg-s12-pharmacy`

## Business rules

- Humidex (2 decimal places): below 20 = COOL, 20 to below 30 = NORMAL, 30 or above = HOT
- Example: 22 °C / 50 % → 23.78 NORMAL; 27 °C / 60 % → 33.30 HOT
- Temperature above 25 °C triggers an email alert (planned via Event Grid / Logic App)
- No telemetry for 10 minutes triggers a silent-device alert (planned via Azure Monitor)

## Dashboard

`dashboard.html` reads from `getReadings` every 5 seconds. Elapsed time since the last reading updates every second and turns red after 120 seconds.

Note: the current dashboard uses polling, not SignalR.

## Device

Device ID: `s12-2026512817`. Telemetry interval: 45 seconds. Scenario: `"S12"`.

The Wokwi DHT22 sensor failed during testing, so the final data comes from the device telemetry script.

## Setup (secrets not included)

1. Create `local.settings.json` locally. It is ignored by Git and must not be committed.
2. Add the required settings: `COSMOS_ENDPOINT`, `COSMOS_KEY`, `COSMOS_DB`, `COSMOS_CONTAINER`, and the IoT Hub / Event Hub connection values.
3. Install dependencies: `pip install -r requirements.txt`
4. Deploy with Azure Functions Core Tools.
