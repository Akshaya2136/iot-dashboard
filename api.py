from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
import boto3
import time

app = FastAPI()

# Serve static folder
app.mount("/static", StaticFiles(directory="static"), name="static")

# Athena settings
DATABASE = "iot_db"
OUTPUT = "s3://iot-akshaya-2026/athena-results/"
client = boto3.client("athena", region_name="ap-south-2")

def run_query(query):
    try:
        response = client.start_query_execution(
            QueryString=query,
            QueryExecutionContext={'Database': DATABASE},
            ResultConfiguration={'OutputLocation': OUTPUT}
        )
        query_id = response['QueryExecutionId']

        # Wait for query completion
        while True:
            result = client.get_query_execution(QueryExecutionId=query_id)
            status = result['QueryExecution']['Status']['State']
            if status in ['SUCCEEDED', 'FAILED', 'CANCELLED']:
                break
            time.sleep(1)

        if status != 'SUCCEEDED':
            reason = result['QueryExecution']['Status'].get('StateChangeReason', 'No reason')
            return {"error": "Query failed", "state": status, "reason": reason}

        result = client.get_query_results(QueryExecutionId=query_id)
        rows = result['ResultSet']['Rows']
        headers = [col['VarCharValue'] for col in rows[0]['Data']]
        data = []
        for row in rows[1:]:
            values = [col.get('VarCharValue', None) for col in row['Data']]
            data.append(dict(zip(headers, values)))
        return data

    except Exception as e:
        return {"error": str(e)}

# Serve index.html
@app.get("/")
def home():
    return FileResponse("static/index.html")

# Latest 5 records
@app.get("/latest")
def latest():
    query = "SELECT * FROM processed_data1 ORDER BY timestamp DESC LIMIT 5"
    return JSONResponse(run_query(query))

# Average temperature
@app.get("/average-temperature")
def avg_temp():
    query = "SELECT AVG(temperature) AS avg_temperature FROM processed_data1"
    return JSONResponse(run_query(query))

# Maximum humidity
@app.get("/max-humidity")
def max_humidity():
    query = "SELECT MAX(humidity) AS max_humidity FROM processed_data1"
    return JSONResponse(run_query(query))
