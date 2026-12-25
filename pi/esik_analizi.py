import csv
import json
import numpy as np
from sklearn.metrics import accuracy_score, f1_score, recall_score
from ortak import KOK, SINIF, oturum, model_yolu, olasilik
from ozellik import ADIM, ozellik_cikar, pencerele

rows = []

for n in (25, 50):
    model = oturum(model_yolu(n) / "model.onnx")
    report = json.loads(
        (KOK / "deney" / f"test_{n}.json").read_text()
    )

    truth = []
    probabilities = []

    for filename in report["test"]:
        label = filename.split("/")[0]
        x = np.loadtxt(
            KOK / "veri" / filename,
            delimiter=",", skiprows=1
        )[:, 1:]

        for w in pencerele(x, n, ADIM):
            p = olasilik(model, [ozellik_cikar(w)])[0]
            probabilities.append(p)
            truth.append(label)

    print(f"\nPENCERE: {n} ornek")
    print("-" * 78)

    for percent in range(50, 100, 5):
        threshold = percent / 100
        pred = []

        for p in probabilities:
            if p[0] >= threshold:
                label = "durgun"
            elif p[1] + p[2] >= threshold:
                label = SINIF[1 + int(p[1:3].argmax())]
            else:
                label = "belirsiz"

            pred.append(label)

        unknown = pred.count("belirsiz")
        accepted = [
            i for i, p in enumerate(pred)
            if p != "belirsiz"
        ]

        selective_accuracy = (
            sum(truth[i] == pred[i] for i in accepted)
            / len(accepted) if accepted else None
        )

        row = {
            "pencere": n,
            "esik": threshold,
            "accuracy": accuracy_score(truth, pred),
            "macro_f1": f1_score(
                truth, pred, labels=SINIF,
                average="macro", zero_division=0
            ),
            "donus_recall": recall_score(
                truth, pred, labels=["donus"],
                average="macro", zero_division=0
            ),
            "belirsiz": unknown,
            "belirsiz_orani": unknown / len(truth),
            "coverage": len(accepted) / len(truth),
            "selective_accuracy": selective_accuracy,
            "toplam": len(truth)
        }

        rows.append(row)

        print(
            f"Esik=%{percent} | "
            f"Accuracy={row['accuracy']:.4f} | "
            f"F1={row['macro_f1']:.4f} | "
            f"Donus={row['donus_recall']:.4f} | "
            f"Belirsiz={unknown} | "
            f"Coverage={row['coverage']:.4f}"
        )

out = KOK / "deney" / "esik_analizi.csv"

with out.open("w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

print(f"\nSonuclar kaydedildi: {out}")
print(f"Toplam {len(rows)} deney tamamlandi.")
