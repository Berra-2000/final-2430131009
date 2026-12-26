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
page(3,'VERİ TOPLAMA','Aynı katılımcıdan iki farklı günde 27 kayıt')
pic('hareket.png',35,85,525,300)
note(585,368,'21 Aralık 2026','18.750 örnek toplandı. İki kaydı dışladık, 10 kayıtla eğittik ve 3 kayıtla test ettik.',328)
note(585,250,'26 Aralık 2026','15.000 yeni örnek aldık. Üç durgun, üç sallama ve altı dönüş kaydı yalnızca testte kullanıldı.',332)
note(585,125,'Sabit model','İkinci gün model ağırlıkları ve karar eşikleri değişmedi.',333)
c.showPage()
page(4,'MODEL VE KARAR','Random Forest her yarım saniyede bir tahmin üretiyor')
for x,t,s in [(42,'7','sinyal'),(247,'28','özellik'),(466,'101','karar ağacı'),(702,'3','hareket sınıfı')]:
    txt(x,312,t,60,'B',teal)
    txt(x,275,s,19,'B')
line(244)
note(42,201,'Aynı özellikler','Üç ivme, üç açısal hız ve ivme büyüklüğü için ortalama, standart sapma, minimum ve maksimum hesaplandı.',397)
note(500,201,'Nihai karar','ONNX olasılıkları, 0,55 grup eşiği ve açı kontrolüyle aday sınıf seçiliyor. Son üç oydan ikisi aynıysa karar güncelleniyor.',412)
c.showPage()
page(5,'21 ARALIK   /   HAM MODEL','İlk testte kısa model 150 pencerenin 145’ini tanıdı')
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
page(6,'26 ARALIK   /   BAĞIMSIZ TEST','İkinci gün uzun model %97,28 nihai doğruluğa ulaştı')
pic('bagimsiz.png',30,133,552,260)
note(599,359,'0,5 s   •   578 / 600','Ham model 144 sallamayı dönüş sandı. Nihai kararda 8 yanlış sınıf ve 14 belirsiz sonuç kaldı.',319)
note(599,211,'1 s   •   572 / 588','Nihai kararda yanlış sınıfa atama olmadı. 16 belirsiz sonuç doğruluğu %97,28’e indirdi.',318)
txt(42,82,'Belirsiz kararlar başarısız sayıldı. Nihai makro F1 kısa modelde 0,9755, uzun modelde 0,9874.',17,'A',muted)
c.showPage()
page(7,'21 ARALIK   /   FİZİKSEL TEPKİ','Sallama başladığında LED ne kadar sürede yandı?')
pic('tepki.png',38,125,552,270)
note(604,362,'23 geçiş','Kısa pencerede ortanca 781 ms, uzun pencerede 817 ms. Her iki model de 500 ms arayla karar verdi.',313)
note(604,209,'Bağlantı kesintisi','ESP32 sensörü 500 ms arayla yeniden arıyor. USB geri geldiğinde Pi servisi yeniden başlamadan veri aldı.',315)
txt(42,82,'Süreler durgunluktan sallamaya geçişe ait. İkinci gün yeni fiziksel tepki ölçümü yapılmadı.',17,'A',muted)
c.showPage()
page(8,'SONUÇ VE DEMO','Canlı servis 25 örnekli modeli kullanıyor')
note(42,364,'Model seçimi','İlk gün kısa model daha doğruydu. İkinci gün uzun modelin nihai doğruluğu 0,95 yüzde puan daha yüksekti.',405)
note(503,364,'Sınırlar','İki günün kayıtları aynı kişiye ait. Sensör son aşamada sabitlendi. Başka bir kişide başarı ölçülmedi.',410)
line(221)
txt(42,177,'Demo videosu',22,'B',teal)
url='https://youtube.com/shorts/mwbZaM5R_Fs'
txt(42,132,url,24,'B',ink)
c.linkURL(url,(40,121,620,163),relative=0)
txt(42,82,'Durgunlukta LED sönüyor, sallamada sürekli yanıyor ve dönüşte yanıp sönüyor.',17,'A',muted)
c.save()
