from machine import Pin, I2C, ADC
import network
import socket
import time
import dht

# ---------------- WIFI ----------------
ssid = "hasini16"
password = "hasini123"


def lcd_data(char):
    send(ord(char), RS)

def lcd_init():
    time.sleep(0.05)
    #lcd_init()
    lcd_cmd(0x33)
    lcd_cmd(0x32)
    lcd_cmd(0x28)
    lcd_cmd(0x0C)
    lcd_cmd(0x06)
    lcd_cmd(0x01)

def lcd_print(text):
    for c in text:
        lcd_data(c)

def lcd_clear():
    lcd_cmd(0x01)
    time.sleep(0.002)

# ---------------- SENSORS ----------------
dht_sensor = dht.DHT11(Pin(15))
piezo = ADC(Pin(26))
buzzer = Pin(16, Pin.OUT)

# ---------------- SETTINGS ----------------
VIB_THRESHOLD = 7000

vibration_count = 0
last_vibration_time = 0
RESET_TIME = 30

# ---------------- INIT ----------------
lcd_init()

# ---------------- WEB UI ----------------
def web_page(temp, hum, vib, count, status):

    color = "#22c55e"

    if "COUNT" in status:
        color = "#f59e0b"
    if "UNAUTH" in status:
        color = "#ef4444"

    html = """
    <!DOCTYPE html>
    <html>
    <head>
    <title>Security System</title>

    <style>
        body {
            font-family: Arial;
            background: #0f172a;
            color: white;
            text-align: center;
        }

        h1 {
            color: #38bdf8;
        }

        .card {
            display: inline-block;
            background: #1e293b;
            padding: 20px;
            margin: 10px;
            border-radius: 10px;
            width: 180px;
        }

        .alert {
            margin-top: 20px;
            padding: 20px;
            font-size: 22px;
            border-radius: 10px;
            background: """ + color + """;
        }

        .ip {
            color: #94a3b8;
        }
    </style>
    </head>

    <body>

    <h1>Smart Security Dashboard</h1>
    <p class="ip">Device IP: """ + ip + """</p>

    <div class="card">Temperature<br><b>""" + str(temp) + """ C</b></div>
    <div class="card">Humidity<br><b>""" + str(hum) + """ %</b></div>
    <div class="card">Vibration<br><b>""" + str(vib) + """</b></div>
    <div class="card">Count<br><b>""" + str(count) + """</b></div>

    <div class="alert">
        STATUS: """ + status + """
    </div>

    <script>
        setTimeout(function(){
            location.reload();
        }, 1000);
    </script>

    </body>
    </html>
    """

    return html

# ---------------- SERVER ----------------
addr = socket.getaddrinfo('0.0.0.0', 80)[0][-1]
s = socket.socket()
s.bind(addr)
s.listen(1)

print("Web Server Running at http://", ip)

# ---------------- LOOP ----------------
while True:
    try:
        # -------- SENSOR READ --------
        dht_sensor.measure()
        temp = dht_sensor.temperature()
        hum = dht_sensor.humidity()

        vib = piezo.read_u16()
        now = time.time()

        # -------- VIBRATION LOGIC --------
        if vib > VIB_THRESHOLD:
            vibration_count += 1
            last_vibration_time = now

        if now - last_vibration_time > RESET_TIME:
            vibration_count = 0

        # -------- STATUS --------
        if vibration_count == 1:
            status = "COUNT 1"
            buzzer.off()
        elif vibration_count == 2:
            status = "COUNT 2"
            buzzer.off()
        elif vibration_count == 3:
            status = "COUNT 3"
            buzzer.off()
        elif vibration_count > 3:
            status = "UNAUTH DETECTED"
            buzzer.on()
        else:
            status = "SYSTEM SAFE"
            buzzer.off()

        # -------- LCD --------
        lcd_clear()
        lcd_cmd(0x80)
        lcd_print("T:{}C H:{}%".format(temp, hum))
        lcd_cmd(0xC0)
        lcd_print("{} V:{}".format(status, vib))

        # -------- WEB CLIENT --------
        conn, addr = s.accept()
        request = conn.recv(1024)

        response = web_page(temp, hum, vib, vibration_count, status)

        conn.send("HTTP/1.1 200 OK\r\nContent-Type: text/html\r\n\r\n")
        conn.send(response)
        conn.close()

    except:
        lcd_clear()
        lcd_cmd(0x80)
        lcd_print("SYSTEM ERROR")
        lcd_cmd(0xC0)
        lcd_print("CHECK SENSOR")
        buzzer.off()

    time.sleep(1)