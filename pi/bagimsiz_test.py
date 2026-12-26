import csv
import numpy as np


from ortak import KOK, SINIF, oturum, model_yolu, olasilik
from ozellik import ADIM, ozellik_cikar, pencerele
from cikarim import Karar

ROOT = KOK / "bagimsiz_test_20261226"
OUT = KOK / "deney" / "bagimsiz_test"


files = sorted(ROOT.glob("*/*.csv"))
if len(files) != 12:
    raise ValueError("12 kayıt bekleniyor")

classes = list(SINIF)
rows = []

for n in (25, 50):
    model = oturum(model_yolu(n) / "model.onnx")

    for f in files:
        x = np.loadtxt(f, delimiter=",", skiprows=1)[:, 1:]
        true = f.parent.name
        karar = Karar()

        group = (
            "kontrollu"
            if true == "donus" and f.stem >= "20261226_163225"
            else "ilk_kayitlar"
        )

        for i, w in enumerate(pencerele(x, n)):
            p = olasilik(model, [ozellik_cikar(w)])[0]
            raw = SINIF[int(p.argmax())]
            final, led = karar.uygula(p, w[-ADIM:])

            rows.append({
                "pencere": n,
                "kayit": f.name,
                "grup": group,
                "indeks": i,
                "gercek": true,
                "ham_tahmin": raw,
                "son_karar": final,
                "guven": float(p.max())
            })

        print(f"Tamamlandi: {n} | {f.name}")

# Arşivdeki referansı değiştirmeden pencere bazında karşılaştır.
with (OUT / "tahminler.csv").open() as f:
    reference = list(csv.DictReader(f))
if len(reference) != len(rows):
    raise ValueError("Referans satır sayısı uyuşmuyor")
for a, b in zip(reference, rows):
    for key in b:
        ok = (np.isclose(float(a[key]), b[key], atol=1e-5, rtol=0)
              if key == "guven" else a[key] == str(b[key]))
        if not ok:
            raise ValueError((key, a, b))
print(len(rows), "satır doğrulandı. Referans değiştirilmedi.")

def evaluate(data, key):
    total = len(data)
    correct = sum(r["gercek"] == r[key] for r in data)
    f1s = []

    print(f"Accuracy: %{100*correct/total:.2f}")

    for c in classes:
        tp = sum(r["gercek"] == c and r[key] == c for r in data)
        fp = sum(r["gercek"] != c and r[key] == c for r in data)
        fn = sum(r["gercek"] == c and r[key] != c for r in data)

        recall = tp/(tp+fn) if tp+fn else 0
        f1 = 2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else 0
        f1s.append(f1)

        print(f"{c}: Recall=%{100*recall:.2f}, F1={f1:.4f}")

    print(f"Macro F1: {np.mean(f1s):.4f}")

    labels = classes + ["belirsiz"]
    print("Matris sutunlari:", labels)

    for c in classes:
        print(c, [
            sum(r["gercek"] == c and r[key] == k for r in data)
            for k in labels
        ])

    print("Belirsiz:", sum(r[key] == "belirsiz" for r in data))
    print("Toplam pencere:", total)

for n in (25, 50):
    for key in ("ham_tahmin", "son_karar"):
        for group in ("tum", "ilk_kayitlar", "kontrollu"):
            data = [
                r for r in rows
                if r["pencere"] == n and (
                    group == "tum"
                    or r["grup"] == group
                    or (group == "kontrollu" and r["gercek"] != "donus")
                )
            ]

            print("\n" + "="*50)
            print(n, key, group)
            evaluate(data, key)
