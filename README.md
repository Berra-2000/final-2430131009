# F1 • MPU6050 ile gerçek zamanlı hareket sınıflandırma

Ayşe Berra Özdamar, 2430131009 · İleri Gömülü Sistemler · Dr. Murat Sürücü

[IEEE raporu](rapor/rapor.pdf) · [Sunum](rapor/sunum.pdf) · [Kayıt defteri](veri/kayit_defteri.csv) · [Ölçüm sonuçları](deney/odunlesim.csv)

[İlk demo videosu · tek LED](https://youtube.com/shorts/mwbZaM5R_Fs) · [Bağımsız test tahminleri](deney/bagimsiz_test/tahminler.csv)

## Amaç ve sistem mimarisi

Sistem durgunluk, yatay sallama ve ön kol dönüşünü üç ayrı LED ile gösterir. ESP32 DEVKIT V1, MPU6050’den 50 Hz hızla aldığı altı eksenli ölçümleri UART üzerinden Raspberry Pi 4’e iletir. Raspberry Pi, 28 özellikten oluşan her pencereyi ONNX Runtime ile sınıflandırır. Oylama ve jiroskop denetiminden geçen karar, ESP32 üzerindeki üç renkli göstergeye yansır.

![Sensörden LED’e veri ve komut akışı](rapor/sekiller/akis.png)

## Random Forest ve ONNX

Üç ivme ve üç açısal hız bileşenine ivme büyüklüğü eklenir. Her sinyalin ortalaması, standart sapması, minimumu ve maksimumu hesaplanır. Eğitim ve çıkarım aynı [özellik kodunu](pi/ozellik.py) kullanır. Her pencere uzunluğu için 101 ağaçlı ayrı bir Random Forest eğitilmiştir (tohum 42). ONNX Runtime girişleri 28 özellik içerir. Adım 25 örnektir. 50 örnekli pencereler yarı yarıya örtüşür.

| Pencere | Model | Eğitim / test penceresi (21 Aralık) | İlk test makro F1 | Dönüş duyarlılığı |
|---|---|---:|---:|---:|
| 0,5 s | [25 örnek, canlı](model/25/model.onnx) | 500 / 150 | 0,9666 | %92,00 |
| 1 s | [50 örnek](model/model.onnx) | 490 / 147 | 0,9317 | %83,67 |

## Veri toplama ve test ayrımı

21 Aralık 2026’da K1, üç hareketten beşer adet 25 saniyelik kayıt üretti (18.750 örnek). Jiroskop sınırına gelen iki dönüş kaydı saklandı ve analiz dışında bırakıldı. [Eğitim kodu](pi/egit.py) yalnızca veri/kayit_defteri.csv içindeki kabul edilmiş kayıtları, pencerelemeden önce ayırır. Her sınıfın son geçerli dosyası test, kalan 10 dosya eğitim içindir. Matrisler [25 örnek](deney/test_25.json) ve [50 örnek](deney/test_50.json) dosyalarında yer alır.

26 Aralık 2026 kayıtları [ayrı test dizininde](bagimsiz_test_20261226) saklanır. Aynı kişi üç durgun, üç sallama, üç ilk dönüş ve üç kontrollü dönüş kaydı üretti (15.000 örnek). Bunlar eğitim listesinde yoktur. Modeller ve eşikler değiştirilmedi.

## İlk deney sonuçları · 21 Aralık 2026

| Ölçüt | 0,5 s · 25 örnek | 1 s · 50 örnek |
|---|---:|---:|
| Model doğruluğu | **%96,67** (145/150) | %93,20 (137/147) |
| ONNX ve scikit-learn etiket uyumu | 150/150 | 147/147 |
| Çıkarım ortancası / p95 (ms) | 0,0642 / 0,0900 | 0,0617 / 0,0692 |
| Pi içinde ortanca / en büyük (ms) | 1,977 / 2,445 | 2,009 / 2,528 |
| Fiziksel tepki ortancası / en büyük (ms) | 781,25 / 983,33 | 816,67 / 995,83 |
| Geçerli fiziksel geçiş | 10 | 13 |

**Canlı servis 25 örnekli modeli kullanır.** İlk test doğrulukları ham model tahminlerine aittir. Fiziksel tepki tek LED’li ilk sürümde yalnızca durgunluktan sallamaya geçiş için ölçüldü. Bağımsız bir UART/ACK süresi veya ikinci gün fiziksel gecikmesi ölçülmedi.

[İlk video ölçüm yöntemi](deney/IMG_3275.md) ve [ikinci video ölçüm yöntemi](deney/IMG_3276.md) ile [ham kare numaraları](deney/tepki_suresi.csv) depodadır. Ham ağır çekim dosyaları ve ayrı demo videosu bu depoya eklenmedi.

## Bağımsız test · 26 Aralık 2026

| Ölçüt | 0,5 s | 1 s |
|---|---:|---:|
| Ham doğruluk | %68,50 (411/600) | %90,31 (531/588) |
| Nihai doğruluk | %96,33 (578/600) | **%97,28 (572/588)** |
| Ham makro F1 | 0,5964 | 0,8937 |
| Nihai makro F1 | 0,9755 | 0,9874 |
| Nihai yanlış sınıf / belirsiz | 8 / 14 | 0 / 16 |

![İkinci gün ham ve nihai doğruluklar](rapor/sekiller/bagimsiz.png)

Belirsiz kararlar başarısız sayılır. Makro F1 üç gerçek sınıfın ortalamasıdır. Dosya başında oy geçmişi sıfırlanır. Her kaydın ilk penceresi belirsizdir. Kısa modelde 150 sallama penceresinden 144’ü ham tahminde dönüş oldu. Nihai kararda 147 sallama doğru, 3 belirsiz çıktı. Uzun modelin 16 belirsiz sonucu vardır.

Bir örnekte en az bir jiroskop ekseninin mutlak değeri 249 derece/s veya üzerindeyse o örnek bir kez sayıldı. Kronolojik ilk üç dönüşte oranlar %9,12, %3,12 ve %50,08 oldu. Kontrollü üç dönüşte %0,16, %2,64 ve %0,16 bulundu. Sınıra yakınlık kesin doygunluğu kanıtlamaz. Altı kayıt da değerlendirmede kaldı.

## Keşifsel ablasyon ve eşik analizi

21 Aralık test dosyalarından [ablasyon](deney/ablation_sonuclari.csv) ve [eşik taraması](deney/esik_analizi.csv) üretildi.

| Yöntem | 0,5 s | 1 s |
|---|---:|---:|
| A · Ham model | %96,67 | %93,20 |
| B · Grup eşiği | %96,67 | %93,20 |
| C · Eşik ve oylama | %98,00 | %91,16 |
| D · Tam karar | %96,00 | %95,24 |

C hareket grubundaki yüksek olasılıklı sınıfı seçer. D dönüş adayında açı ve dönüş olasılığı koşullarını birlikte kullanır. Fark yalnız jiroskopa atfedilemez. Ayrı taramada durgunluk ve hareket grubu olasılık eşikleri %50–95 arasında beşer puan arayla denendi (2 × 10 koşul). %55–90 arasında doğruluk değişmedi. %95’te kısa modelde 1 belirsiz karar oluştu ve doğruluk %96 oldu. Canlı grup eşiği %55 olarak kaldı.

## 29 Aralık 2026 · Üç LED ve canlı denemeler

K1 ile renkler kontrol edildi. Ardından eğitimde yer almayan K2, K3 ve K4, anonim sonuçların kullanımına izin vererek aynı hareketleri uyguladı. Gözlemci renkleri genel olarak hareketlerle uyumlu buldu. Kısa ara kararlar da görüldü. Gerçek hareketlerin zamanları bağımsız etiketlenmediği için gönüllülere doğruluk puanı verilmedi. Model ve karar eşikleri korunarak yalnızca nihai kararın LED komutuna dönüşümü değiştirildi.

[İzinli gözlem özeti ve sistem testleri](deney/canli_20261229/README.md) · [Ayrı canlı kayıt defteri](deney/canli_20261229/kayit_defteri.csv)

## Sınırlılıklar

Doğruluk ve makro F1 yalnız K1’in iki ayrı gündeki kayıtlarından hesaplandı. İlk gün sensör elde tutuldu, sabitleme son aşamada yapıldı. Gün, hareket hızı ve tutuş etkileri ayrılamaz. K2–K4 denemelerinde kişi bazında doğruluk ölçülmedi. İkinci günün yarısı dönüş pencereleridir. İlk günkü dengeli test sonuçlarıyla karşılaştırırken sınıf dağılımını dikkate alın. İlk gün karar kuralını geliştirmek için de incelendi.

## Mac · Eğitim çalıştırmadan tekrarlanabilirlik

Teslim ZIP’ini açın. Terminal’de proje kökünden Python 3.12 ile çalıştırın.

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r pi/gereksinimler.txt
    python pi/sonuc_kontrol.py
    python pi/bagimsiz_test.py

İlk betik CSV ve PNG bütünlüğünü, matrisleri, ölçüm özetlerini ve jiroskop oranlarını kontrol eder. İkincisi 1.188 pencereyi mevcut ONNX modelleriyle tekrar değerlendirip özgün tahmin satırlarıyla karşılaştırır. Dosya yolları betik konumuna bağlıdır. Python optimizasyon bayrağını kullanmayın.

Ablasyon ve eşik taraması yeniden çalıştırılırsa sonuç CSV’leri yazılır. Özgün dosyaları korumak için ayrı bir kopyada şu komutları kullanın.

    python pi/ablation.py
    python pi/esik_analizi.py

İlk Pi kurulumunda dogrula.py bulunmuyordu. Bu betik geçici klasörde yeniden eğitim yapar. test_f1.py de sentetik eğitim içerir. İkisi de yukarıdaki eğitimsiz denetimin parçası değildir. egit.py model dosyalarının üzerine yazabileceği için mevcut asıl çalışma klasöründe çalıştırılmamalıdır. Eğitim gösterimi için depoyu geçici bir klasöre kopyalayıp o kopyada `python pi/egit.py` çalıştırın.

## Hareketler ve gösterge

İlk gün sensör elde tutuldu. Kabloları germeden aynı tutuşu ve başlangıç yönünü koruyun. Seri haberleşme sırasında sensörün hareketini kısıtlamayın.

| Etiket | Uygulama | LED |
|---|---|---|
| durgun | Ön kol yatay, el hareketsiz | Yeşil · 3 |
| sallama | Avuç aşağı, bileği çevirmeden sağa sola taşı | Sarı · 1 |
| donus | Dirsek sabit, avucu dönüşümlü olarak yukarı ve aşağı çevir | Kırmızı · 2 |
| belirsiz | Geçerli karar yok | Tümü sönük · 0 |

## Donanım ve pin bağlantıları


| ESP32 pini | Bağlandığı yer | Not |
| --- | --- | --- |
| GPIO17 (TX2) | Pi pin 10 (GPIO15 RXD) | çapraz |
| GPIO18 | Pi pin 8 (GPIO14 TXD) | çapraz |
| GND | Pi pin 6 (GND) | ortak toprak zorunlu |
| 3V3 | MPU-6050 VCC | 3,3 V |
| GND | MPU-6050 GND | |
| GPIO21 | MPU-6050 SDA | I²C |
| GPIO22 | MPU-6050 SCL | I²C |
| GPIO4 | 330 Ω → sarı LED → GND | sallama |
| GPIO23 | ayrı seri direnç → kırmızı LED → GND | dönüş |
| GPIO19 | ayrı seri direnç → yeşil LED → GND | durgun |


Kartları ayrı USB ile besle. Yalnızca ortak GND ve UART sinyallerini kartlar arasında bağla.

## UART protokolü ve ESP32

115200 baud, 8N1 kullanılır. Örnek çerçeve biçimi `$IMU,t_ms,ax,ay,az,gx,gy,gz*HH` şeklindedir. Gövde baytlarının XOR toplamı iki onaltılık basamakla yazılır ve satır CRLF ile biter. Pi, LED komutunda 0 (kapalı), 1 (sarı), 2 (kırmızı) veya 3 (yeşil) gönderir. Örneğin GPIO19 için mesaj gövdesi `LED,3` olur. ESP32 diğer çıkışları önce kapatır. Pi ve ESP32 yazılımlarını birlikte güncelleyin. Pi komutu gönderir, kart ACK veya ERR yanıtı verir. İvme 16384’e, açısal hız 131’e bölünür. Vizeden farklı olarak sensör yoksa ERR,MPU üretilir, 500 ms arayla yeniden deneme yapılır ve komut kesilirse yaklaşık 1,5 s sonra tüm LED’ler kapatılır.

[ESP32 DEVKIT V1 yazılımı](esp32/main/main.c) ve [Pi çıkarım kodu](pi/cikarim.py) aynı dört komut değerini kullanır. Tek LED sürümünden geçerken iki cihazın da güncel sürümü kullanması gerekir. Yeni bir kart için ESP-IDF ortamını etkinleştirdikten sonra depo kökünden aşağıdaki komutları çalıştırın. USB aygıtını kendi kartınıza göre seçin.

    cd esp32
    idf.py build
    idf.py -p /dev/cu.usbserial-0001 flash
    cd ..

K1’in ilk oturumuna ait CSV ve günlüklerdeki 0/1 alanları tarihsel tek LED komutlarıdır. 29 Aralık yazılımında LED kodu fiziksel olarak ölçülmüş ışık değeri değil, Pi’nin gönderdiği komuttur.

## Raspberry Pi · Kurulum ve çalıştırma

64 bit Debian 13 üzerinde proje dizini ~/final-2430131009 olmalıdır. Seri konsolu kapatın, UART donanımını açın ve dialout grubunu doğrulayın. İlk kurulumda Pi üzerinde aşağıdaki komutları kullanın. Hazır modeller pakettedir.

    cd ~/final-2430131009
    python3 -m venv ~/yz
    ~/yz/bin/python -m pip install -r pi/gereksinimler.txt

Elle çalıştırmadan önce çalışan yz servisini durdurun. UART’ı aynı anda yalnızca bir süreç açmalıdır. Ctrl+C ile elle çalıştırmayı bitirin.

    ~/yz/bin/python pi/cikarim.py --pencere 25

## Karar mekanizması

Durgun olasılığı ya da iki hareket olasılığının toplamı en az 0,55 olmalıdır. Dönüş için ayrıca dönüş olasılığı en az 0,40 olmalı ve geniş açılı hareket algılanmalıdır. Son iki saniyedeki jiroskop örneklerinden durgunluk sapması çıkarılıp eksen bazında integral alınır. Eksenlerdeki açı aralıklarının Öklid normu 65 dereceye ulaşınca geniş hareket başlar, 40 derecenin altında biter. Bu değer yaklaşık bir hareket göstergesidir. Son üç oydan ikisi aynı geçerli sınıf olmalıdır. Çoğunluk kaybında eski karar en fazla iki adım korunur.

`python pi/tekrar.py` her kayıt için pencere boyunu, sınıfı, kayıt saatini, doğru karar sayısını, toplam karar sayısını, sırasıyla sarı, kırmızı ve yeşil komut sayılarını ve durum değişimi sayısını yazdırır. Red kayıtları da tanı amacıyla oynatılır. Eşikler bu kayıtlara bakılarak seçildiğinden sonuçlar bağımsız başarı ölçümü değildir.

## Süre kayıtları

[Çıkarım](deney/cikarim_suresi.csv), [Pi içi süreler](deney/pi_suresi.csv) ve [deney koşulları](deney/kosullar.txt) ilk güne aittir. olcum.py yeni ölçümlerle dosya yazdığı için salt doğrulama sırasında kullanılmaz.

## Raspberry Pi · systemd ve hata yönetimi

Servis 25 örnekli modeli ve mevcut kullanıcının ev dizinini kullanır. Kullanıcı yöneticisinin açılışta başlaması için linger etkin olmalıdır. Kurulumdan önce aynı portu kullanan elle başlatılmış süreçleri durdur.

    mkdir -p ~/.config/systemd/user
    install -m 644 pi/yz.service ~/.config/systemd/user/yz.service
    loginctl enable-linger "$USER"
    systemctl --user daemon-reload
    systemctl --user enable --now yz
    systemctl --user status yz
    tail -f deney/yz.log

Yeniden başlatma testi geçti. Pi’nin açılış kimliği değişti. yz kullanıcı servisi elle başlatılmadan etkinleşti ve yeni ölçümlerden durgun kararı üretti. 21 Aralık tarihli ilk sürümün önceki ve sonraki kayıtları deney/yeniden_baslatma.txt içindedir. Kullanıcı günlüğünde kayıt görünmediğinden uygulamanın yz.log dosyası kullanıldı. Üç LED davranışı 29 Aralık’ta canlı denemede doğrulandı. USB kesintisinde servis aynı süreçte kaldı. Yeni kararların geri geldiği günlükte görüldü.

Ctrl+C günlük izlemeyi sonlandırır. sudo reboot sonrası servis durumunu tekrar denetle. UART kesilince üç LED’in söndüğünü ve hatanın deney/yz.log dosyasına yazıldığını doğrula. Yeniden bağla ve sallama yap. Pi portu açsa bile ESP32'den veri gelmediğinde bir saniye sonra güvenli duruma geçer, iki saniye sonra tekrar dener.

## Mac · Belgeleri yeniden üretme

Projede hazır PDF’ler ve kaynakları bulunur. Şekiller için Matplotlib, sunum için ReportLab ile Arial, rapor için Tectonic ile Times New Roman gerekir. Aşağıdaki komutlar proje kökünde çalışır. Yeni deneylerde metindeki sonuçların da güncellenmesi gerekir.

    python -m pip install reportlab
    python rapor/sekiller.py
    python rapor/belge.py
    cd rapor
    tectonic rapor.tex

## Yapay zekâ kullanım beyanı ve kaynaklar

Vize yazılımı ve ders şablonu temel alındı. ESP32 yazılımı, Python betikleri, testler, rapor ve sunumda OpenAI Codex desteği kullanıldı. Fiziksel ölçümler ve kamera görüntüleri proje düzeneğinden alındı. Yöntemin kaynakları raporda yer alıyor.

## İlk sürümün fiziksel USB kesintisi (21 Aralık)

İlk denemede ESP32 sensörü açılışta bulamadı. Sensör başlatma işlemini tekrarlayan sürümle USB çıkarılıp yeniden takıldı. Pi 15:43:42,742’de veri kaybını bildirdi. Son port açılışı 15:43:53,923’te, ilk çıkarım 15:43:54,413’te ve ilk kararlı durgun kararı 15:43:54,913’te gerçekleşti. Servis aynı süreçte (PID 1295) çalıştı, yeniden başlatma sayısı sıfır kaldı. Kablonun takıldığı an ayrıca ölçülmedi. Ham günlük deney/kablo_testi.txt dosyasındadır.
