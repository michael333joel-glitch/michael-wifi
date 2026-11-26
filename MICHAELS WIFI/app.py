
from flask import Flask, request, render_template_string
import sqlite3
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "change-this-secret")

VIP_PASSWORD = os.getenv("VIP_PASSWORD", "VIP2026")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "Admin123!")

PACKAGES = {
    "1 Hour": 5,
    "4 Hours": 10,
    "6 Hours": 15,
    "12 Hours": 20,
    "24 Hours": 25,
    "1 Week": 70,
    "1 Month": 300
}

def database():
    return sqlite3.connect("lusakas_wifi.db")

def setup():
    with database() as db:
        db.execute("""
        CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            phone TEXT,
            package TEXT,
            amount INTEGER,
            mpesa_code TEXT UNIQUE,
            status TEXT DEFAULT 'PENDING',
            created TEXT
        )
        """)
        db.execute("""
        CREATE TABLE IF NOT EXISTS vouchers (
            code TEXT PRIMARY KEY,
            package TEXT,
            used INTEGER DEFAULT 0
        )
        """)

setup()

PAGE = """
<!DOCTYPE html>
<html>
<head>
<title>LUSAKA'S WIFI</title>
<meta name="viewport" content="width=device-width, initial-scale=1">

<style>
* {
    box-sizing: border-box;
}

body {
    margin: 0;
    font-family: Arial, sans-serif;
    color: white;
    background:
      radial-gradient(circle at 10% 10%, #123b78 0%, transparent 35%),
      radial-gradient(circle at 90% 20%, #781b36 0%, transparent 35%),
      linear-gradient(135deg, #030817, #10152e, #090b19);
    min-height: 100vh;
    overflow-x: hidden;
}

/* Cracked glass effect */
body:before {
    content: "";
    position: fixed;
    inset: 0;
    pointer-events: none;
    z-index: -1;
    opacity: .35;
    background:
      linear-gradient(125deg, transparent 48%, #329aff 49%, transparent 50%),
      linear-gradient(35deg, transparent 48%, #f43f5e 49%, transparent 50%),
      linear-gradient(155deg, transparent 49%, #4b9dff 50%, transparent 51%),
      linear-gradient(75deg, transparent 49%, #e34c70 50%, transparent 51%);
    background-size: 240px 240px, 310px 310px,
                     370px 370px, 420px 420px;
}

.container {
    width: 95%;
    max-width: 950px;
    margin: auto;
}

header {
    text-align: center;
    padding: 35px 10px;
}

header h1 {
    font-size: clamp(32px, 8vw, 55px);
    color: #60a5fa;
    text-shadow: 0 0 15px #147bff,
                 0 0 30px #ef4444;
    margin-bottom: 5px;
}

header p {
    color: #cbd5e1;
}

.tag {
    display: inline-block;
    border: 1px solid #fb4668;
    color: #ff8298;
    border-radius: 30px;
    padding: 9px 18px;
    background: #401426;
    letter-spacing: 2px;
    font-size: 12px;
}

.section {
    background: rgba(12, 20, 44, .91);
    border: 1px solid #294f88;
    border-radius: 20px;
    padding: 22px;
    margin: 22px 0;
    box-shadow: 0 0 22px rgba(32, 125, 255, .16);
    backdrop-filter: blur(12px);
}

h2 {
    color: #60a5fa;
}

.packages {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(135px, 1fr));
    gap: 13px;
}

.package {
    background: linear-gradient(145deg, #122c56, #25152e);
    border: 1px solid #397bd1;
    padding: 18px 10px;
    border-radius: 15px;
    text-align: center;
    cursor: pointer;
    transition: .25s;
    color: white;
}

.package:nth-child(even) {
    border-color: #ed526f;
}

.package:hover {
    transform: translateY(-5px);
    box-shadow: 0 0 20px #267eff;
}

.package.selected {
    border: 2px solid #ff5477;
    background: linear-gradient(145deg, #174d83, #72243e);
    box-shadow: 0 0 22px #e83d69;
    transform: scale(1.04);
}

.price {
    color: #ff6c8b;
    font-size: 25px;
    font-weight: bold;
    margin: 12px 0;
}

.package p {
    color: #cbd5e1;
    font-size: 12px;
}

input, select {
    width: 100%;
    padding: 14px;
    margin: 9px 0;
    border-radius: 10px;
    border: 1px solid #397bd1;
    background: #0b1530;
    color: white;
    outline: none;
}

input:focus, select:focus {
    border-color: #fb4668;
    box-shadow: 0 0 10px #fb4668;
}

button {
    padding: 14px;
    width: 100%;
    border: none;
    border-radius: 10px;
    color: white;
    font-weight: bold;
    background: linear-gradient(90deg, #1268dc, #d72f56);
    cursor: pointer;
    transition: .25s;
    margin-top: 10px;
}

button:hover {
    transform: scale(1.02);
    box-shadow: 0 0 17px #e83d69;
}

.notice {
    background: #152c4c;
    border-left: 4px solid #fb4668;
    padding: 15px;
    border-radius: 9px;
    margin: 15px 0;
    color: #93c5fd;
}

.support {
    text-align: center;
    color: #ff8198;
    font-size: 20px;
    font-weight: bold;
}

footer {
    text-align: center;
    color: #94a3b8;
    padding: 30px 10px;
}
</style>
</head>

<body>
<div class="container">

<header>
<div class="tag">⚡ PREMIUM WIFI EXPERIENCE ⚡</div>
<h1>📡 LUSAKA'S WIFI</h1>
<p>FAST • AFFORDABLE • UNLIMITED POSSIBILITIES</p>
<p>🔥 CONNECT TO THE FUTURE 🔥</p>
</header>

{% if message %}
<div class="notice">{{ message }}</div>
{% endif %}

<div class="section">
<h2>🌐 CHOOSE YOUR INTERNET PACKAGE</h2>
<p>Tap your preferred package below.</p>

<div class="packages">
{% for name, price in packages.items() %}
<div class="package"
     onclick="choosePackage(this, '{{ name }}', {{ price }})">
<h3>{{ name }}</h3>
<div class="price">KSh {{ price }}</div>
<p>CLICK TO SELECT</p>
</div>
{% endfor %}
</div>
</div>

<div class="section" id="payment">
<h2>💳 M-PESA PAYMENT / RECHARGE</h2>
<p>Selected package:</p>

<div class="notice" id="selected">
No package selected yet.
</div>

<form method="POST">
<input type="hidden" name="action" value="payment">

<input type="hidden" name="package"
       id="package" required>

<input name="phone"
       placeholder="M-Pesa phone number"
       required>

<input name="mpesa_code"
       placeholder="M-Pesa transaction code"
       required>

<button type="submit">
SUBMIT PAYMENT / RECHARGE 🚀
</button>
</form>

<p>Payment will be verified before internet access is activated.</p>
</div>

<div class="section">
<h2>🎟️ VOUCHER LOGIN</h2>
<form method="POST">
<input type="hidden" name="action" value="voucher">
<input name="voucher" placeholder="Enter voucher code" required>
<button>REDEEM VOUCHER</button>
</form>
</div>

<div class="section">
<h2>👑 VIP MEMBER LOGIN</h2>
<form method="POST">
<input type="hidden" name="action" value="vip">
<input type="password" name="vip_password"
placeholder="VIP password" required>
<button>VIP ACCESS</button>
</form>
</div>

<div class="section">
<h2>📞 NEED HELP?</h2>
<p>Contact our customer support team.</p>
<div class="support">0712497341</div>
<a href="https://wa.me/254712497341">
<button type="button">CHAT ON WHATSAPP</button>
</a>
</div>

<footer>
LUSAKA'S WIFI © 2026<br>
POWERED BY SPEED AND STYLE 🚀
</footer>

</div>

<script>
function choosePackage(element, name, price) {

    document.querySelectorAll(".package").forEach(card => {
        card.classList.remove("selected");
    });

    element.classList.add("selected");

    document.getElementById("package").value = name;

    document.getElementById("selected").innerText =
        name + " selected - KSh " + price;

    document.getElementById("payment").scrollIntoView({
        behavior: "smooth"
    });
}
</script>

</body>
</html>
"""


@app.route("/", methods=["GET", "POST"])
def home():

    message = ""

    if request.method == "POST":

        action = request.form.get("action")

        if action == "payment":

            phone = request.form.get("phone", "").strip()
            package = request.form.get("package", "")
            code = request.form.get("mpesa_code", "").strip().upper()

            if package not in PACKAGES:
                message = "Please select a package first."

            elif not phone or not code:
                message = "Please fill in all payment details."

            else:
                try:
                    with database() as db:
                        db.execute("""
                        INSERT INTO payments
                        (phone, package, amount, mpesa_code, created)
                        VALUES (?, ?, ?, ?, ?)
                        """, (
                            phone, package, PACKAGES[package],
                            code, datetime.now().isoformat()
                        ))

                    message = "Payment submitted! Awaiting verification."

                except sqlite3.IntegrityError:
                    message = "This M-Pesa code has already been submitted."

        elif action == "voucher":

            code = request.form.get("voucher", "").strip().upper()

            with database() as db:
                voucher = db.execute(
                    "SELECT package FROM vouchers WHERE code=? AND used=0",
                    (code,)
                ).fetchone()

                if voucher:
                    db.execute(
                        "UPDATE vouchers SET used=1 WHERE code=?",
                        (code,)
                    )
                    message = "Voucher accepted! Package: " + voucher[0]
                else:
                    message = "Invalid or used voucher."

        elif action == "vip":

            password = request.form.get("vip_password", "")

            if password == VIP_PASSWORD:
                message = "VIP password accepted!"
            else:
                message = "Incorrect VIP password."

    return render_template_string(
        PAGE, packages=PACKAGES, message=message
    )


@app.route("/admin", methods=["GET", "POST"])
def admin():

    if request.method == "POST":
        password = request.form.get("password", "")

        if password == ADMIN_PASSWORD:
            from flask import session
            session["admin"] = True

    from flask import session

    if not session.get("admin"):
        return """
        <h2>LUSAKA'S WIFI ADMIN LOGIN</h2>
        <form method="POST">
        <input type="password" name="password"
        placeholder="Admin password">
        <button>LOGIN</button>
        </form>
        """

    with database() as db:
        payments = db.execute(
            "SELECT phone, package, amount, mpesa_code, status "
            "FROM payments ORDER BY id DESC"
        ).fetchall()

    return render_template_string("""
    <h1>LUSAKA'S WIFI ADMIN</h1>
    <h2>Payments</h2>
    {% for p in payments %}
    <p>Phone: {{p[0]}} | Package: {{p[1]}} |
    KSh {{p[2]}} | Code: {{p[3]}} | {{p[4]}}</p>
    {% endfor %}

    <h2>Create Voucher</h2>
    <form method="POST" action="/create-voucher">
    <input name="code" placeholder="Voucher code" required>
    <select name="package">
    {% for name in packages %}
    <option>{{name}}</option>
    {% endfor %}
    </select>
    <button>Create Voucher</button>
    </form>
    """, payments=payments, packages=PACKAGES)


@app.route("/create-voucher", methods=["POST"])
def create_voucher():

    from flask import session, redirect, url_for

    if not session.get("admin"):
        return "Unauthorized", 403

    code = request.form.get("code", "").strip().upper()
    package = request.form.get("package", "")

    if code and package in PACKAGES:
        try:
            with database() as db:
                db.execute(
                    "INSERT INTO vouchers (code, package) VALUES (?, ?)",
                    (code, package)
                )
        except sqlite3.IntegrityError:
            pass

    return redirect(url_for("admin"))


if __name__ == "__main__":
    import os
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=False
    )