from pathlib import Path
import numpy as np
from protokol import coz, imu_coz

KOK = Path(__file__).resolve().parents[1]
SINIF = ['durgun', 'sallama', 'donus']
PORT = '/dev/serial0'


def oku(ham):
    try:
        a = coz(ham.decode('ascii'))
        if a and len(a) == 8 and a[0] == 'IMU':
            t, ivme, donu = imu_coz(a)
            if 0 <= t < 2**32 and all(-32768 <= int(x) <= 32767 for x in a[2:]):
                return t, ivme + donu
    except (ValueError, OverflowError):
        pass


def model_yolu(n):
    return KOK / 'model' if n == 50 else KOK / 'model' / '25'


def oturum(yol):
    import onnxruntime as ort
    opt = ort.SessionOptions()
    opt.intra_op_num_threads = opt.inter_op_num_threads = 1
    return ort.InferenceSession(str(yol), opt, providers=['CPUExecutionProvider'])


def olasilik(model, x):
    return model.run(None, {'X': np.asarray(x, dtype=np.float32)})[1]
