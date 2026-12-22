import csv
import json
import platform
import subprocess
from datetime import datetime
from time import perf_counter
import numpy as np
import onnxruntime
from ortak import KOK, oturum, model_yolu, olasilik
from ozellik import ozellik_cikar, pencerele

d = KOK/'deney'


def kosul():
    with (d/'kosullar.txt').open('a') as f:
        print(datetime.now(), platform.platform(), platform.python_version(),
              'onnxruntime', onnxruntime.__version__, 'intra/inter 1', file=f)
        for cmd in ['cat /proc/device-tree/model','head -1 /proc/meminfo',
                    'cat /etc/os-release','vcgencmd measure_temp','vcgencmd get_throttled']:
            try:
                print(cmd, subprocess.check_output(cmd.split()).decode().strip('\0\n'), file=f)
            except (OSError, subprocess.CalledProcessError):
                print(cmd, 'okunamadı', file=f)


def oku(ad):
    with (d/ad).open() as f:
        return list(csv.DictReader(f))


def iki(x, alt):
    return [round(float(np.median(x)),4),round(max(x),4)] if len(x)>=alt else ['','']


def main():
    pi = oku('pi_suresi.csv') if (d/'pi_suresi.csv').exists() else []
    video = oku('tepki_suresi.csv')
    kosul()
    ham, sonuc = [], []
    for n in (50,25):
        r = json.loads((d/f'test_{n}.json').read_text())
        model = oturum(model_yolu(n)/'model.onnx')
        xs = [ozellik_cikar(p)[None,:] for yol in r['test']
              for p in pencerele(np.loadtxt(KOK/'veri'/yol,delimiter=',',skiprows=1)[:,1:],n)]
        for x in xs[:20]:
            olasilik(model,x)
        sure = []
        for i in range(300):
            x = xs[i%len(xs)]
            bas = perf_counter()
            olasilik(model,x)
            sure.append((perf_counter()-bas)*1000)
            ham.append([n,i+1,sure[-1]])
        ic = [float(a['pi_ms']) for a in pi if int(a['pencere'])==n]
        tepki = []
        for a in video:
            if int(a['pencere']) == n:
                kare = int(a['led_kare']) - int(a['baslangic_kare'])
                hz = float(a['kare_hizi'])
                if kare < 0 or hz <= 0:
                    raise ValueError(a)
                tepki.append(1000*kare/hz)
        sonuc.append([n,r['olcut']['accuracy'],*np.percentile(sure,[50,95]),
                      len(ic),*iki(ic,1),len(tepki),*iki(tepki,10)])
    kosul()
    for ad, baslik, satir in [
        ('cikarim_suresi','pencere,tekrar,ms',ham),
        ('odunlesim','pencere,dogruluk,ortanca_ms,p95_ms,pi_n,pi_ortanca_ms,pi_max_ms,video_n,tepki_ortanca_ms,tepki_max_ms',sonuc)]:
        with (d/(ad+'.csv')).open('w') as f:
            print(baslik,file=f)
            csv.writer(f).writerows(satir)
    print((d/'odunlesim.csv').read_text())


if __name__ == '__main__':
    main()
