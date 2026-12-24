import os
from flask import Flask, render_template, request, jsonify
from sklearn.linear_model import LinearRegression
import numpy as np

app = Flask(__name__)

# Eğitim verisi: [Metrekare, Oda Sayısı, Bina Yaşı, Konum (1: Ekonomik, 2: Orta, 3: Merkezi)]
X = np.array([
    [55, 1, 15, 1], [65, 1, 5, 2],  [75, 2, 10, 1], [85, 2, 2, 3],
    [95, 2, 8, 2],  [105, 3, 20, 1],[115, 3, 5, 2], [125, 3, 1, 3],
    [140, 3, 12, 2],[155, 4, 4, 3], [170, 4, 15, 2],[190, 4, 0, 3],
    [210, 5, 6, 3], [130, 3, 0, 2], [80, 2, 25, 1], [160, 4, 2, 3]
])

# Fiyatlar (Bin TL cinsinden)
y = np.array([
    1650, 2450, 2200, 3600,
    3150, 2900, 4100, 5200,
    4350, 6200, 5400, 7600,
    8400, 4600, 1950, 6500
])

model = LinearRegression()
model.fit(X, y)

def tahmin_hesapla(metrekare, oda, yas, konum):
    sonuc_bin = max(500.0, float(model.predict([[metrekare, oda, yas, konum]])[0]))
    fiyat_tl = sonuc_bin * 1000
    min_tl = fiyat_tl * 0.95
    max_tl = fiyat_tl * 1.05
    birim_tl = fiyat_tl / metrekare

    # Grafik için seçilen oda/yaş/konum sabitken farklı m2'lerdeki fiyat eğrisi
    m2_araligi = [50, 75, 100, 125, 150, 175, 200, 225]
    egri_fiyatlar = [
        round(max(500.0, float(model.predict([[m, oda, yas, konum]])[0])) / 1000, 2)
        for m in m2_araligi
    ]

    return {
        "fiyat_tl": round(fiyat_tl),
        "min_tl": round(min_tl),
        "max_tl": round(max_tl),
        "birim_tl": round(birim_tl),
        "fiyat_milyon": round(fiyat_tl / 1_000_000, 2),
        "m2_araligi": m2_araligi,
        "egri_fiyatlar": egri_fiyatlar,
    }

@app.route("/", methods=["GET", "POST"])
def index():
    sonuc = None
    girdi = {"metrekare": 110, "oda": 3, "yas": 5, "konum": 2}

    if request.method == "POST":
        girdi["metrekare"] = int(request.form.get("metrekare", 110))
        girdi["oda"] = int(request.form.get("oda", 3))
        girdi["yas"] = int(request.form.get("yas", 5))
        girdi["konum"] = int(request.form.get("konum", 2))
        sonuc = tahmin_hesapla(**girdi)

    return render_template("index.html", sonuc=sonuc, girdi=girdi)

@app.route("/api/predict", methods=["POST"])
def api_predict():
    data = request.get_json(silent=True) or {}
    try:
        metrekare = float(data.get("metrekare", 100))
        oda = int(data.get("oda", 2))
        yas = int(data.get("yas", 5))
        konum = int(data.get("konum", 2))
        sonuc = tahmin_hesapla(metrekare, oda, yas, konum)
        return jsonify({
            "status": "success",
            "input": {"metrekare": metrekare, "oda": oda, "yas": yas, "konum": konum},
            "prediction": {
                "price_tl": sonuc["fiyat_tl"],
                "min_price_tl": sonuc["min_tl"],
                "max_price_tl": sonuc["max_tl"],
                "price_per_m2_tl": sonuc["birim_tl"]
            }
        })
    except (ValueError, TypeError):
        return jsonify({"status": "error", "message": "Geçersiz parametre değeri."}), 400

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "model": "LinearRegression", "features": 4}), 200

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 7860))
    app.run(host="0.0.0.0", port=port)
