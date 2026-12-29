"""Gerçek kayıtları fiziksel LED'e yazmadan canlı karar yolundan geçir."""
import numpy as np
from ortak import KOK, SINIF, oturum, model_yolu, olasilik
from cikarim import Karar
from ozellik import ADIM, ozellik_cikar, pencerele

for n in (25, 50):
    model = oturum(model_yolu(n)/'model.onnx')
    for ad in SINIF:
        for path in sorted((KOK/'veri'/ad).glob('*.csv')):
            k = Karar()
            x = np.loadtxt(path, delimiter=',', skiprows=1)[:,1:]
            kararlar = []
            for w in pencerele(x,n,ADIM):
                p = olasilik(model,[ozellik_cikar(w)])[0]
                kararlar.append(k.uygula(p,w[-ADIM:]))
            led = [v for _,v in kararlar]
            print(n,ad,path.stem[-6:],sum(a==ad for a,v in kararlar),
                  len(led),led.count(1),led.count(2),led.count(3),sum(a!=b for a,b in zip(led,led[1:])))
