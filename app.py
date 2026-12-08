import os
import numpy as np
from flask import Flask, render_template, request
from sklearn.linear_model import LinearRegression

app = Flask(__name__)

# Örnek eğitim verisi: [Metrekare] -> Fiyat (Bin TL cinsinden)
X = np.array([[50], [70], [90], [110], [130], [150], [180], [200]])
y = np.array([1500, 2100, 2650, 3200, 3850, 4400, 5300, 5900])

# Yapay zeka modelini eğit
model = LinearRegression()
model.fit(X, y)

@app.route("/", methods=["GET", "POST"])
def index():
    tahmin = None
    m2 = None
    if request.method == "POST":
        m2 = float(request.form.get("metrekare"))
        sonuc = model.predict([[m2]])[0]
        tahmin = f"{sonuc:,.2f} Bin TL"
    return render_template("index.html", tahmin=tahmin, m2=m2)

    if __name__ == "__main__":
        port = int(os.environ.get("PORT", 7860))
        app.run(host="0.0.0.0", port=port)
