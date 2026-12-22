import argparse
import json
import logging
from logging.handlers import RotatingFileHandler
from collections import deque, Counter
from time import perf_counter, sleep
import serial
import numpy as np
from ortak import KOK, SINIF, PORT, model_yolu, oku, oturum, olasilik
from protokol import kodla
from ozellik import ORNEKLEME_HZ, ADIM, ozellik_cikar


class Karar:
    def __init__(self):
        self.oylar = deque(maxlen=3)
        self.led = 0
        self.son = "belirsiz"
        self.bos = 0

        self.gyro = deque(maxlen=2 * ORNEKLEME_HZ)
        self.aci = 0.0
        self.genis = False

    def uygula(self, prob, yeni):
        # Yalnızca yeni örnekleri ekle, örtüşen pencereleri iki kez sayma.
        self.gyro.extend(np.asarray(yeni)[:, 3:6])
        # Bu sensörün durgun kayıtlarındaki yaklaşık sıfır kayması (derece/s).
        hiz = np.asarray(self.gyro) - [-7.6, -1.3, -1.0]
        yol = np.cumsum(hiz, axis=0) / ORNEKLEME_HZ
        self.aci = float(np.linalg.norm(np.ptp(yol, axis=0)))
        if self.aci >= 65:
            self.genis = True
        elif self.aci < 40:
            self.genis = False

        # Model hareketi algılar. Küçük açılı hareketlerde dönüş oyunu engelle.
        if prob[0] >= .55:
            aday = 'durgun'
        elif prob[1] + prob[2] >= .55:
            aday = 'donus' if self.genis and prob[2] >= .40 else 'sallama'
        else:
            aday = 'belirsiz'
        self.oylar.append(aday)
        ad, adet = Counter(self.oylar).most_common(1)[0]
        if adet >= 2 and ad != 'belirsiz':
            self.son = ad
            self.bos = 0
        else:
            self.bos += 1
            # Çoğunluk kaybolduktan sonra en çok iki adım koru.
            if self.bos > 2:
                self.son = 'belirsiz'
        ad = self.son
        self.led = 1-self.led if ad == 'donus' else int(ad == 'sallama')
        return ad, self.led


def izle(port, model, n, dosya):
    karar = Karar()
    buf = deque(maxlen=n)
    port.reset_input_buffer()
    port.write(kodla('LED',0))
    son = perf_counter()
    once = None
    while True:
        raw = port.read_until(size=128)
        bas = perf_counter()
        if bas-son > 1:
            raise TimeoutError('1 saniye geçerli IMU verisi gelmedi')
        v = oku(raw)
        if not v:
            continue
        t, x = v
        if once is not None and not 10 <= t-once <= 30:
            raise OSError('Örnek zamanında kopma')
        once, son = t, bas
        buf.append(x)
        if len(buf) < n:
            continue
        prob = olasilik(model, [ozellik_cikar(list(buf))])[0]
        ad, led = karar.uygula(prob, list(buf)[-ADIM:])
        port.write(kodla('LED',led))
        ms = (perf_counter()-bas)*1000
        dosya.write(f'{n},{t},{ms:.6f},{ad},{led}\n')
        logging.info('Ham=%s p=%.3f karar=%s LED=%d aci=%.1f Pi=%.3f ms',
                     SINIF[prob.argmax()], prob.max(), ad, led, karar.aci, ms)
        for _ in range(ADIM):
            buf.popleft()


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--port', default=PORT)
    p.add_argument('--pencere', type=int, choices=[25,50], default=50)
    a = p.parse_args()
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s',
        handlers=[logging.StreamHandler(), RotatingFileHandler(
            KOK/'deney'/'yz.log',maxBytes=2000000,backupCount=3)])
    yol = model_yolu(a.pencere)
    if json.loads((yol/'etiketler.json').read_text()) != SINIF:
        raise ValueError('Etiket sırası yanlış')
    model = oturum(yol/'model.onnx')
    with (KOK/'deney'/'pi_suresi.csv').open('a',buffering=1) as f:
        if not f.tell():
            f.write('pencere,esp_ms,pi_ms,karar,led\n')
        while True:
            try:
                with serial.Serial(a.port,115200,timeout=.15,write_timeout=.2) as port:
                    logging.info('Port açıldı %s pencere=%d',a.port,a.pencere)
                    try:
                        izle(port,model,a.pencere,f)
                    finally:
                        port.write(kodla('LED',0))
            except OSError as e:
                logging.warning('Bağlantı hatası %s. 2 s sonra yeniden denenecek.',e)
                sleep(2)


if __name__ == '__main__':
    main()
