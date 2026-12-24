import os
import time
from flask import Flask, render_template, request, jsonify
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
import numpy as np

app = Flask(__name__)

# Bulut / Konteyner Başlangıç Zamanı ve Canlı İstatistikler
START_TIME = time.time()
STATS = {
    "total_predictions": 0,
    "city_counts": {}
}

# Şehir bazlı piyasa çarpanları ve ortalama kira getirisi oranları
SEHIRLER = {
    "istanbul": {"ad": "İstanbul", "carpan": 1.45, "kira_orani": 0.0048},
    "ankara": {"ad": "Ankara", "carpan": 1.00, "kira_orani": 0.0052},
    "izmir": {"ad": "İzmir", "carpan": 1.25, "kira_orani": 0.0049},
    "antalya": {"ad": "Antalya", "carpan": 1.30, "kira_orani": 0.0050},
    "bursa": {"ad": "Bursa", "carpan": 0.95, "kira_orani": 0.0051},
    "eskisehir": {"ad": "Eskişehir", "carpan": 0.85, "kira_orani": 0.0055},
    "konya": {"ad": "Konya", "carpan": 0.82, "kira_orani": 0.0053},
    "afyon": {"ad": "Afyonkarahisar", "carpan": 0.78, "kira_orani": 0.0056},
}

# Eğitim verisi: [Metrekare, Oda Sayısı, Bina Yaşı, Konum (1: Ekonomik, 2: Orta, 3: Merkezi)]
X = np.array([
    [55, 1, 15, 1], [65, 1, 5, 2],  [75, 2, 10, 1], [85, 2, 2, 3],
    [95, 2, 8, 2],  [105, 3, 20, 1],[115, 3, 5, 2], [125, 3, 1, 3],
    [140, 3, 12, 2],[155, 4, 4, 3], [170, 4, 15, 2],[190, 4, 0, 3],
    [210, 5, 6, 3], [130, 3, 0, 2], [80, 2, 25, 1], [160, 4, 2, 3],
    [50, 1, 2, 3],  [100, 2, 15, 2],[145, 3, 3, 3], [180, 4, 10, 2]
])

# Baz Fiyatlar (Bin TL cinsinden - Ankara referanslı)
y = np.array([
    1650, 2450, 2200, 3600,
    3150, 2900, 4100, 5200,
    4350, 6200, 5400, 7600,
    8400, 4600, 1950, 6500,
    2600, 3000, 5500, 5800
])

# 3 Farklı AI / Makine Öğrenmesi Motoru
AI_MOTORLARI = {
    "linear": {
        "ad": "Linear Regression (Doğrusal)",
        "model": LinearRegression().fit(X, y),
        "aciklama": "Hızlı ve doğrusal trend odaklı klasik istatistiksel motor."
    },
    "random_forest": {
        "ad": "Random Forest AI (Karar Ağaçları)",
        "model": RandomForestRegressor(n_estimators=100, random_state=42).fit(X, y),
        "aciklama": "100 farklı karar ağacının ortalamasını alan güçlü topluluk motoru."
    },
    "gradient_boosting": {
        "ad": "Gradient Boosting AI (Yüksek Hassasiyet)",
        "model": GradientBoostingRegressor(n_estimators=100, random_state=42).fit(X, y),
        "aciklama": "Hataları adım adım düzelterek tahmin üreten gelişmiş yapay zeka motoru."
    }
}

def ai_analiz_uret(sehir_kod, metrekare, yas, konum, fiyat_tl):
    sehir = SEHIRLER[sehir_kod]
    tahmini_kira = round(fiyat_tl * sehir["kira_orani"])
    amortisman_yil = round(fiyat_tl / (tahmini_kira * 12), 1)

    skor = 72
    if yas <= 5:
        skor += 12
    elif yas >= 20:
        skor -= 10
    if konum == 3:
        skor += 10
    elif konum == 1:
        skor -= 4
    if 80 <= metrekare <= 140:
        skor += 6
    skor = max(40, min(98, skor))

    if skor >= 85:
        yorum = f"{sehir['ad']} piyasasında yüksek talep görebilecek, değer artışı güçlü bir portföy."
    elif skor >= 70:
        yorum = f"{sehir['ad']} için dengeli fiyat/performans oranına sahip, güvenli bir yatırım profili."
    else:
        yorum = "Bina yaşı veya konum faktörü nedeniyle pazarlık payı gözetilerek değerlendirilmeli."

    return {
        "tahmini_kira": tahmini_kira,
        "amortisman_yil": amortisman_yil,
        "yatirim_skoru": skor,
        "yorum": yorum
    }

def tahmin_hesapla(metrekare, oda, yas, konum, sehir_kod="ankara", motor_kod="random_forest"):
    if sehir_kod not in SEHIRLER:
        sehir_kod = "ankara"
    if motor_kod not in AI_MOTORLARI:
        motor_kod = "random_forest"

    sehir = SEHIRLER[sehir_kod]
    motor_bilgi = AI_MOTORLARI[motor_kod]
    model = motor_bilgi["model"]

    # Bulut istatistiklerini güncelle
    STATS["total_predictions"] += 1
    STATS["city_counts"][sehir["ad"]] = STATS["city_counts"].get(sehir["ad"], 0) + 1

    baz_sonuc = max(500.0, float(model.predict([[metrekare, oda, yas, konum]])[0]))
    fiyat_tl = baz_sonuc * 1000 * sehir["carpan"]
    min_tl = fiyat_tl * 0.95
    max_tl = fiyat_tl * 1.05
    birim_tl = fiyat_tl / metrekare

    karsilastirma = []
    for kod, m in AI_MOTORLARI.items():
        tahmin_m = max(500.0, float(m["model"].predict([[metrekare, oda, yas, konum]])[0])) * 1000 * sehir["carpan"]
        karsilastirma.append({
            "kod": kod,
            "ad": m["ad"],
            "fiyat_tl": round(tahmin_m),
            "secili": kod == motor_kod
        })

    m2_araligi = [50, 75, 100, 125, 150, 175, 200, 225]
    egri_fiyatlar = [
        round((max(500.0, float(model.predict([[m, oda, yas, konum]])[0])) * sehir["carpan"]) / 1000, 2)
        for m in m2_araligi
    ]

    ai_analiz = ai_analiz_uret(sehir_kod, metrekare, yas, konum, fiyat_tl)

    return {
        "fiyat_tl": round(fiyat_tl),
        "min_tl": round(min_tl),
        "max_tl": round(max_tl),
        "birim_tl": round(birim_tl),
        "sehir_ad": sehir["ad"],
        "motor_ad": motor_bilgi["ad"],
        "motor_aciklama": motor_bilgi["aciklama"],
        "karsilastirma": karsilastirma,
        "ai_analiz": ai_analiz,
        "m2_araligi": m2_araligi,
        "egri_fiyatlar": egri_fiyatlar,
    }

@app.route("/", methods=["GET", "POST"])
def index():
    sonuc = None
    girdi = {
        "metrekare": 110,
        "oda": 3,
        "yas": 5,
        "konum": 2,
        "sehir": "ankara",
        "motor": "random_forest"
    }

    if request.method == "POST":
        girdi["metrekare"] = int(request.form.get("metrekare", 110))
        girdi["oda"] = int(request.form.get("oda", 3))
        girdi["yas"] = int(request.form.get("yas", 5))
        girdi["konum"] = int(request.form.get("konum", 2))
        girdi["sehir"] = request.form.get("sehir", "ankara")
        girdi["motor"] = request.form.get("motor", "random_forest")
        sonuc = tahmin_hesapla(
            girdi["metrekare"], girdi["oda"], girdi["yas"],
            girdi["konum"], girdi["sehir"], girdi["motor"]
        )

    return render_template(
        "index.html",
        sonuc=sonuc,
        girdi=girdi,
        sehirler=SEHIRLER,
        motorlar=AI_MOTORLARI
    )

@app.route("/api/predict", methods=["POST"])
def api_predict():
    data = request.get_json(silent=True) or {}
    try:
        metrekare = float(data.get("metrekare", 100))
        oda = int(data.get("oda", 2))
        yas = int(data.get("yas", 5))
        konum = int(data.get("konum", 2))
        sehir = str(data.get("sehir", "ankara")).lower()
        motor = str(data.get("motor", "random_forest")).lower()

        sonuc = tahmin_hesapla(metrekare, oda, yas, konum, sehir, motor)
        return jsonify({
            "status": "success",
            "brand": "Ulu Gayrimenkul",
            "engine": sonuc["motor_ad"],
            "city": sonuc["sehir_ad"],
            "prediction": {
                "price_tl": sonuc["fiyat_tl"],
                "min_price_tl": sonuc["min_tl"],
                "max_price_tl": sonuc["max_tl"],
                "price_per_m2_tl": sonuc["birim_tl"]
            },
            "ai_insights": sonuc["ai_analiz"]
        })
    except (ValueError, TypeError):
        return jsonify({"status": "error", "message": "Geçersiz parametre değeri."}), 400

@app.route("/stats", methods=["GET"])
def stats():
    uptime_sec = int(time.time() - START_TIME)
    saat, kalan = divmod(uptime_sec, 3600)
    dakika, saniye = divmod(kalan, 60)
    en_populer = max(STATS["city_counts"], key=STATS["city_counts"].get) if STATS["city_counts"] else "Henüz yok"

    return jsonify({
        "status": "running",
        "uptime_formatted": f"{saat} sa {dakika} dk {saniye} sn",
        "total_predictions": STATS["total_predictions"],
        "most_queried_city": en_populer,
        "active_engines": len(AI_MOTORLARI),
        "supported_cities": len(SEHIRLER)
    }), 200

@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "service": "Ulu Gayrimenkul AI",
        "engines": list(AI_MOTORLARI.keys()),
        "cities": list(SEHIRLER.keys())
    }), 200

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 7860))
    app.run(host="0.0.0.0", port=port)
