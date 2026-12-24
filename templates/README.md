# 🏛️ Ulu Gayrimenkul — Yapay Zeka Destekli Bulut Değerleme Platformu

Docker ile konteynerize edilmiş, **Render** bulut platformu üzerinde **Gunicorn** ile yayına alınmış, çoklu makine öğrenmesi motoruna sahip gayrimenkul fiyat tahmin uygulaması.

🔗 **Canlı Uygulama:** [https://ev-fiyat-tahmin-jx6s.onrender.com](https://ev-fiyat-tahmin-jx6s.onrender.com)

---

## ✨ Öne Çıkan Özellikler
- **3 Farklı AI Motoru:** `Linear Regression`, `Random Forest` ve `Gradient Boosting` modellerini anlık karşılaştırma.
- **Şehir Bazlı Piyasa Değerleme:** İstanbul, Ankara, İzmir, Antalya, Bursa, Eskişehir, Konya ve Afyonkarahisar desteği.
- **AI Yatırım Analizi:** 100 üzerinden yatırım skoru, tahmini aylık kira ve amortisman süresi hesabı.
- **Konut Kredisi Simülatörü:** Peşinat, vade ve faiz oranına göre canlı aylık taksit hesabı.
- **Para Birimi Çevirici:** Tek tıkla `₺ / $ / €` dönüşümü.
- **PDF Ekspertiz Raporu:** Tek tıkla resmi **Ulu Gayrimenkul** ekspertiz raporu indirme.
- **İki Evi Karşılaştırma:** Farklı şehir veya özelliklerdeki iki evi yan yana kıyaslama.
- **Canlı Bulut Metrikleri:** `/stats` ve `/health` endpoint'leri ile konteyner çalışma süresi (uptime) ve anlık kullanım istatistikleri.

---

## 🛠️ Kullanılan Teknolojiler
- **Backend:** Python 3.10, Flask, Gunicorn
- **Yapay Zeka / ML:** Scikit-Learn, NumPy
- **Frontend:** HTML5, Tailwind CSS (Glassmorphism & Dark Mode), Chart.js
- **Bulut & DevOps:** Docker, Render Cloud

---

## 🐳 Docker ile Lokalde Çalıştırma

```bash
# İmajı oluştur
docker build -t ulu-gayrimenkul-ai .

# Konteyneri başlat
docker run -p 7860:7860 ulu-gayrimenkul-ai
```

Uygulama `http://localhost:7860` adresinde çalışacaktır.

---

## 📡 REST API Kullanımı

```bash
curl -X POST https://ev-fiyat-tahmin-jx6s.onrender.com/api/predict \
  -H "Content-Type: application/json" \
  -d '{"sehir": "ankara", "motor": "random_forest", "metrekare": 120, "oda": 3, "yas": 5, "konum": 2}'
```
