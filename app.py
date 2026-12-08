import os
from flask import Flask, render_template, request
from sklearn.linear_model import LinearRegression
import numpy as np

app = Flask(__name__)

# Örnek eğitim verisi (Metrekare ve Fiyat - Bin TL)
X = np.array([[50], [70], [90], [110], [130], [150], [180], [200]])
y = np.array([1500, 2100, 2700, 3300, 3900, 4500, 5400, 6000])

model = LinearRegression()
model.fit(X, y)

@app.route("/", methods=["GET", "POST"])
def index():
    tahmin = None
    metrekare = None
    if request.method == "POST":
        metrekare = float(request.form["metrekare"])
        sonuc = model.predict([[metrekare]])[0]
        tahmin = f"{sonuc:,.2f} Bin TL"
    return render_template("index.html", tahmin=tahmin, metrekare=int(metrekare) if metrekare else None)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 7860))
    app.run(host="0.0.0.0", port=port)
