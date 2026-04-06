import boto3
import json
import time
import random

kinesis = boto3.client("kinesis", region_name="ap-south-2")
stream_name = "iot-stream1"

print("Sending data to Kinesis... Press CTRL+C to stop")

while True:
    try:
        data = {
            "device_id": "sensor_1",
            "temperature": random.randint(20, 35),
            "humidity": random.randint(40, 80),
            "timestamp": int(time.time())
        }

        # Add newline at the end of each JSON record
        kinesis.put_record(
            StreamName=stream_name,
            Data=(json.dumps(data) + "\n"),  # <-- important!
            PartitionKey="key1"
        )

        print("Sent:", data)
        time.sleep(2)

    except Exception as e:
        print("Error:", e)
        break
