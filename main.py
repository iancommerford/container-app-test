import pandas as pd
import pyodbc
import random
from fastapi import FastAPI, File, UploadFile
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
# from scipy.optimize import minimize_scalar

################################
server = "noprtest.database.windows.net"
database = "nopr"
pwd = "Integral01"
sql_username = "CloudSA531ce042"

CONN_STR = (
    "DRIVER={ODBC Driver 18 for SQL Server};"
    "SERVER=tcp:noprtest.database.windows.net,1433;"
    "DATABASE=nopr;"
    f"UID={sql_username};"
    f"PWD={pwd};"
    "Authentication=SqlPassword;"
    "Encrypt=yes;"
    "TrustServerCertificate=no;"
    "Connection Timeout=30;"
)
################################

app = FastAPI()

class InputData(BaseModel):
    outage_id: int

@app.get("/")
def home():
    return {"message": "Hello from Python!"}

@app.get("/calculate")
def calculate():
    result = minimize_scalar(
        lambda x: (x - 5)**2
    )

    return {
        "status": "success",
        "result": result.x
    }

@app.get("/results")
def get_results():
    return {
        "data": [
            {"Bus": 1001, "Voltage": 1.02, "Angle": 10.5},
            {"Bus": 1002, "Voltage": 0.98, "Angle": 8.2},
            {"Bus": 1003, "Voltage": 1.01, "Angle": 9.1}
        ]
    }

@app.get("/planned-outages")
def get_planned_outages():
    conn = pyodbc.connect(CONN_STR)
    cursor = conn.cursor()
    cursor.execute("SELECT TOP 1000 * FROM [planned_outage]")
    rows = cursor.fetchall()
    fields = [
    "id",
    "plan_id",
    "title",
    "description",
    "planned_start",
    "planned_end",
    "actual_start",
    "actual_end",
    "notified"
    ]
    list_results = []
    for row in rows:
        list_results.append(dict(zip(fields,row)))
    # (5, 5, 'circuit breaker', 'general maintenance', datetime.datetime(2029, 7, 1, 9, 0), datetime.datetime(2029, 7, 1, 15, 0), datetime.datetime(2029, 7, 1, 10, 0), datetime.datetime(2029, 7, 1, 14, 0), datetime.datetime(2029, 1, 1, 12, 0))
    return {
        "data": list_results
    }

@app.get("/upload-page", response_class=HTMLResponse)
def upload_page():
    return """
    <html>
    <body>
        <h2>Upload CSV File</h2>
        <form action="/upload-csv"
              method="post"
              enctype="multipart/form-data">
            <input type="file"
                   name="file"
                   accept=".csv"
                   required>
            <br><br>
            <button type="submit">
                Upload CSV
            </button>
        </form>
    </body>
    </html>
    """

# Receive CSV and load into pandas
@app.post("/upload-csv")
def upload_csv(file: UploadFile = File(...)):
    # Read CSV directly into pandas
    df = pd.read_csv(file.file)
    # Process DataFrame
    print(df.head())
    # Return
    return {
        "success": True,
        "rows": len(df)
    }

@app.post("/new-outage")
def new_outage(data: InputData):
    ######## PUT NEW OUTAGE IN #########
    """
    CREATE TABLE [planned_outage] (
      [id] int PRIMARY KEY NOT NULL,
      [annual_maintenance_plan_id] int,
      [title] nvarchar(255),
      [description] nvarchar(255),
      [planned_start] datetime2,
      [planned_end] datetime2,
      [actual_start] datetime2,
      [actual_end] datetime2,
      [notified] datetime2
    )
    """
    id = data.outage_id
    if id == -1:
        id = random.randint(1, 10000)
    plan_id = id
    title="'circuit breaker'"
    description = "'general maintenance'"
    planned_start = "'2029-07-01T09:00:00.00'"
    planned_end = "'2029-07-01T15:00:00.00'"
    actual_start = "'2029-07-01T10:00:00.00'"
    actual_end = "'2029-07-01T14:00:00.00'"
    notified = "'2029-01-01T12:00:00.00'"
    sql_query = f"INSERT [dbo].[planned_outage] ([id],[annual_maintenance_plan_id],[title],[description],[planned_start],[planned_end],[actual_start],[actual_end],[notified]) VALUES ({id},{plan_id},{title},{description},{planned_start},{planned_end},{actual_start},{actual_end},{notified})"
    conn = pyodbc.connect(CONN_STR)
    cursor = conn.cursor()
    try:
        cursor = conn.cursor()
        cursor.execute(sql_query)
        conn.commit()
        print("Success")
    except pyodbc.Error as e:
        print("SQL ERROR:", e)
        conn.rollback()
    conn.close()
