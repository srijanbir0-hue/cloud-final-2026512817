import json
import logging
import os
import uuid
from datetime import datetime, timezone

import azure.functions as func
from azure.cosmos import CosmosClient


# ==========================================
# 1. APPLICATION CONFIGURATION
# ==========================================

app = func.FunctionApp()

DEVICE_ID = os.environ.get(
    "DEVICE_ID", "s12-2026512817"
)

COSMOS_ENDPOINT = os.environ.get("COSMOS_ENDPOINT", "")
COSMOS_KEY = os.environ.get("COSMOS_KEY", "")
COSMOS_DB = os.environ.get("COSMOS_DB", "PharmacyDB")
COSMOS_CONTAINER = os.environ.get("COSMOS_CONTAINER", "Telemetry")

_container = None


# ==========================================
# 2. COSMOS DB CONNECTION
# ==========================================

def get_container():
    global _container

    if _container is None:

        if not COSMOS_ENDPOINT or not COSMOS_KEY:
            raise ValueError(
                "Missing COSMOS_ENDPOINT or COSMOS_KEY"
            )

        client = CosmosClient(
            COSMOS_ENDPOINT,
            credential=COSMOS_KEY
        )

        database = client.get_database_client(COSMOS_DB)

        _container = database.get_container_client(
            COSMOS_CONTAINER
        )

    return _container


# ==========================================
# 3. HUMIDEX CALCULATION - SCENARIO S12
# ==========================================

def calculate_humidex(temp_c, humidity):

    e = (
        6.112
        * (10 ** ((7.5 * temp_c) / (237.7 + temp_c)))
        * humidity / 100
    )

    humidex = temp_c + 0.5555 * (e - 10)

    return round(humidex, 2)


# ==========================================
# 4. STATUS DETERMINATION
# ==========================================

def determine_status(humidex):

    if humidex < 20:
        return "COOL"

    elif humidex < 30:
        return "NORMAL"

    else:
        return "HOT"


# ==========================================
# 5. AZURE IOT HUB EVENT PROCESSOR
# ==========================================

@app.event_hub_message_trigger(
    arg_name="azeventhub",
    event_hub_name="iothub-ehub-iothub-s12-58410533-174181203c",
    connection="IOTHUB_EVENTHUB_CONNECTION",
)
def processTelemetry(
    azeventhub: func.EventHubEvent
):

    raw_body = azeventhub.get_body().decode("utf-8")

    logging.info(
        "Received telemetry: %s", raw_body
    )

    # Parse JSON
    try:
        payload = json.loads(raw_body)

    except json.JSONDecodeError:
        logging.warning("Invalid JSON received")
        return

    # Device verification
    metadata = azeventhub.iothub_metadata or {}

    dev_id = (
        payload.get("deviceId")
        or metadata.get("connection-device-id")
        or DEVICE_ID
    )

    if DEVICE_ID and dev_id != DEVICE_ID:
        logging.info("Skipping device: %s", dev_id)
        return

    # Scenario verification
    if payload.get("scenario") != "S12":
        logging.warning("Invalid scenario received")
        return

    # Read sensor data
    temp = payload.get("temperature")
    humidity = payload.get("humidity")

    if temp is None or humidity is None:
        logging.warning("Missing sensor readings")
        return

    temp_val = float(temp)
    hum_val = float(humidity)

    # Calculate Humidex
    humidex_val = calculate_humidex(
        temp_val,
        hum_val
    )

    # Determine status from rounded Humidex
    status_val = determine_status(humidex_val)

    # Create Cosmos DB document
    doc = {
        "id": str(uuid.uuid4()),
        "deviceId": dev_id,
        "scenario": "S12",
        "temperature": temp_val,
        "humidity": hum_val,
        "humidex": humidex_val,
        "status": status_val,
        "timestamp": (
            payload.get("timestamp")
            or datetime.now(timezone.utc).isoformat()
        )
    }

    # Save to Cosmos DB
    container = get_container()

    container.create_item(body=doc)

    logging.info(
        "Saved to Cosmos DB: %s",
        json.dumps(doc)
    )


# ==========================================
# 6. READINGS HTTP API
# ==========================================

@app.route(
    route="readings",
    methods=["GET"],
    auth_level=func.AuthLevel.ANONYMOUS,
)
def getReadings(
    req: func.HttpRequest
) -> func.HttpResponse:

    headers = {"Access-Control-Allow-Origin": "*"}

    try:
        limit = int(req.params.get("limit", "20"))
    except ValueError:
        limit = 20

    limit = max(1, min(limit, 100))

    try:
        container = get_container()

        query = (
            f"SELECT TOP {limit} * FROM c "
            "ORDER BY c.timestamp DESC"
        )

        items = list(
            container.query_items(
                query=query,
                enable_cross_partition_query=True
            )
        )

        for item in items:
            item.pop("_rid", None)
            item.pop("_self", None)
            item.pop("_etag", None)
            item.pop("_attachments", None)
            item.pop("_ts", None)

        return func.HttpResponse(
            json.dumps(items),
            mimetype="application/json",
            status_code=200,
            headers=headers,
        )

    except Exception as e:
        logging.exception("getReadings failed")

        return func.HttpResponse(
            json.dumps({"error": str(e)}),
            mimetype="application/json",
            status_code=500,
            headers=headers,
        )


# ==========================================
# 7. TEST VECTORS
# ==========================================

if __name__ == "__main__":

    test_vectors = [
        (22, 50, 23.78, "NORMAL"),
        (27, 60, 33.30, "HOT")
    ]

    print("Scenario S12 - Humidex Test")

    for temp, humidity, expected_h, expected_s in test_vectors:

        result_h = calculate_humidex(temp, humidity)
        result_s = determine_status(result_h)

        print("--------------------------------")
        print("Temperature:", temp)
        print("Humidity:", humidity)
        print("Humidex:", result_h)
        print("Status:", result_s)

        assert result_h == expected_h
        assert result_s == expected_s

    print("--------------------------------")
    print("All test vectors passed!")