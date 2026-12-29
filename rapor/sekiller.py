"""Rapor ve sunum şekillerini gerçek CSV kayıtlarından üret."""
from pathlib import Path
import csv
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

os.chdir(Path(__file__).parent)
ink,teal,orange = '#102F42','#00786E','#AC4916'
plt.rcParams.update({'font.size':10,'text.color':ink,'xtick.color':ink,
                     'ytick.color':ink,'axes.labelcolor':ink,'axes.edgecolor':'#9AABB2',
                     'axes.spines.top':False,'axes.spines.right':False})
def save(name):
    plt.savefig('sekiller/'+name+'.png',dpi=300,bbox_inches='tight',pad_inches=.07)
    plt.close()

fig,axes=plt.subplots(3,1,figsize=(5.7,3.25),sharex=True)
for ax,k,l,col in zip(axes,['durgun','sallama','donus'],['Durgun','Sallama','Dönüş'],[ink,teal,orange]):
    d=np.loadtxt(sorted(Path('../veri',k).glob('*.csv'))[0],delimiter=',',skiprows=1)[:500]
    ax.plot((d[:,0]-d[0,0])/1000,d[:,5],lw=1.1,color=col)
    ax.set(xlim=(0,10),ylim=(-240,240),yticks=[-200,0,200])
    ax.set_ylabel(l,rotation=0,labelpad=33,va='center',color=col,weight='bold')
    ax.grid(axis='x',alpha=.24)
axes[0].set_title('Y ekseninde açısal hız (°/s)',loc='left',fontsize=11)
axes[-1].set_xlabel('Zaman (s)')
save('hareket')
fig,ax=plt.subplots(figsize=(5.45,2.15))
for j,(n,c) in enumerate([(50,orange),(25,teal)]):
    with open('../deney/tepki_suresi.csv') as f:
        t=sorted(1000*(int(r['led_kare'])-int(r['baslangic_kare']))/int(r['kare_hizi']) for r in csv.DictReader(f) if int(r['pencere'])==n)
    seen=[]
    for v in t:
        h=0
        while any(abs(v-x)<14 and y==h for x,y in seen):h+=1
        seen.append((v,h))
        ax.scatter(v,j+h*.16,color=c,s=32,zorder=4)
    m=np.median(t)
    ax.vlines(m,j-.21,j+.45,lw=2,color=ink)
    ax.text(m,j+.52,('%0.2f'%m).replace('.',',')+' ms',ha='center',weight='bold',fontsize=10)
ax.set(yticks=[0,1],yticklabels=['1 s (13)','0,5 s (10)'],ylim=(-.35,1.85),xlim=(510,1040),xlabel='Hareket başlangıcından LED yanana kadar geçen süre (ms)')
ax.grid(axis='x',alpha=.35)
save('tepki')
fig,ax=plt.subplots(figsize=(6.4,2.35))
ax.set(xlim=(-0.3,10.55),ylim=(0,4));ax.axis('off')
for x,t in [(1.25,'MPU6050\n6 eksen'),(5,'ESP32\nÖrnekleme'),(8.75,'Pi 4\nSınıflandırma')]:
    ax.text(x,2.95,t,ha='center',va='center',weight='bold',fontsize=12,bbox=dict(boxstyle='square,pad=.55',fc='#EFF7F6',ec=teal))
def arrow(p,q):
    ax.annotate('',xy=q,xytext=p,arrowprops=dict(arrowstyle='-|>',lw=1.5,color=ink))
arrow((2.31,2.95),(3.68,2.95));arrow((6.34,2.95),(7.25,2.95))
ax.text(3,3.32,'I²C',ha='center');ax.text(6.82,3.32,'UART',ha='center')
ax.plot([8.75,8.75,5],[2.15,1.1,1.1],color=ink,lw=1.5)
arrow((5,1.08),(5,2.12));ax.text(6.87,.62,'LED komutu',color=teal,weight='bold',ha='center',fontsize=12)
ax.plot([4.27,4.27],[2.15,1.1],color=ink,lw=1.5)
arrow((4.3,1.1),(2.02,1.1));ax.text(3.12,1.42,'GPIO 4, 23, 19',ha='center',fontsize=9)
ax.text(1.12,1.1,'3 LED',ha='center',va='center',fontsize=13,weight='bold',color=orange)
save('akis')

# Bağımsız test, ham ve son karar. Belirsizler paydada kalır.
with open('../deney/bagimsiz_test/tahminler.csv') as f:
    tahmin=list(csv.DictReader(f))
fig,ax=plt.subplots(figsize=(6,2.6))
for n,y in [('25',1),('50',0)]:
    grup=[r for r in tahmin if r['pencere']==n]
    for dy,key,col in [(.19,'ham_tahmin',orange),(-.19,'son_karar',teal)]:
        acc=100*sum(r['gercek']==r[key] for r in grup)/len(grup)
        ax.barh(y+dy,acc,.31,color=col)
        ax.text(acc-1.4,y+dy,('%'+format(acc,'.2f')).replace('.',','),ha='right',va='center',color='white',weight='bold')
ax.set(xlim=(0,100),yticks=[1.19,.81,.19,-.19],
       yticklabels=['0,5 s   Ham','Nihai','1 s   Ham','Nihai'],xlabel='Tüm pencerelerde doğruluk (%)')
ax.set_axisbelow(True)
ax.grid(axis='x',alpha=.25)
save('bagimsiz')
