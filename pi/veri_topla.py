import argparse
import csv
from datetime import datetime
from time import monotonic
import serial
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from ortak import KOK, SINIF, PORT, oku
from ozellik import SUTUNLAR

p = argparse.ArgumentParser()
p.add_argument('--port', default=PORT)
p.add_argument('--kisi', required=True)
p.add_argument('--etiket', choices=SINIF)
p.add_argument('--notlar', required=True)
a = p.parse_args()
veri = KOK / 'veri'
for etiket in ([a.etiket] if a.etiket else SINIF):
    input(f'{etiket} hareketine başla, ardından Enter tuşuna bas. 25 saniye sürdür.')
    satir = []
    with serial.Serial(a.port, 115200, timeout=.2) as port:
        port.reset_input_buffer()
        son = monotonic() + 32
        while len(satir) < 1250:
            if monotonic() > son:
                raise SystemExit('Kesintisiz veri alınamadı. Sensör, UART ve 50 Hz ayarını kontrol et.')
            v = oku(port.read_until(size=128))
            if v:
                t, x = v
                if satir and not 10 <= t - satir[-1][0] <= 30:
                    satir.clear()
                satir.append([t, *x])
    print('Kayıt tamamlandı, durabilirsin.')
    tarih = datetime.now().astimezone()
    dosya = veri / etiket / tarih.strftime('%Y%m%d_%H%M%S.csv')
    dosya.parent.mkdir(parents=True, exist_ok=True)
    with dosya.open('x') as f:
        w = csv.writer(f)
        w.writerow(['ms', *SUTUNLAR])
        w.writerows(satir)
    with (veri/'kayit_defteri.csv').open('a') as f:
        csv.writer(f).writerow([dosya.relative_to(veri), etiket, a.kisi,
                                tarih.isoformat(), a.notlar, 'bekle'])
    fig, axes = plt.subplots(2, 1, sharex=True, figsize=(11,5))
    for ax, j in zip(axes, [1,4]):
        for i in range(j,j+3):
            ax.plot([(r[0]-satir[0][0])/1000 for r in satir],
                    [r[i] for r in satir], label=SUTUNLAR[i-1])
        ax.legend(loc='upper right')
    axes[1].set_xlabel('Zaman (s)')
    axes[0].set_title(dosya.stem + ' / ' + etiket)
    fig.tight_layout()
    fig.savefig(dosya.with_suffix('.png'))
    plt.close(fig)
    print(dosya)
