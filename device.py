
import os
import json
import time
from datetime import datetime, timezone

from azure.iot.device import IoTHubDeviceClient, Message


# ==========================================
# 1. AZURE IOT HUB CONFIGURATION
# ==========================================

CONNECTION_STRING = os.getenv(
    "IOTHUB_DEVICE_CONNECTION_STRING"
)

if not CONNECTION_STRING:
    raise ValueError(
        "IoT Hub connection string missing. "
        "Set IOTHUB_DEVICE_CONNECTION_STRING first."
    )

DEVICE_ID = "s12-2026512817"
SCENARIO = "S12"
INTERVAL = 45  # seconds


# ==========================================
# 2. TEST SENSOR READINGS
# ==========================================

# Simulated temperature and humidity values
readings = [
    (22, 50),
    (27, 60),
    (24, 55),
    (26, 65)
]


# ==========================================
# 3. CREATE IOT HUB CLIENT
# ==========================================

client = IoTHubDeviceClient.create_from_connection_string(
    CONNECTION_STRING
)


# ==========================================
# 4. SEND TELEMETRY
# ==========================================

def send_telemetry(temp, hum):

    payload = {
        "deviceId": DEVICE_ID,
        "scenario": SCENARIO,
        "temperature": temp,
        "humidity": hum,
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat()
    }

    message = Message(json.dumps(payload))

    message.content_type = "application/json"
    message.content_encoding = "utf-8"

    client.send_message(message)

    print("Sent:", json.dumps(payload))


# ==========================================
# 5. MAIN PROGRAM
# ==========================================

def main():

    print("Connecting to Azure IoT Hub...")

    client.connect()

    print("Connected successfully!")
    print("Device ID:", DEVICE_ID)
    print("Scenario:", SCENARIO)
    print("Sending interval:", INTERVAL, "seconds")

    index = 0

    try:

        while True:

            temp, hum = readings[
                index % len(readings)
            ]

            send_telemetry(temp, hum)

            index += 1

            time.sleep(INTERVAL)

    except KeyboardInterrupt:

        print("\nStopping device...")

    finally:

        client.shutdown()

        print("IoT Hub connection closed.")


# ==========================================
# 6. START PROGRAM
# ==========================================

if __name__ == "__main__":
    main()
