from flask import Flask, jsonify, request, Response

app = Flask(__name__)

CATEGORIES = {
    "Electronics & Gadgets": [
        "GaN 140W Charger", "MagSafe Qi2 Power Bank", "ANC Studio Headphones", "E-Ink Smart Slate",
        "Thunderbolt 4 Dock", "40Gbps NVMe Enclosure", "CRI 97 Desk Lamp", "16-in OLED Monitor",
        "Air Quality Monitor", "CNC Magnetic Stand", "Multipoint ANC Buds", "UWB Item Tracker",
        "Balanced DAC/Amp", "Wi-Fi 6 Travel Router", "Smart Surge Strip", "4K HDR Webcam",
        "Dual UHS-II Reader", "Mini Sine UPS", "Room Climate Puck", "Cable Vault Kit",
        "Dual-Mic Recorder", "28W Solar Panel", "USB4 Optical Cable", "Smart Desk Hub",
    ],
    "Gaming Gear": [
        "8K Hall-Effect Mouse", "75% Gasket Keyboard", "Planar Wireless Headset", "Glass Esports Pad",
        "Rapid-Trigger Keypad", "Pro Paddle Controller", "Monitor Light Bar", "Aviator Coil Cable",
        "Direct-Drive Wheel", "Weighted Mouse Bungee", "XLR Broadcast Mic", "4K60 Capture Card",
        "Gel Wrist Rest", "PBT Artisan Keycaps", "Magnetic Dock", "FPS Grip Caps",
        "Low-Profile Boom Arm", "Audio Mixer Deck", "Sealed Cooling Pad", "Hard Travel Case",
        "240Hz OLED Monitor", "Silent Tactile Pack", "Trigger Stop Mod", "Deskmat XL Pro",
    ],
    "Minimalist Luxury": [
        "Titanium Field Watch", "Saddle Leather Folio", "Machined Brass Pen", "Cashmere Throw",
        "Ceramic Pour-Over Set", "RFID Cardholder", "Travertine Tray", "Quartz Desk Block",
        "Merino Cardigan", "Crystal Decanter", "Leather Desk Mat", "Anodized Bookends",
        "Clay Incense Burner", "Waxed Weekender Bag", "Walnut Tamper 58mm", "Linen Lounge Robe",
        "Stone Diffuser", "Zeiss Sunglasses", "Forged Shoe Horn", "Walnut Board",
        "Suede Jewelry Roll", "Cedar Eau de Parfum", "Brass Key Valet", "Wool Slippers",
    ],
}

PRODUCTS = [
    {
        "id": f"{cat[:2].upper()}-{i + 1}",
        "name": name,
        "category": cat,
        "price": round(49 + ((c_idx * 53 + i * 29) % 440) + 0.99, 2),
        "stock": 8 + ((i * 7 + c_idx * 5) % 35),
    }
    for c_idx, (cat, names) in enumerate(CATEGORIES.items())
    for i, name in enumerate(names)
]

KB = {
    "oled": "OLED turns off individual pixels for true blacks; IPS keeps high brightness for static UI work.",
    "gan": "GaN chargers handle higher voltage with less heat than silicon in a smaller body.",
    "docker": "Docker packages Python apps and dependencies into a repeatable container image.",
    "jenkins": "Jenkins pulls from GitHub, builds the Docker image, and deploys the container.",
    "terraform": "Terraform provisions AWS infrastructure declaratively from code.",
    "ansible": "Ansible automates configuration and container deployment on target hosts.",
}


def answer_question(question: str) -> str:
    q = question.lower().strip()
    for key, reply in KB.items():
        if key in q and ("what" in q or "explain" in q or "vs" in q or len(q.split()) <= 4):
            return reply

    if any(word in q for word in ("how many", "total", "count")):
        return f"TechHub has {len(PRODUCTS)} products across 3 categories."

    pool = list(PRODUCTS)
    if "gaming" in q:
        pool = [p for p in pool if p["category"] == "Gaming Gear"]
    elif "luxury" in q or "minimal" in q:
        pool = [p for p in pool if p["category"] == "Minimalist Luxury"]
    elif "gadget" in q or "electronic" in q:
        pool = [p for p in pool if p["category"] == "Electronics & Gadgets"]

    for token in q.replace("$", " ").split():
        if token.replace(".", "", 1).isdigit() and ("under" in q or "below" in q or "max" in q):
            limit = float(token)
            pool = [p for p in pool if p["price"] <= limit]
            break

    if "cheapest" in q or "lowest" in q:
        pool.sort(key=lambda p: p["price"])

    if not pool:
        return "No matching products found. Try another category or budget."
    picks = ", ".join(f"{p['name']} (${p['price']:.2f})" for p in pool[:4])
    return f"Top matches: {picks}"


@app.get("/")
def home():
    html = """<!doctype html>
<html><head><meta charset="utf-8"><title>TechHub Python Store</title>
<style>body{font-family:system-ui;background:#faf8f5;color:#18181b;margin:0;padding:24px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:12px}
.card{background:#fff;border:1px solid #e5dfd7;border-radius:10px;padding:14px}
.ai{background:#fff;border:1px solid #e5dfd7;border-radius:10px;padding:14px;margin-bottom:18px}</style></head>
<body><h1>TechHub</h1><div class="ai"><input id="q" placeholder="Ask about products or Python/Docker/AWS...">
<button onclick="ask()">Ask AI</button><p id="ans"></p></div><div id="grid" class="grid"></div>
<script>
fetch('/api/products').then(r=>r.json()).then(items=>{
  grid.innerHTML=items.map(p=>`<div class='card'><small>${p.category}</small><h3>${p.name}</h3><b>$${p.price.toFixed(2)}</b></div>`).join('');
});
function ask(){
  fetch('/api/ask?q='+encodeURIComponent(q.value)).then(r=>r.json()).then(d=>ans.textContent=d.answer);
}
</script></body></html>"""
    return Response(html, mimetype="text/html")


@app.get("/api/health")
def health():
    return jsonify({"status": "ok", "store": "TechHub", "products": len(PRODUCTS)})


@app.get("/api/products")
def products():
    category = request.args.get("category")
    if category:
        return jsonify([p for p in PRODUCTS if p["category"].lower() == category.lower()])
    return jsonify(PRODUCTS)


@app.get("/api/ask")
def ask():
    question = request.args.get("q", "")
    return jsonify({"question": question, "answer": answer_question(question)})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
