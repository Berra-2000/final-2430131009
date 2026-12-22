"""PDF sunumunu üretir. Makale için tectonic rapor.tex çalıştırın."""
from pathlib import Path
import os, json
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
from reportlab.lib.colors import HexColor

os.chdir(Path(__file__).resolve().parent)
for key,name in [('A','Arial'),('B','Arial Bold')]:
    fm.registerFont(TTFont(key,os.getenv(key+'_FONT','/System/Library/Fonts/Supplemental/'+name+'.ttf')))
c=Canvas('sunum.pdf',pagesize=(960,540))
c.setTitle('MPU6050 ile gerçek zamanlı hareket sınıflandırma')
c.setAuthor('Ayşe Berra Özdamar')
ink='#102F42'
teal='#006C63'
muted='#405D6B'
orange='#A74115'
def txt(x,y,s,size=18,font='A',color=ink,w=None):
    c.setFont(font,size)
    c.setFillColor(HexColor(color))
    for line in simpleSplit(s,font,size,w or 922-x):
        assert x+fm.stringWidth(line,font,size)<955 and y>8,(line,y)
        c.drawString(x,y,line)
        y-=size*1.26
    return y
def pic(name,x,y,w,h):
    c.drawImage('sekiller/'+name,x,y,w,h,mask='auto',preserveAspectRatio=True)
def line(y):
    c.setStrokeColor(HexColor('#B2C9C8'))
    c.line(42,y,918,y)
def page(n,section,title):
    txt(42,502,'F1     /     '+section,14,'B',teal)
    txt(862,502,f'0{n} / 08',14,'B',teal)
    line(486)
    assert txt(42,430,title,33,'B')>378,title
    line(54)
    txt(42,25,'Ayşe Berra Özdamar     •     2430131009',13,'A',muted)
    txt(731,25,'İleri Gömülü Sistemler',14,'A',muted)
def note(x,y,title,desc,w):
    txt(x,y,title,21,'B',teal,w)
    return txt(x,y-29,desc,18,'A',ink,w)
txt(42,495,'İLERİ GÖMÜLÜ SİSTEMLER     /     F1',15,'B',teal)
line(474)
txt(42,385,'MPU6050 ile',40,'B')
txt(42,335,'gerçek zamanlı',40,'B')
txt(42,285,'hareket sınıflandırma',38,'B')
txt(42,216,'Tek LED ile durgunluk, sallama ve ön kol dönüşü nasıl gösterilir?',22,'A',muted,370)
pic('duzenek.jpg',446,125,480,310)
txt(448,118,'Sallama deneyinde LED sürekli yanıyor.',15,'A',muted)
line(86)
txt(42,45,'Ayşe Berra Özdamar     •     2430131009',17,'B')
txt(748,45,'Dr. Murat Sürücü',16,'A',teal)
c.showPage()
page(2,'SİSTEM TASARIMI','ESP32 ölçüyor, Raspberry Pi karar veriyor')
pic('akis.png',39,180,873,214)
for x,h,s in [(42,'Sensör','GPIO21 ve GPIO22 üzerinden 50 Hz ölçüm'),(340,'Seri bağlantı','GPIO17 ve GPIO18 ile Pi’nin 10 ve 8 numaralı pinleri'),(646,'Işık','GPIO4 çıkışında 330 Ω direnç ve harici LED')]:
    note(x,156,h,s,260)
c.showPage()
page(3,'VERİ TOPLAMA','15 kayıttan 13’ü değerlendirmeye alındı')
pic('hareket.png',35,85,539,305)
note(595,363,'18.750 örnek','Tek kişi, tek oturum. Her hareket için beş kez 25 saniye veri alındı.',316)
note(595,253,'İki kayıt dışlandı','İki dönüş kaydında jiroskop ölçüm sınırına ulaştı.',316)
note(595,156,'10 eğitim, 3 test','Her sınıfın son geçerli kaydı bütünüyle teste ayrıldı.',316)
c.showPage()
page(4,'MODEL VE KARAR','Her yarım saniyede bir yeni karar')
for x,t,s in [(42,'7','sinyal'),(247,'28','özellik'),(466,'101','karar ağacı'),(702,'3','hareket sınıfı')]:
    txt(x,312,t,60,'B',teal)
    txt(x,275,s,19,'B')
line(244)
note(42,201,'Aynı özellikler','Üç ivme, üç açısal hız ve ivme büyüklüğü için ortalama, standart sapma, minimum ve maksimum hesaplandı.',397)
note(500,201,'Aynı tahminler','scikit-learn ve ONNX Runtime, iki modelin 297 test penceresinde de aynı sınıfı seçti. Canlı kararda son üç oydan ikisi aranıyor.',412)
c.showPage()
page(5,'MODEL BAŞARISI','Kısa pencerede hata sayısı 10’dan 5’e indi')
for x,n,caption in [(42,50,'1 s     •     %93,20'),(495,25,'0,5 s     •     %96,67')]:
    data=json.loads(Path('../deney/test_'+str(n)+'.json').read_text())
    txt(x,366,caption,24,'B',teal)
    for i,lab in enumerate(['Durgun','Sallama','Dönüş']):
        txt(x+117+98*i,322,lab,16,'B',muted)
        txt(x,278-51*i,lab,17,'B')
        for j,v in enumerate(data['matris'][i]):
            col=teal if i==j else ('#FCE0CE' if v else '#EFF4F5')
            c.setFillColor(HexColor(col))
            c.rect(x+104+98*j,263-51*i,95,48,stroke=0,fill=1)
            txt(x+141+98*j,278-51*i,str(v),21,'B','#FFFFFF' if i==j else (orange if v else muted))
txt(42,117,'Satırlar gerçek hareketi, sütunlar modelin tahminini gösteriyor.',17,'A',muted)
txt(42,80,'En sık hata, dönüşün sallama sanılmasıydı. Kısa pencerede bu sayı 8’den 4’e indi.',19,'B')
c.showPage()
page(6,'FİZİKSEL TEPKİ','Ortanca tepki süresi 817 ms’den 781 ms’ye indi')
pic('tepki.png',36,125,585,260)
note(642,350,'23 geçiş','Hareketin ilk karesi ile LED’in yandığı kare arasındaki fark 240’a bölündü.',270)
note(642,215,'Ortanca 1,98 ms','Kısa modelde çıkarım 0,064 ms sürdü. Bekleme süresini karar aralığı ve oylama belirliyor.',270)
txt(42,78,'Çizgiler ortancayı gösteriyor. İki dağılım örtüşüyor ve ölçümler tek kişiye ait.',17,'A',muted)
c.showPage()
page(7,'CANLI DENEME','Sallama sırasında LED neden yanıp söndü?')
pic('durgun.jpg',42,147,418,245)
txt(42,119,'Durgunlukta harici LED sönük.',16,'A',muted)
note(494,361,'Sorun','Model bazı sallama pencerelerinde dönüş tahmini yaptı.',411)
note(494,266,'Düzeltme','Dönüş için jiroskopla geniş açı kontrolü eklendi. 65° ile başlıyor, 40° altında bitiyor.',415)
note(494,151,'Gözlem','Sallamada LED sürekli yandı. Ön kol dönüşünde yanıp söndü.',411)
c.showPage()
page(8,'SONUÇ','Canlı sistemde 0,5 saniyelik modeli seçtik')
txt(42,325,'%96,67',53,'B',teal)
txt(42,283,'145 doğru tahmin / 150 test penceresi',18)
txt(494,325,'781 ms',53,'B',teal)
txt(494,283,'10 geçişte ortanca fiziksel tepki',18)
line(249)
note(42,203,'Açılış ve bağlantı testi','Pi açılınca servis başladı. ESP32 USB kablosu yeniden takıldığında aynı servis veri almaya devam etti.',391)
note(494,203,'Sonraki deney','Farklı günlerde ve yeni kişilerle hem modelin tahminlerini hem de LED kararlarını ayrı ayrı sınamak gerekiyor.',408)
c.save()
