"""Teslim dosyalarını değiştirmeden eğitimi ve ölçüm özetini doğrular."""
import csv
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from ortak import KOK, model_yolu, olasilik, oturum
from ozellik import ADIM, ozellik_cikar, pencerele


def oku(ad):
    with (KOK/'deney'/ad).open() as f:
        return list(csv.DictReader(f))


def denetle(tmp):
    for ad in ('veri', 'pi'):
        shutil.copytree(KOK/ad, tmp/ad)
    (tmp/'deney').mkdir()
    subprocess.run([sys.executable, 'pi/egit.py'], cwd=tmp, check=True)
    for sonuc in oku('odunlesim.csv'):
        n = int(sonuc['pencere'])
        dosya = Path('deney') / f'test_{n}.json'
        rapor = json.loads((KOK/dosya).read_text())
        yeni = json.loads((tmp/dosya).read_text())
        for k in ('egitim','test','matris','etiketler','onnx_uyum'):
            assert yeni[k] == rapor[k], k
        assert not set(rapor['egitim']).intersection(rapor['test'])
        assert len(rapor['test']) == 3
        v = [ozellik_cikar(w) for f in rapor['test']
             for w in pencerele(np.loadtxt(KOK/'veri'/f,delimiter=',',skiprows=1)[:,1:],n,ADIM)]
        yol = model_yolu(n).relative_to(KOK)
        assert json.loads((KOK/yol/'etiketler.json').read_text()) == rapor['etiketler']
        a,b = [olasilik(oturum(base/yol/'model.onnx'),v) for base in (KOK,tmp)]
        np.testing.assert_array_equal(a.argmax(1),b.argmax(1))
        np.testing.assert_allclose(a,b,atol=1e-5)
        def sec(ad):
            return [r for r in oku(ad+'.csv') if int(r['pencere']) == n]
        c = [float(r['ms']) for r in sec('cikarim_suresi')]
        p = [float(r['pi_ms']) for r in sec('pi_suresi')]
        t = [(int(r['led_kare'])-int(r['baslangic_kare']))*1000/float(r['kare_hizi'])
             for r in sec('tepki_suresi')]
        assert len(c)>=100 and len(t)>=10 and min(t)>0
        m = np.array(yeni['matris'])
        assert m.sum()==len(v)==rapor['onnx_uyum']
        beklenen = [m.trace()/m.sum(),np.median(c),np.percentile(c,95),len(p),
                    np.median(p),max(p),len(t),np.median(t),max(t)]
        np.testing.assert_allclose(list(map(float,list(sonuc.values())[1:])),beklenen,
                                   rtol=0,atol=.000051)
        print(f'{n} örnek: {len(v)} tahmin, {len(c)} çıkarım, {len(p)} Pi ve {len(t)} video ölçümü doğrulandı.')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as klasor:
        denetle(Path(klasor))
