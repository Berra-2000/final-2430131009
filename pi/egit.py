import csv
import json
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix
from skl2onnx import to_onnx
from ortak import KOK, SINIF, model_yolu, oturum, olasilik
from ozellik import SUTUNLAR, ADIM, pencerele, ozellik_cikar


def kayitlar():
    veri = KOK/'veri'
    with (veri/'kayit_defteri.csv').open() as f:
        rows = [r for r in csv.DictReader(f) if r['durum'] == 'kabul']
    gorulen = set()
    for i, ad in enumerate(SINIF):
        yollar = sorted(r['dosya'] for r in rows if r['sinif'] == ad)
        if len(yollar) < 3:
            raise SystemExit(f'{ad} için en az 3 onaylı kayıt gerekiyor.')
        for yol in yollar:
            path = veri/yol
            if path.parent != veri/ad:
                raise ValueError(yol)
            with path.open() as f:
                if next(csv.reader(f)) != ['ms', *SUTUNLAR]:
                    raise ValueError(yol)
                d = np.loadtxt(f, delimiter=',')
            dt = np.diff(d[:,0])
            if (d.shape != (1250,7) or not np.isfinite(d).all()
                    or dt.min() < 10 or dt.max() > 30 or abs(dt.mean()-20) > .5):
                raise ValueError('Geçersiz kayıt ' + yol)
            key = d[:,1:].tobytes()
            if key in gorulen:
                raise ValueError('Tekrarlanan kayıt ' + yol)
            gorulen.add(key)
            yield yol, i, yol == yollar[-1], d[:,1:]


def egit(kayit, n):
    x, y, test = [], [], []
    for yol, i, ayir, veri in kayit:
        for parca in pencerele(veri, n, ADIM):
            x.append(ozellik_cikar(parca))
            y.append(i)
            test.append(ayir)
    x, y, test = map(np.asarray, (x,y,test))
    rf = RandomForestClassifier(n_estimators=101, random_state=42, n_jobs=1)
    rf.fit(x[~test], y[~test])
    xt, yt = x[test], y[test]
    tahmin = rf.predict(xt)
    blob = to_onnx(rf, xt[:1], options={id(rf): {'zipmap': False}},
                   target_opset=17).SerializeToString()
    klasor = model_yolu(n)
    klasor.mkdir(parents=True, exist_ok=True)
    temp = klasor/'aday.onnx'
    temp.write_bytes(blob)
    prob = olasilik(oturum(temp), xt)
    np.testing.assert_array_equal(tahmin, prob.argmax(1))
    np.testing.assert_allclose(rf.predict_proba(xt), prob, atol=1e-5)
    temp.replace(klasor/'model.onnx')
    (klasor/'etiketler.json').write_text(json.dumps(SINIF))
    rapor = dict(pencere=n, adim=ADIM, etiketler=SINIF,
                 egitim=[a for a,b,c,d in kayit if not c],
                 test=[a for a,b,c,d in kayit if c],
                 matris=confusion_matrix(yt,tahmin).tolist(),
                 olcut=classification_report(yt,tahmin,target_names=SINIF,
                                             output_dict=True,zero_division=0),
                 onnx_uyum=int(len(yt)))
    (KOK/'deney'/f'test_{n}.json').write_text(json.dumps(rapor,indent=2))
    print(n, SINIF, rapor['test'])
    print(confusion_matrix(yt,tahmin))
    print(classification_report(yt,tahmin,target_names=SINIF,zero_division=0))


if __name__ == '__main__':
    kayit = list(kayitlar())
    for n in (50,25):
        egit(kayit,n)
