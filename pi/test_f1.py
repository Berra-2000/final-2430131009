"""Yalnızca geçici dizinde sentetik bütünleşme testi."""
from pathlib import Path
import csv
import tempfile
import shutil
import subprocess
import sys
import io
import numpy as np
from cikarim import Karar, izle
from ortak import SINIF, oku, oturum
from protokol import kodla
from ozellik import SUTUNLAR


class Port:
    def __init__(self):
        self.veri = iter([kodla('IMU', i*20, (-1)**i*12000,0,16384,0,0,0)
                          for i in range(100)] + [kodla('IMU',3000,0,0,0,0,0,0)])
        self.cikis = []

    def read_until(self, size):
        return next(self.veri)

    def write(self, mesaj):
        self.cikis.append(mesaj)

    def reset_input_buffer(self):
        pass


def test():
    assert oku(b'$IMU,2*00') is None
    assert oku(kodla('IMU',0,0,0,16384,0,0,131)) == (0,[0,0,1,0,0,1])
    k = Karar()
    dar = np.zeros((25,6))
    genis = dar.copy()
    genis[:,4] = 170
    donus = np.array([.01,.29,.70])
    durgun = np.array([.95,.03,.02])
    belirsiz = np.array([.5,.25,.25])
    assert [k.uygula(donus,dar)[1] for _ in range(8)] == [0]+[1]*7
    assert [k.uygula(durgun,dar)[1] for _ in range(2)] == [1,0]
    k = Karar()
    assert [k.uygula(donus,genis)[1] for _ in range(4)] == [0,1,0,1]
    for _ in range(4):
        ad, led = k.uygula(belirsiz,dar)
    assert ad == 'belirsiz' and led == 0
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for d in ('pi','deney','veri'):
            (root/d).mkdir()
        for f in Path(__file__).parent.glob('*.py'):
            shutil.copy(f, root/'pi')
        rng = np.random.default_rng(11)
        with (root/'veri/kayit_defteri.csv').open('w') as f:
            w = csv.writer(f)
            w.writerow(['dosya','sinif','durum'])
            for i,ad in enumerate(SINIF):
                (root/'veri'/ad).mkdir()
                for j in range(3):
                    x = rng.normal(0,.01,(1250,6))
                    x[:,2] += 1
                    if i:
                        x[:,0 if i==1 else 3] += (-1.)**np.arange(1250)*(.73 if i==1 else 90)
                    yol = f'{ad}/{j}.csv'
                    np.savetxt(root/'veri'/yol,np.c_[np.arange(1250)*20,x],
                               delimiter=',',header=','.join(['ms',*SUTUNLAR]),comments='')
                    w.writerow([yol,ad,'kabul'])
        subprocess.run([sys.executable, 'pi/egit.py'],cwd=root,check=True,
                       stdout=subprocess.DEVNULL)
        (root/'deney/tepki_suresi.csv').write_text(
            'pencere,kare_hizi,baslangic_kare,led_kare\n' +
            '50,240,20,260\n'*10 + '25,240,0,120\n'*10)
        subprocess.run([sys.executable, 'pi/olcum.py'],cwd=root,check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        with (root/'deney/odunlesim.csv').open() as f:
            assert [float(r['tepki_ortanca_ms']) for r in csv.DictReader(f)] == [1000,500]
        for n in (25,50):
            port = Port()
            model = oturum(root/'model'/('25' if n==25 else '')/'model.onnx')
            try:
                izle(port, model,n,io.StringIO())
            except OSError as e:
                assert 'kopma' in str(e)
            assert port.cikis[:3] == [kodla('LED',0),kodla('LED',0),kodla('LED',1)],port.cikis
    print('F1 bütünleşme testi geçti.')


if __name__ == '__main__':
    test()
