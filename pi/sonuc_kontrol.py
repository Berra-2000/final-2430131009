"""Kayıtları ve tahmin tablosunu okur. Eğitim ve dosyaya yazma işlemi yoktur."""
import csv
import json
import numpy as np
from PIL import Image
from ortak import KOK, SINIF, model_yolu, olasilik, oturum
from ozellik import SUTUNLAR, ozellik_cikar, pencerele


def oku(ad):
    with (KOK / 'deney' / ad).open() as f:
        return list(csv.DictReader(f))


def denetle():
    yeni = KOK/'bagimsiz_test_20261226'
    eski = KOK/'veri'
    kayit = sorted(yeni.glob('*/*.csv'))
    assert len(kayit)==12 and len(list(yeni.glob('*/*.png')))==12
    assert [sum(p.parent.name==k for p in kayit) for k in SINIF]==[3,3,6]
    govdeler=set()
    for p in sorted(eski.glob('*/*.csv')) + kayit:
        with p.open() as f:
            assert next(csv.reader(f)) == ['ms', *SUTUNLAR]
            x=np.loadtxt(f,delimiter=',')
        assert x.shape==(1250,7) and np.isfinite(x).all()
        assert np.all((np.diff(x[:,0])>=10)&(np.diff(x[:,0])<=30))
        govdeler.add(x[:,1:].tobytes())
        if p in kayit:
            with Image.open(p.with_suffix('.png')) as im:
                assert im.format=='PNG'
                im.load()
            if p.parent.name=='donus':
                sayi=int((np.abs(x[:,4:])>=249).any(axis=1).sum())
                print(p.stem,sayi,round(sayi/12.5,2),'%')
    assert len(govdeler)==27
    tahmin=oku('bagimsiz_test/tahminler.csv')
    assert len(tahmin)==1188
    for n in (25,50):
        o=json.loads((KOK/'deney'/f'test_{n}.json').read_text())
        assert not set(o['egitim']) & set(o['test'])
        assert len(o['egitim'])==10 and len(o['test'])==3
        assert all((eski/p).is_file() and '20261221_' in p for p in o['egitim']+o['test'])
        model=oturum(model_yolu(n)/'model.onnx')
        mat=np.zeros((3,3),int)
        for k in o['test']:
            x=np.loadtxt(eski/k,delimiter=',',skiprows=1)[:,1:]
            pr=olasilik(model,[ozellik_cikar(w) for w in pencerele(x,n)])
            mat[SINIF.index(k.split('/')[0])]=np.bincount(pr.argmax(1),minlength=3)
        np.testing.assert_array_equal(mat,o['matris'])
        f1=np.mean(2*mat.diagonal()/(mat.sum(0)+mat.sum(1)))
        np.testing.assert_allclose(f1,o['olcut']['macro avg']['f1-score'])
        print(n,'ilk gün',mat.tolist(),f1)
        def sec(ad):
            return [r for r in oku(ad+'.csv') if int(r['pencere'])==n]
        c=[float(r['ms']) for r in sec('cikarim_suresi')]
        p=[float(r['pi_ms']) for r in sec('pi_suresi')]
        t=[1000*(int(r['led_kare'])-int(r['baslangic_kare']))/float(r['kare_hizi']) for r in sec('tepki_suresi')]
        assert len(c)==300 and len(t)>=10
        np.testing.assert_allclose(list(map(float,list(sec('odunlesim')[0].values())[1:])),
            [mat.trace()/mat.sum(),np.median(c),np.percentile(c,95),len(p),np.median(p),max(p),len(t),np.median(t),max(t)],rtol=0,atol=.000051)
        rows=[r for r in tahmin if int(r['pencere'])==n]
        assert len(rows)==12*((1250-n)//25+1)
        for key in ('ham_tahmin','son_karar'):
            m=np.zeros((3,4),int)
            for r in rows:
                m[SINIF.index(r['gercek']),(SINIF+['belirsiz']).index(r[key])]+=1
            mf=np.mean(2*m.diagonal()/(m.sum(0)[:3]+m.sum(1)))
            print(n,key,m.tolist(),m.trace(),m.trace()/m.sum(),mf,m[:,3].sum(),m[:,:3].sum()-m.trace())


if __name__=='__main__':
    denetle()
