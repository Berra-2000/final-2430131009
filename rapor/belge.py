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
txt(42,211,'Üç hareket, üç ayrı LED',23,'B',teal)
txt(42,171,'50 Hz sensör verisinden canlı karara',19,'A',muted,380)
def lambalar(x,y,gap):
    for i,(color,a,b) in enumerate([('#169760','Durgun','Yeşil   /   GPIO19'),('#E8B120','Sallama','Sarı   /   GPIO4'),('#D83E42','Dönüş','Kırmızı   /   GPIO23')]):
        yy=y-i*gap
        c.setFillColor(HexColor(color))
        c.circle(x,yy,23,stroke=0,fill=1)
        txt(x+46,yy+4,a,23,'B')
        txt(x+46,yy-23,b,18,'A',muted)
lambalar(585,384,103)
txt(553,105,'Belirsiz kararda üç LED de söner.',16,'A',muted)
line(86)
txt(42,45,'Ayşe Berra Özdamar     •     2430131009',17,'B')
txt(748,45,'Dr. Murat Sürücü',16,'A',teal)
c.showPage()
page(2,'SİSTEM TASARIMI','ESP32 ölçüyor, Raspberry Pi karar veriyor')
pic('akis.png',39,180,873,214)
for x,h,s in [(42,'Sensör','GPIO21 ve GPIO22 üzerinden 50 Hz ölçüm'),(340,'Seri bağlantı','GPIO17 ve GPIO18 ile Pi’nin 10 ve 8 numaralı pinleri'),(646,'Işık','Her renk ayrı bir GPIO ve seri direnç kullanır.')]:
    note(x,156,h,s,260)
c.showPage()
page(3,'VERİ TOPLAMA','K1 ile iki günde 27 kayıt, üç gönüllüyle canlı deneme')
pic('hareket.png',35,85,525,300)
note(585,368,'21 Aralık 2026','18.750 örnek toplandı. İki kaydı dışladık, 10 kayıtla eğittik ve 3 kayıtla test ettik.',328)
note(585,250,'26 Aralık 2026','15.000 yeni örnek aldık. Üç durgun, üç sallama ve altı dönüş kaydı yalnızca testte kullanıldı.',332)
note(585,125,'29 Aralık 2026','Model sabit kaldı. Üç gönüllü (K2–K4) hareketleri denedi.',333)
c.showPage()
page(4,'MODEL VE KARAR','Histerezis aynı açıda önceki durumu korur')
txt(42,375,'7 sinyal × 4 istatistik = 28 özellik',21,'B',teal)
txt(501,375,'101 ağaç   •   500 ms karar aralığı',21,'B',teal)
txt(42,323,'Aynı 50° değerine iki farklı yönden ulaşalım.',21,'B')
for y,l,r in [(266,'30°   →   50°','Geniş hareket henüz başlamadı.'),(217,'70°   →   50°','Geniş hareket sürüyor.')]:
    txt(42,y,l,24,'B',teal)
    txt(320,y,r,22,'A')
line(185)
note(42,148,'Açı histerezisi','Geniş hareket 65° ve üzerinde başlar, 40° altına inince sona erer.',399)
note(501,148,'Çoğunluk oylaması','Son üç oydan ikisi aynı geçerli sınıfı gösterirse karar güncellenir.',414)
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
page(7,'FİZİKSEL TEPKİ VE BAĞLANTI','Sallama başladığında LED ne kadar sürede yandı?')
pic('tepki.png',38,125,552,270)
note(604,362,'21 Aralık • Tek LED','Kısa pencerede ortanca 781 ms, uzun pencerede 817 ms. Her iki model de 500 ms arayla karar verdi.',313)
note(604,209,'29 Aralık • Üç LED','Pi açılınca servis otomatik başladı. USB geri geldiğinde aynı süreç yeniden karar üretti.',315)
txt(42,82,'23 geçiş durgunluktan sallamaya aittir. Üç LED ile fiziksel tepki süresi yeniden ölçülmedi.',17,'A',muted)
c.showPage()
page(8,'SONUÇ VE CANLI GÖSTERİM','Üç gönüllü, üç hareket ve sabit bir model')
lambalar(69,350,96)
note(396,373,'K2, K3 ve K4','Renkler genel olarak hareketlerle uyumluydu. Kısa ara kararlar da görüldü.',516)
note(396,252,'Sonuçların sınırı','Hareketlerin zamanı ayrıca etiketlenmedi. Doğruluk sonuçları yalnızca K1’e ait.',510)
txt(396,129,'Canlı servis 25 örnekli modeli kullanıyor.',19,'B',ink)
url='https://youtube.com/shorts/mwbZaM5R_Fs'
txt(42,76,'İlk demo videosu (tek LED)   •   '+url,16,'B',teal)
c.linkURL(url,(40,68,660,99),relative=0)
c.save()
