import os
from flask import Flask, render_template, request, jsonify
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
import numpy as np

app = Flask(__name__)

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

    # 100 üzerinden yatırım skoru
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
        yorum = f"Bina yaşı veya konum faktörü nedeniyle pazarlık payı gözetilerek değerlendirilmeli."

   return {
        "tahmini_kira": tahmini_kira,
        "amortisman_yil": amortisman_yil,
        "yatirim_skoru": skor,
        "yorum": yorum
    }
