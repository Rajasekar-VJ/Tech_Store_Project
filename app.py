"""TechHub - demo e-commerce project (Flask). No real payments, codes or orders."""
import hashlib
import os
import re
import secrets
import smtplib
import time
from email.message import EmailMessage

from flask import Flask, jsonify, request, send_file

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 32 * 1024

# ---------------------------------------------------------------- catalog
HARDWARE = {
    "Electronics": """GaN 140W Charger|MagSafe Power Bank|E-Ink Smart Slate|Thunderbolt 4 Dock|NVMe SSD Enclosure|CRI 97 Desk Lamp|16-in OLED Portable Display|Air Quality Monitor|CNC Magnetic Stand|UWB Item Tracker|Wi-Fi 6 Travel Router|4K HDR Webcam|Dual UHS-II Card Reader|Mini UPS|USB4 Cable|Smart Desk Hub|28W Solar Panel|Pocket Projector|Action Camera|Smart Watch Pro|E-Reader 7-in|Drone Mini|Instant Photo Printer|Digital Notepad|Laser Distance Meter""",
    "Gaming Gear": """8K Hall-Effect Mouse|75% Gasket Keyboard|Wireless Gaming Headset|Glass Mouse Pad|Rapid-Trigger Keypad|Pro Paddle Controller|Monitor Light Bar|Coiled Aviator Cable|Direct-Drive Racing Wheel|Mouse Bungee|XLR Streaming Mic|4K60 Capture Card|Gel Wrist Rest|PBT Keycap Set|Controller Charging Dock|Thumb Grip Caps|Mic Boom Arm|Stream Control Deck|Laptop Cooling Pad|Console Travel Case|240Hz OLED Monitor|Silent Switch Pack|Flight Stick|Ergonomic Gaming Chair|RGB Desk Mat""",
    "Audio": """ANC Studio Headphones|Multipoint ANC Earbuds|Balanced DAC Amp|Dual-Mic Recorder|Bluetooth Bookshelf Speakers|Portable Waterproof Speaker|Dolby Soundbar|Wireless Subwoofer|Open-Ear Headphones|Planar Magnetic IEMs|Vinyl Turntable|USB Condenser Mic|Lavalier Mic Kit|Audio Interface 2x2|Studio Monitor Pair|Headphone Stand|Hi-Res Music Player|Karaoke Mic Set|Conference Speakerphone|Bone Conduction Headset|Party Speaker|Wireless Lav System|Phono Preamp|Aux Bluetooth Receiver|Sleep Earbuds""",
    "Smart Home": """Smart Surge Strip|Room Climate Sensor|Video Doorbell|Indoor Security Camera|Outdoor Security Camera|Smart Door Lock|Robot Vacuum|Smart Bulb Pack|LED Strip 5m|Smart Plug 4-Pack|Smart Thermostat|Motion Sensor Kit|Water Leak Detector|Smart Smoke Alarm|Curtain Motor|Smart Speaker|Smart Display 8-in|HEPA Air Purifier|Smart Humidifier|Pet Feeder|Mesh Wi-Fi Kit|IR Remote Hub|Smart Kettle|Garden Water Timer|Window Sensor Kit""",
    "PC Accessories": """Mechanical Numpad|Vertical Mouse|Trackball Mouse|Aluminium Laptop Stand|Dual Monitor Arm|USB-C Hub 8-in-1|HDMI 2.1 Cable|Portable SSD 2TB|Flash Drive 256GB|KVM Switch|Ethernet Adapter 2.5G|Webcam Privacy Kit|Cable Management Box|Screen Cleaning Kit|Laptop Sleeve 14-in|Tech Backpack|Drawing Tablet|Blue Light Glasses|Foot Rest|Under-Desk Drawer|PCIe Wi-Fi Card|CPU Air Cooler|1TB NVMe SSD|32GB DDR5 Kit|Thermal Paste Kit""",
    "Minimalist Luxury": """Titanium Field Watch|Saddle Leather Folio|Machined Brass Pen|Cashmere Throw|Ceramic Pour-Over Set|RFID Cardholder|Travertine Tray|Quartz Desk Block|Merino Cardigan|Crystal Decanter|Leather Desk Mat|Anodized Bookends|Clay Incense Burner|Waxed Weekender Bag|Walnut Coffee Tamper|Linen Lounge Robe|Stone Diffuser|Polarized Sunglasses|Forged Shoe Horn|Walnut Serving Board|Suede Jewelry Roll|Cedar Eau de Parfum|Brass Key Tray|Wool Slippers|Leather Passport Wallet""",
}

GAMES = {
    "Action Adventure": """God of War|God of War Ragnarok|The Last of Us Part I|The Last of Us Part II|Uncharted 4: A Thief's End|Horizon Zero Dawn|Horizon Forbidden West|Ghost of Tsushima|Marvel's Spider-Man|Marvel's Spider-Man 2|Red Dead Redemption 2|Grand Theft Auto V|The Legend of Zelda: Breath of the Wild|The Legend of Zelda: Tears of the Kingdom|Assassin's Creed Valhalla|Assassin's Creed Mirage|Assassin's Creed Shadows|Batman: Arkham Knight|Star Wars Jedi: Survivor|Death Stranding|Hitman 3|Marvel's Guardians of the Galaxy|Shadow of the Tomb Raider|Watch Dogs: Legion|Indiana Jones and the Great Circle""",
    "RPG": """Elden Ring|The Witcher 3: Wild Hunt|Cyberpunk 2077|Baldur's Gate 3|Starfield|The Elder Scrolls V: Skyrim|Fallout 4|Final Fantasy VII Rebirth|Final Fantasy XVI|Persona 5 Royal|Metaphor: ReFantazio|Diablo IV|Dark Souls III|Sekiro: Shadows Die Twice|Bloodborne|Hogwarts Legacy|Mass Effect Legendary Edition|Dragon Age: The Veilguard|Dragon's Dogma 2|Monster Hunter Wilds|Monster Hunter: World|Kingdom Come: Deliverance II|Avowed|Black Myth: Wukong|Final Fantasy XV""",
    "Shooter": """Call of Duty: Modern Warfare III|Call of Duty: Black Ops 6|Battlefield 2042|Battlefield V|DOOM Eternal|DOOM: The Dark Ages|Halo Infinite|Far Cry 6|Far Cry 5|Borderlands 3|Borderlands 4|Titanfall 2|Metro Exodus|BioShock Infinite|Half-Life: Alyx|Destiny 2: The Final Shape|Tom Clancy's Rainbow Six Siege|Tom Clancy's The Division 2|Helldivers 2|Call of Duty: Black Ops Cold War|Gears 5|Wolfenstein II: The New Colossus|Returnal|Ratchet & Clank: Rift Apart|Deathloop""",
    "Sports and Racing": """EA Sports FC 24|EA Sports FC 25|Madden NFL 25|NBA 2K25|NHL 25|WWE 2K25|F1 24|F1 23|Forza Horizon 5|Forza Horizon 4|Forza Motorsport|Gran Turismo 7|Need for Speed Unbound|Need for Speed Heat|Mario Kart 8 Deluxe|The Crew Motorfest|DiRT 5|EA Sports WRC|NBA 2K24|F1 22|Tony Hawk's Pro Skater 1 + 2|PGA Tour 2K25|TopSpin 2K25|UFC 5|MLB The Show 25""",
    "Strategy and Sim": """Sid Meier's Civilization VI|Sid Meier's Civilization VII|Age of Empires IV|Age of Mythology: Retold|Total War: Warhammer III|Total War: Three Kingdoms|XCOM 2|StarCraft II|Company of Heroes 3|Halo Wars 2|Age of Empires II: Definitive Edition|Total War: Warhammer II|Cities: Skylines II|Microsoft Flight Simulator 2024|Anno 1800|Total War: Rome II|Civilization V|Fire Emblem: Three Houses|Fire Emblem Engage|The Sims 4|Pikmin 4|Warcraft III: Reforged|Anno 117: Pax Romana|Mario + Rabbids Sparks of Hope|Warhammer 40,000: Space Marine 2""",
    "Horror and Fighting": """Resident Evil 4|Resident Evil Village|Resident Evil 2|Silent Hill 2|Dead Space|Alan Wake 2|The Callisto Protocol|Dying Light 2 Stay Human|Dead Island 2|The Evil Within 2|Alien: Isolation|Resident Evil 7: Biohazard|Resident Evil 3|Until Dawn|Devil May Cry 5|Tekken 8|Street Fighter 6|Mortal Kombat 1|Mortal Kombat 11|Dragon Ball: Sparking! Zero|Marvel vs. Capcom: Infinite|Super Smash Bros. Ultimate|Injustice 2|SoulCalibur VI|Days Gone""",
}


def build_catalog():
    items = []
    for kind, groups in (("gear", HARDWARE), ("game", GAMES)):
        number = 0
        for category, raw in groups.items():
            for name in raw.split("|"):
                number += 1
                # Stable made-up demo prices, the same on every restart
                seed = int(hashlib.md5(name.encode()).hexdigest()[:8], 16)
                if kind == "game":
                    price = 999 + (seed % 16) * 200
                else:
                    price = 499 + (seed % 90) * 150
                    if category == "Minimalist Luxury":
                        price += 2000
                items.append({
                    "id": f"{'G' if kind == 'game' else 'H'}{number:03d}",
                    "name": name, "kind": kind, "category": category,
                    "price": price,
                    "discount": (0, 0, 10, 15, 25, 40)[(seed >> 8) % 6],
                    "featured": seed % 1000,
                })
    for p in items:
        p["final"] = round(p["price"] * (100 - p["discount"]) / 100)
    return items


PRODUCTS = build_catalog()
BY_ID = {p["id"]: p for p in PRODUCTS}
FREE_SHIPPING = 5000
SHIPPING_FEE = 99


# ---------------------------------------------------------------- shop assistant
def words(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def assistant(question):
    q = question.lower().strip()
    w = set(words(q))

    faq = [
        ({"hi", "hello", "hey", "vanakkam"}, "Hi! Try: 'RPG games under 2000', 'cheapest headset' or 'gaming gear deals'."),
        ({"delivery", "shipping"}, f"Demo shipping is free above Rs.{FREE_SHIPPING}. Game codes need no shipping."),
        ({"code", "codes", "redeem"}, "This is a project demo: codes start with DEMO- and cannot be redeemed anywhere."),
        ({"payment", "pay", "upi", "card"}, "No payment is taken. Never enter card or UPI details here."),
        ({"return", "refund"}, "Nothing is sold here, so there is nothing to return or refund."),
    ]
    for keys, reply in faq:
        if w & keys and len(w) <= 8:
            return reply, []

    pool = PRODUCTS
    if w & {"game", "games"} and not w & {"gear", "gadget", "gadgets"}:
        pool = [p for p in pool if p["kind"] == "game"]

    categories = {
        "rpg": "RPG", "shooter": "Shooter", "fps": "Shooter", "racing": "Sports and Racing",
        "sports": "Sports and Racing", "strategy": "Strategy and Sim", "simulator": "Strategy and Sim",
        "horror": "Horror and Fighting", "fighting": "Horror and Fighting",
        "adventure": "Action Adventure", "action": "Action Adventure", "audio": "Audio",
        "home": "Smart Home", "luxury": "Minimalist Luxury", "electronics": "Electronics", "pc": "PC Accessories",
    }
    chosen = {cat for key, cat in categories.items() if key in w}
    if "gear" in w and "gaming" in w:
        chosen = {"Gaming Gear"}
    if chosen:
        pool = [p for p in pool if p["category"] in chosen]

    budget = re.search(r"(?:under|below|less than|within|max)\D{0,5}(\d[\d,]*)", q)
    if budget:
        limit = int(budget.group(1).replace(",", ""))
        pool = [p for p in pool if p["final"] <= limit]

    stop = {"show", "me", "a", "an", "the", "for", "i", "want", "need", "best", "cheap", "cheapest", "under",
            "below", "less", "than", "within", "max", "game", "games", "gear", "gaming", "deals", "deal",
            "offer", "offers", "buy", "find", "suggest", "recommend", "some", "any", "of", "in", "rs", "and",
            "gadget", "gadgets", "please", "good", "top"} | set(categories)
    terms = {t for t in w - stop if not t.isdigit()}
    if terms:
        scored = [(len(terms & set(words(p["name"]))), p) for p in pool]
        top = max((s for s, _ in scored), default=0)
        pool = [p for s, p in scored if s == top and s > 0]
    elif not (chosen or budget or w & {"game", "games", "gear", "deals", "deal", "offers", "offer",
                                       "cheap", "cheapest", "best", "top", "recommend", "suggest", "gaming"}):
        pool = []

    if not pool:
        return "I couldn't find a match. Try a product name, a category or a budget.", []

    if w & {"cheap", "cheapest", "lowest"}:
        pool = sorted(pool, key=lambda p: p["final"])
    elif w & {"deal", "deals", "offer", "offers"}:
        pool = sorted(pool, key=lambda p: -p["discount"])
    else:
        pool = sorted(pool, key=lambda p: p["featured"])
    return f"I found {len(pool)} match(es). Here are the top picks:", pool[:4]


# ---------------------------------------------------------------- messaging
EMAIL_RE = re.compile(r"^[^@\s<>,;]+@[^@\s<>,;]+\.[A-Za-z]{2,}$")
MOBILE_RE = re.compile(r"^\+?\d{10,15}$")
_hits = {}


def allowed(key, limit, window=3600):
    """Simple in-memory rate limit, so the form cannot be used to spam people."""
    now = time.time()
    recent = [t for t in _hits.get(key, []) if now - t < window]
    if len(recent) >= limit:
        _hits[key] = recent
        return False
    recent.append(now)
    _hits[key] = recent
    return True


def read_contact(data):
    email = str(data.get("email", "")).strip()
    mobile = re.sub(r"[\s-]", "", str(data.get("mobile", "")))
    if len(email) > 120 or not EMAIL_RE.match(email):
        return None, None, "Enter a valid email address."
    if not MOBILE_RE.match(mobile):
        return None, None, "Enter a valid mobile number (10 to 15 digits)."
    return email, mobile, None


def send_email(to, subject, body):
    """Sends a real email only if SMTP_USER and SMTP_PASS are set; otherwise simulated."""
    user, password = os.getenv("SMTP_USER"), os.getenv("SMTP_PASS")
    if not (user and password):
        return "simulated"
    if not (allowed("mail:" + to.lower(), 3) and allowed("mail:all", 40, 86400)):
        return "limited"
    msg = EmailMessage()
    msg["From"], msg["To"], msg["Subject"] = user, to, subject
    msg.set_content(body)
    try:
        with smtplib.SMTP_SSL(os.getenv("SMTP_HOST", "smtp.gmail.com"), 465, timeout=10) as server:
            server.login(user, password)
            server.send_message(msg)
        return "sent"
    except (smtplib.SMTPException, OSError) as error:
        app.logger.warning("Email failed: %s", type(error).__name__)
        return "failed"


def json_body():
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}


def too_many():
    return jsonify({"error": "Too many requests. Please try again later."}), 429


# ---------------------------------------------------------------- routes
@app.get("/")
def home():
    return send_file("index.html")


@app.get("/api/health")
def health():
    return jsonify({"status": "ok", "store": "TechHub", "products": len(PRODUCTS)})


@app.get("/api/products")
def products():
    return jsonify(PRODUCTS)


@app.get("/api/ask")
def ask():
    question = request.args.get("q", "")[:200]
    answer, items = assistant(question)
    return jsonify({"question": question, "answer": answer, "items": items})


@app.post("/api/subscribe")
def subscribe():
    if not allowed("ip:" + str(request.remote_addr), 20):
        return too_many()
    email, mobile, error = read_contact(json_body())
    if error:
        return jsonify({"error": error}), 400
    text = "Welcome to TechHub! You joined our demo deal alerts. This is a student project, not a real shop."
    status = send_email(email, "Welcome to TechHub (demo)", text)
    return jsonify({"email_status": status, "sms": text, "mobile": mobile})


@app.post("/api/checkout")
def checkout():
    if not allowed("ip:" + str(request.remote_addr), 20):
        return too_many()
    data = json_body()
    email, mobile, error = read_contact(data)
    if error:
        return jsonify({"error": error}), 400
    cart = data.get("cart")
    if not isinstance(cart, list) or not 0 < len(cart) <= 50:
        return jsonify({"error": "Your cart is empty or too large."}), 400

    lines, total, needs_shipping = [], 0, False
    for row in cart:
        row = row if isinstance(row, dict) else {}
        product = BY_ID.get(str(row.get("id")))
        qty = row.get("qty")
        if not product or type(qty) is not int or not 1 <= qty <= 10:
            return jsonify({"error": "Invalid item in cart."}), 400
        codes = []
        if product["kind"] == "game":
            codes = ["DEMO-" + "-".join(secrets.token_hex(2).upper() for _ in range(3)) for _ in range(qty)]
        else:
            needs_shipping = True
        total += product["final"] * qty          # prices always come from the server
        lines.append({"name": product["name"], "qty": qty, "amount": product["final"] * qty, "codes": codes})

    shipping = SHIPPING_FEE if needs_shipping and total < FREE_SHIPPING else 0
    total += shipping
    order_id = "TH-" + secrets.token_hex(4).upper()

    body = [f"TechHub DEMO order {order_id}", "No payment was taken and nothing will be delivered.", ""]
    for line in lines:
        body.append(f"{line['name']} x{line['qty']} - Rs.{line['amount']}")
        body += [f"   Demo code: {c}" for c in line["codes"]]
    body += ["", f"Shipping: Rs.{shipping}", f"Total: Rs.{total}"]
    status = send_email(email, f"TechHub demo order {order_id}", "\n".join(body))
    sms = f"TechHub DEMO: order {order_id} confirmed, total Rs.{total}. No real purchase was made."
    return jsonify({"order_id": order_id, "items": lines, "shipping": shipping, "total": total,
                    "email_status": status, "sms": sms, "mobile": mobile})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
