# F1 • MPU6050 ile gerçek zamanlı hareket sınıflandırma

Ayşe Berra Özdamar, 2430131009 · İleri Gömülü Sistemler · Dr. Murat Sürücü

[IEEE raporu](rapor/rapor.pdf) · [Sunum](rapor/sunum.pdf) · [Kayıt defteri](veri/kayit_defteri.csv) · [Ölçüm sonuçları](deney/odunlesim.csv)

ESP32 DEVKIT V1, MPU6050’den 50 Hz hızla aldığı altı eksenli ölçümleri UART üzerinden Raspberry Pi 4’e iletir. Raspberry Pi, 28 özellikten oluşan her pencereyi ONNX Runtime ile sınıflandırır. Oylama ve jiroskop denetiminden geçen karar, ESP32 üzerindeki harici LED’e yansır.

![Sensörden LED’e veri ve komut akışı](rapor/sekiller/akis.png)

## Deney sonuçları

| Ölçüt | 0,5 s · 25 örnek | 1 s · 50 örnek |
|---|---:|---:|
| Model doğruluğu | **%96,67** (145/150) | %93,20 (137/147) |
| ONNX ve scikit-learn etiket uyumu | 150/150 | 147/147 |
| Çıkarım ortancası / p95 (ms) | 0,0642 / 0,0900 | 0,0617 / 0,0692 |
| Pi içinde ortanca / en büyük (ms) | 1,977 / 2,445 | 2,009 / 2,528 |
| Fiziksel tepki ortancası / en büyük (ms) | 781,25 / 983,33 | 816,67 / 995,83 |
| Geçerli fiziksel geçiş | 10 | 13 |

**Canlı servis 25 örnekli modeli kullanır.** Tek katılımcıdan tek oturumda alınan 15 kaydın ikisi jiroskop ölçüm sınırına ulaştığı için dışlandı. Eğitimde 10, testte 3 ayrı kayıt kullanıldı. Doğruluk, oylamadan önceki model tahminlerine aittir. Son karar kuralı aynı kayıtlarla incelendi. Yeni kullanıcı veya farklı gün başarısı ölçülmedi.

[İlk video ölçüm yöntemi](deney/IMG_3275.md) ve [ikinci video ölçüm yöntemi](deney/IMG_3276.md) ile [ham kare numaraları](deney/tepki_suresi.csv) depodadır. Ham ağır çekim dosyaları ve ayrı demo videosu bu depoya eklenmedi.

## Sonuçları donanım olmadan doğrulama

    git clone https://github.com/Berra-2000/final-2430131009.git
    cd final-2430131009
    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r pi/gereksinimler.txt
    python pi/test_f1.py
    python pi/dogrula.py

İlk komut geçici sentetik verilerle yazılımı dener. İkinci test gerçek kayıtlarla geçici bir dizinde iki modeli yeniden eğitir. Kayıt ayrımı, matrisler, ONNX olasılıkları ve ham sürelerin özetleriyle uyuşmazlıkta hata verir. Depodaki modelleri değiştirmez. Doğrulama için Python 3.12, Pi üzerinde Python 3.13.5 kullanıldı. Testlerde Python’un optimizasyon bayrağını kullanmayın.

## Hareketler ve gösterge

Sensör deneylerde elde tutuldu. Kabloları germeden aynı tutuşu ve başlangıç yönünü koruyun. Seri haberleşme sırasında sensörün hareketini kısıtlamayın.

| Etiket | Uygulama | LED |
|---|---|---|
| durgun | Ön kol yatay, el hareketsiz | Sönük |
| sallama | Avuç aşağı, bileği çevirmeden sağa sola taşı | Sürekli açık |
| donus | Dirsek sabit, avucu dönüşümlü olarak yukarı ve aşağı çevir | 0,5 saniyede bir durum değiştirir |

## 1. Vize düzeneği


| ESP32 pini | Bağlandığı yer | Not |
| --- | --- | --- |
| GPIO17 (TX2) | Pi pin 10 (GPIO15 RXD) | çapraz |
| GPIO18 | Pi pin 8 (GPIO14 TXD) | çapraz |
| GND | Pi pin 6 (GND) | ortak toprak zorunlu |
| 3V3 | MPU-6050 VCC | 3,3 V |
| GND | MPU-6050 GND | |
| GPIO21 | MPU-6050 SDA | I²C |
| GPIO22 | MPU-6050 SCL | I²C |
| GPIO4 | 330 Ω → LED → GND | komutla sürülür |


Kartları ayrı USB ile besle. Yalnızca ortak GND ve UART sinyallerini kartlar arasında bağla.

Vizeden farklı olarak sensör hatası, otomatik yeniden deneme ve LED zaman aşımı eklendi. Açılışta sensör yoksa ERR,MPU döner. ESP32 açılışta veya okuma hatası sonrasında sensörü bulana kadar 500 ms arayla tekrar dener. Bağlantı dönünce örnekleme saatini yeniden başlatır. Son LED komutundan yaklaşık 1,5 saniye sonra yeni komut yoksa kart LED'i söndürür. Eski firmware yerine bu sürümü yükle. Baud 115200, 8N1, XOR sağlama toplamı. ESP-IDF ortamında proje kökünden çalıştır.

    cd esp32
    idf.py set-target esp32
    idf.py build
    idf.py -p PORT flash monitor

PORT yerine kartın USB seri portunu yaz. Monitörde MPU-6050 bulundu satırını doğrula. Pi'de raspi-config ile seri konsolu kapat, UART donanımını etkinleştir ve yeniden başlat. Pi kullanıcısının dialout grubunda olduğunu kontrol et.

## 2. Pi kurulumu ve veri

Klasörü 64 bit Raspberry Pi OS üzerinde ev dizinine kopyala. Komutları proje kökünde çalıştır. Pi üzerinde Python 3.13.5 ile bütünleşme testi geçti. Sürüm listesi Pi ortamından alınmıştır. Sürümler çalıştırılan Pi ortamına göre sabitlenmiştir.

    python3 -m venv ~/yz
    source ~/yz/bin/activate
    python -m pip install -r pi/gereksinimler.txt
    python pi/test_f1.py
    python pi/dogrula.py

Aşağıdaki komut yeni veri toplamak içindir. Mevcut deneylerin tekrarında bu adımı atlayın. Yeni deneylerde ayrı proje kopyası kullanın.

    python pi/veri_topla.py --kisi K1 --notlar "1. oturum, normal hız"

Bir turda üç ayrı kayıt alınır. Her turda notu güncelle. Beş tur hedefle, farklı gün ve hızlar kullan. Son turu test için baştan ayır. Her sınıfı 25 s uygula. Tekrar için --etiket donus gibi bir seçim yap. Seri portu aynı anda yalnızca bir uygulama kullanmalı. Servis kuruluysa önce systemctl --user stop yz çalıştır.

PNG grafiklerini aç. Durgunlukta yaklaşık sabit ivme, sallamada değişken ivme, dönüşte belirgin açısal hız ara. Kesilmiş tepeleri ve yanlış hareketi kontrol et. veri/kayit_defteri.csv içinde durum alanını bekle yerine kabul veya red yap. Red gerekçesini not alanına ekle, kaydı sakla. Her sınıftan en az üç kabul gerekir.

## 3. Eğitim ve canlı deneme

Hazır modeller için eğitim adımı isteğe bağlıdır. 50 örnekli model model/ altında, 25 örnekli model model/25/ altındadır. Servis çalışıyorsa elle denemeden önce `systemctl --user stop yz` kullanın. Bitince `systemctl --user start yz` ile geri başlatın.

    python pi/egit.py
    python pi/cikarim.py --pencere 50
    # Ctrl+C ile durdurduktan sonra
    python pi/cikarim.py --pencere 25

Son kabul edilen zaman damgalı dosya her sınıfta testtir. Eğitim çıktıları model/ ve model/25/ altındadır. deney/test_*.json dosyalarında satırlar gerçek, sütunlar tahmin edilen sınıflardır. Sıra durgun, sallama, donus. Teste göre ayar yaparsan yeni bağımsız son kayıtlar al. Veri değiştiğinde eski deney sonuçlarını ayrı klasörde arşivle.

### LED kararlılığı

Durgun olasılığı ya da iki hareket olasılığının toplamı en az 0,55 olmalıdır. Dönüş için ayrıca dönüş olasılığı en az 0,40 olmalı ve geniş açılı hareket algılanmalıdır. Son iki saniyedeki jiroskop örneklerinden durgunluk sapması çıkarılıp eksen bazında integral alınır. Eksenlerdeki açı aralıklarının Öklid normu 65 dereceye ulaşınca geniş hareket başlar, 40 derecenin altında biter. Bu değer yaklaşık bir hareket göstergesidir. Son üç oydan ikisi aynı olmalıdır. Çoğunluk kaybında eski karar en fazla iki adım korunur.

`python pi/tekrar.py` her kayıt için pencere boyunu, sınıfı, kayıt saatini, doğru karar sayısını, toplam karar sayısını, açık komut sayısını ve durum değişimi sayısını yazdırır. Red kayıtları da tanı amacıyla oynatılır. Eşikler bu kayıtlara bakılarak seçildiğinden sonuçlar bağımsız başarı ölçümü değildir.

## 4. Süre deneyi

Servis etkinken proje kökünden `bash pi/video_deneyi.sh` çalıştır. Betik servisi durdurur, önce 50 sonra 25 örnekli modeli başlatır ve bittiğinde servisi geri açar. Video dosyalarını pencere boyuyla adlandır. Çekim hızını ve orijinal kareleri koru.

Her iki modda da aynı kişiyle en az 10 durgunluktan sallamaya geçiş çek. Başlangıçta en az 3 saniye durgun kal. Hareketi LED yanana kadar sürdür. 240 kare/s kaynak videoda ilk hareket ve LED'in ilk yandığı kareyi deney/tepki_suresi.csv dosyasına yaz. Örneğin ilk sütun 50 veya 25, ikinci sütun 240. Kaçırılan hareketleri ayrıca not et. İki pencere için de yeterli tekrar tamamlanınca Pi'de çalıştır.

    python pi/olcum.py

20 ısınma ve 300 ölçüm yapılır. deney/odunlesim.csv süreleri ms cinsindendir. Boş alanlar eksik ölçümü gösterir. pi_suresi.csv tüm çalıştırmalara ekleme yapar. Yeni deney öncesi eski dosyayı arşivle. kosullar.txt içindeki sıcaklık ve kısıtlama kayıtlarını denetle. Yeni ölçümlerde raporun metnini ve tablolarını birlikte güncelle.

## 5. Servis ve açılış testi

Servis 25 örnekli modeli ve mevcut kullanıcının ev dizinini kullanır. Kullanıcı yöneticisinin açılışta başlaması için linger etkin olmalıdır. Kurulumdan önce aynı portu kullanan elle başlatılmış süreçleri durdur.

    mkdir -p ~/.config/systemd/user
    install -m 644 pi/yz.service ~/.config/systemd/user/yz.service
    loginctl enable-linger "$USER"
    systemctl --user daemon-reload
    systemctl --user enable --now yz
    systemctl --user status yz
    tail -f deney/yz.log

Yeniden başlatma testi geçti. Pi’nin açılış kimliği değişti. yz kullanıcı servisi elle başlatılmadan etkinleşti ve yeni ölçümlerden durgun kararı üretti. Önceki ve sonraki kayıtlar deney/yeniden_baslatma.txt içindedir. Kullanıcı günlüğünde kayıt görünmediğinden uygulamanın yz.log dosyası kullanıldı. Üç LED davranışı kullanıcı tarafından canlı denemede doğrulandı.

Ctrl+C günlük izlemeyi sonlandırır. sudo reboot sonrası servis durumunu tekrar denetle. UART kesilince LED'in söndüğünü ve hatanın deney/yz.log dosyasına yazıldığını doğrula. Yeniden bağla ve sallama yap. Pi portu açsa bile ESP32'den veri gelmediğinde bir saniye sonra güvenli duruma geçer, iki saniye sonra tekrar dener.

## Belgeleri yeniden üretme

Projede hazır PDF’ler ve kaynakları bulunur. Şekiller için Matplotlib, sunum için ReportLab ile Arial, rapor için Tectonic ile Times New Roman gerekir. Aşağıdaki komutlar proje kökünde çalışır. Yeni deneylerde metindeki sonuçların da güncellenmesi gerekir.

    python -m pip install reportlab
    python rapor/sekiller.py
    python rapor/belge.py
    cd rapor
    tectonic rapor.tex

## Kaynaklar ve katkı

Vize yazılımı ve ders şablonu temel alındı. ESP32 yazılımı, Python betikleri, testler, rapor ve sunumda OpenAI Codex desteği kullanıldı. Fiziksel ölçümler ve kamera görüntüleri proje düzeneğinden alındı. Yöntemin kaynakları raporda yer alıyor.

## Fiziksel USB kesintisi

İlk denemede ESP32 sensörü açılışta bulamadı. Sensör başlatma işlemini tekrarlayan sürümle USB çıkarılıp yeniden takıldı. Pi 15:43:42,742’de veri kaybını bildirdi. Son port açılışı 15:43:53,923’te, ilk çıkarım 15:43:54,413’te ve ilk kararlı durgun kararı 15:43:54,913’te gerçekleşti. Servis aynı süreçte (PID 1295) çalıştı, yeniden başlatma sayısı sıfır kaldı. Kablonun takıldığı an ayrıca ölçülmedi. Ham günlük deney/kablo_testi.txt dosyasındadır.
