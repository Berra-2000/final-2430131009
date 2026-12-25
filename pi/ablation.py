import csv
import json
from collections import deque, Counter

import numpy as np
from sklearn.metrics import accuracy_score, f1_score, recall_score
from ortak import KOK, SINIF, oturum, model_yolu, olasilik
from ozellik import ADIM, ozellik_cikar, pencerele
from cikarim import Karar

rows = []

for n in (25, 50):
    model = oturum(model_yolu(n) / "model.onnx")
    report = json.loads(
        (KOK / "deney" / f"test_{n}.json").read_text()
    )

    results = {m: [] for m in "ABCD"}
    truth = []

    for filename in report["test"]:
        label = filename.split("/")[0]
        x = np.loadtxt(
            KOK / "veri" / filename,
            delimiter=",", skiprows=1
        )[:, 1:]

        votes = deque(maxlen=3)
        current = "belirsiz"
        empty = 0
        full = Karar()

        for w in pencerele(x, n, ADIM):
            p = olasilik(model, [ozellik_cikar(w)])[0]
            raw = SINIF[int(p.argmax())]

            if p[0] >= 0.55:
                threshold = "durgun"
            elif p[1] + p[2] >= 0.55:
                threshold = SINIF[1 + int(p[1:3].argmax())]
            else:
                threshold = "belirsiz"

            votes.append(threshold)
            candidate, count = Counter(votes).most_common(1)[0]

            if count >= 2 and candidate != "belirsiz":
                current = candidate
                empty = 0
            else:
                empty += 1
                if empty > 2:
                    current = "belirsiz"

            final, led = full.uygula(p, w[-ADIM:])

            truth.append(label)
            results["A"].append(raw)
            results["B"].append(threshold)
            results["C"].append(current)
            results["D"].append(final)

    print(f"\nPENCERE: {n} ornek")
    print("-" * 65)

    for method, pred in results.items():
        row = {
            "pencere": n,
            "yontem": method,
            "accuracy": accuracy_score(truth, pred),
            "macro_f1": f1_score(
                truth, pred, labels=SINIF,
                average="macro", zero_division=0
            ),
            "donus_recall": recall_score(
                truth, pred, labels=["donus"],
                average="macro", zero_division=0
            ),
            "belirsiz": pred.count("belirsiz"),
            "toplam": len(truth)
        }

        rows.append(row)

        print(
            f"{method} | "
            f"Accuracy={row['accuracy']:.4f} | "
            f"Macro F1={row['macro_f1']:.4f} | "
            f"Donus Recall={row['donus_recall']:.4f} | "
            f"Belirsiz={row['belirsiz']}"
        )

out = KOK / "deney" / "ablation_sonuclari.csv"

with out.open("w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

print(f"\nSonuclar kaydedildi: {out}")
