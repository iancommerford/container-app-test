from fastapi import FastAPI
from scipy.optimize import minimize_scalar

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

@app.get("/export-csv")
def export_csv(type: str = "All"):
    conn = pyodbc.connect(CONN_STR)
    # Query Azure SQL using the selected filter
    ...
