#!/bin/bash
# Her iki modeli sırasıyla çalıştır, işlem sonunda normal servisi geri getir.
set -eu
cd "$(dirname "$0")/.."
systemctl --user is-active --quiet yz || { echo 'Önce yz servisini başlat.'; exit 1; }
trap 'systemctl --user start yz' EXIT
systemctl --user stop yz
for n in 50 25; do
    echo "$n örnekli model için çekime hazırlan. LED ve el aynı karede olmalı."
    read -r -p 'Hazır olduğunda Enter tuşuna bas. '
    "$HOME/yz/bin/python" pi/cikarim.py --pencere "$n" &
    pid=$!
    trap 'kill "$pid" 2>/dev/null || true; wait "$pid" || true; systemctl --user start yz' EXIT
    sleep 4
    kill -0 "$pid"
    echo "Çekimi başlat. 10 geçişi kaydet."
    read -r -p 'Çekim tamamlanınca Enter tuşuna bas. '
    kill "$pid"
    wait "$pid" || true
    trap 'systemctl --user start yz' EXIT
done
