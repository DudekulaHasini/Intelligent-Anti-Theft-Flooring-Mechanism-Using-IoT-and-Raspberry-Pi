from flask import Flask, request

app = Flask(__name__)

latest = {
    "temp": "0",
    "hum": "0",
    "vib": "0",
    "count": "0",
    "status": "WAITING"
}

# ---------------- UPDATE DATA ----------------
@app.route('/update')
def update():
    global latest

    latest["temp"] = request.args.get("temp", "0")
    latest["hum"] = request.args.get("hum", "0")
    latest["vib"] = request.args.get("vib", "0")
    latest["count"] = request.args.get("count", "0")
    latest["status"] = request.args.get("status", "SAFE")

    print("LIVE:", latest)
    return "OK"

# ---------------- DASHBOARD ----------------
@app.route('/')
def home():
    return f"""
    <html>
    <head>
    <title>IoT Dashboard</title>

    <style>
        body {{
            margin: 0;
            font-family: Arial;
            background: #0f172a;
            color: white;
            text-align: center;
        }}

        h1 {{
            padding: 20px;
        }}

        .container {{
            display: flex;
            justify-content: center;
            flex-wrap: wrap;
        }}

        .card {{
            width: 180px;
            margin: 15px;
            padding: 20px;
            border-radius: 12px;
            color: white;
            font-size: 18px;
            font-weight: bold;
            box-shadow: 0 4px 10px rgba(0,0,0,0.3);
        }}

        .temp {{ background: #ef4444; }}
        .hum {{ background: #3b82f6; }}
        .vib {{ background: #f59e0b; }}
        .count {{ background: #10b981; }}

        .status {{
            margin-top: 20px;
            padding: 20px;
            font-size: 22px;
            background: #6366f1;
            border-radius: 12px;
            width: 60%;
            margin-left: auto;
            margin-right: auto;
        }}
    </style>

    </head>

    <body>

    <h1>SMART HOME SECUIRTY IOT SYSTEM DASHBOARD</h1>

    <div class="container">
        <div class="card temp">Temperature<br>{latest['temp']} °C</div>
        <div class="card hum">Humidity<br>{latest['hum']} %</div>
        <div class="card vib">Vibration<br>{latest['vib']}</div>
        <div class="card count">Count<br>{latest['count']}</div>
    </div>

    <div class="status">
        STATUS: {latest['status']}
    </div>

    <script>
        setTimeout(() => location.reload(), 1000);
    </script>

    </body>
    </html>
    """

app.run(host="0.0.0.0", port=5000)