"""README görsellerini sürümlenmiş EEG sonuçlarından yeniden üretir."""
import json
from html import escape
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "figures"
OUT.mkdir(parents=True, exist_ok=True)
EEG = ROOT / "eeg"
BG, GRID, FG, MUTED = "#0c1623", "#2b4055", "#f4f8fc", "#b3c7da"
MINT, BLUE, GOLD, PINK = "#62ebc0", "#81b9ff", "#ffc47a", "#ff958d"


def read(path):
    return json.loads((EEG / path).read_text(encoding="utf-8"))


def pct(fraction, digits=1):
    return "%" + f"{100*fraction:.{digits}f}".replace(".", ",")


def count(n):
    return f"{n:,}".replace(",", ".")


class Figure:
    def __init__(self, height, title, subtitle=None):
        self.items = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{height}" '
            f'viewBox="0 0 1000 {height}" role="img" aria-labelledby="title">',
            f'<title id="title">{escape(title)}</title>',
            '<style>text{font-family:Arial,Helvetica,sans-serif;font-variant-numeric:tabular-nums}</style>',
        ]
        self.rect(0, 0, 1000, height, BG, 20)
        if subtitle:
            self.text(36, 46, title, 27, FG, 700)
            self.text(36, 78, subtitle, 18, MUTED)

    def text(self, x, y, value, size=18, color=FG, weight=400, anchor="start"):
        self.items.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
                          f'font-weight="{weight}" text-anchor="{anchor}">{escape(str(value))}</text>')

    def rect(self, x, y, w, h, color, radius=4):
        self.items.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{color}"/>')

    def line(self, x, y, end, bottom, color=GRID, width=1, dash="none"):
        self.items.append(f'<line x1="{x}" y1="{y}" x2="{end}" y2="{bottom}" stroke="{color}" '
                          f'stroke-width="{width}" stroke-dasharray="{dash}"/>')

    def dot(self, x, y, color, radius=6, fill=None):
        self.items.append(f'<circle cx="{x}" cy="{y}" r="{radius}" fill="{fill or color}" '
                          f'stroke="{color}" stroke-width="2.5"/>')

    def save(self, name):
        (OUT / f"{name}.svg").write_text("\n".join(self.items + ["</svg>", ""]), encoding="utf-8")


def cover():
    f = Figure(280, "Vox Mentis — 22 EEG kanalının şematik yerleşimi")
    f.items.append('''<defs><radialGradient id="a"><stop stop-color="#144252"/>
    <stop offset="1" stop-color="#0c1623"/></radialGradient></defs>
    <ellipse cx="796" cy="140" rx="200" ry="137" fill="url(#a)"/>''')
    f.text(44, 55, "EEG   /   MOTOR İMGELEME", 17, MINT, 700)
    f.text(40, 132, "Vox Mentis", 74, FG, 700)
    f.text(44, 177, "Beyin sinyallerinden dört yönün sınıflandırılması", 23, MUTED)
    f.line(44, 207, 562, 207)
    f.text(44, 245, "22 kanal", 21, FG, 700)
    f.text(211, 245, "3 saniye", 21, FG, 700)
    f.text(375, 245, "4 hareket görevi", 21, FG, 700)
    f.dot(796, 140, "#648b9d", 112, "none")
    f.items.append('<path d="M782 29 L796 14 L810 29 M684 123 Q667 120 679 155 L685 158 '
                   'M908 123 Q925 120 913 155 L907 158" fill="none" stroke="#648b9d" stroke-width="2"/>')
    f.line(796, 30, 796, 250, "#436675", 1, "5 5")
    f.line(685, 140, 907, 140, "#436675", 1, "5 5")
    for y, size in [(67,1),(103,5),(140,7),(177,5),(207,3),(233,1)]:
        for i in range(-(size//2), size//2+1):
            x = 796+i*31
            if y == 140 and i in (-2, 0, 2):
                f.dot(x, y, MINT, 15, "#143c40")
                f.text(x, y+5, {-2:"C3",0:"Cz",2:"C4"}[i], 15, MINT, 700, "middle")
            else:
                f.dot(x, y, BLUE, 5, BG)
    f.save("vox-mentis")


def progress(cohort, report):
    f = Figure(367, "Aynı test kayıtlarında üç model",
               "Graz A02–A09   /   İkinci gün   /   2.304 deneme   /   Kişisel kalibrasyon yok")
    models = [("Tek katılımcı",cohort["paired"]["old"], MUTED),
              ("Graz grubu",report["paired"]["previous"],BLUE),
              ("Üç veri kaynağı",report["paired"]["group"], MINT)]
    for i,(name,s,color) in enumerate(models):
        y = 129 + 67*i
        f.text(36,y+8,name,20,FG,700)
        f.rect(233,y-12,595,25,GRID)
        f.rect(233,y-12,round(s["accuracy"]*595,2),25,color)
        f.text(963,y+9,pct(s["accuracy"],2),24,color,700,"end")
    x = 233 + 595/4
    f.line(x,100,x,292,FG,2,"4 5")
    f.text(233,324,"%0",17,MUTED,400,"middle")
    f.text(x,324,"Şans düzeyi  %25",17,FG,400,"middle")
    f.text(828,324,"%100",17,MUTED,400,"middle")
    f.save("modeller")


def persons(report):
    f = Figure(646, "İlk gün kalibrasyonu kimlerde işe yaradı?",
               "İkinci günün 8.592 denemesi   /   Her satır bir katılımcı   /   Sağ sütunda yüzde puan farkı")
    f.dot(43,116,BLUE,6,BG)
    f.text(60,122,"Kalibrasyonsuz",18,BLUE)
    f.dot(249,116,MINT)
    f.text(266,122,"Kalibrasyonlu",18,MINT)
    f.line(440,116,470,116,PINK,4)
    f.text(482,122,"Düşüş",18,PINK)
    persons = sorted((k[:3], s["group"]["accuracy"], s["calibrated"]["accuracy"])
                     for k,s in report["sessions"].items() if k.endswith("E"))
    for col in range(2):
        left = 34 + col*477
        x = lambda rate: left + 62 + 313*rate
        for v in (0,.25,.50,.75,1):
            f.line(x(v),171,x(v),620)
            f.text(x(v),160,pct(v,0),16,MUTED,400,"middle")
        for i,(name,old,new) in enumerate(persons[12*col:12*(col+1)]):
            y = 191+37*i
            f.text(left,y+6,name,17,FG,700)
            color = MINT if new>old else PINK if new<old else MUTED
            f.line(x(old),y,x(new),y,color,3)
            f.dot(x(old),y,BLUE,6,BG)
            f.dot(x(new),y,MINT,4 if abs(new-old)<.02 else 6)
            delta = 100*(new-old)
            f.text(left+450,y+6,f"{delta:+.1f}".replace(".",",") if delta else "0,0",17,color,700,"end")
    f.line(499,152,499,620)
    f.save("kalibrasyon")


def confusion(report):
    f = Figure(528,"Hangi yönler karışıyor?",
               "Satırlar gerçek görevi, sütunlar modelin tahminini gösterir. Her satırda 4.296 deneme var.")
    matrix = report["both"]["group"]["confusion"]
    labels = ["Sol", "Sağ", "İleri", "Geri"]
    f.text(38,131,"Gerçek yön",17,MUTED,700)
    for i,label in enumerate(labels):
        f.text(294+i*190,131,label,20,FG,700,"middle")
        f.text(38,195+i*88,label,21,FG,700)
        for j,val in enumerate(matrix[i]):
            x,y = 203+j*190,147+i*88
            frac = val/sum(matrix[i])
            color = MINT if i==j else GOLD if frac>=.24 else "#324e69" if frac>=.17 else "#1c3045"
            text = BG if i==j or frac>=.24 else FG
            f.rect(x,y,182,80,color,7)
            f.text(x+91,y+35,pct(frac),24,text,700,"middle")
            f.text(x+91,y+62,count(val),17,text,400,"middle")
    f.save("karisiklik")


def threshold(report):
    with np.load(EEG / "transfer/predictions.npz") as data:
        names = sorted(report["sessions"])
        p = np.concatenate([data[n+"_group"] for n in names])
        y = np.concatenate([data[n+"_y"] for n in names])
    valid = p.argmax(1)==y
    assert valid.sum()==report["both"]["group"]["correct"]
    f = Figure(460,"Skor eşiği yükseldikçe daha az karar çıkıyor",
               "24 katılımcı   /   İki gün   /   17.184 deneme   /   Kalibrasyonsuz tek pencere")
    x = lambda t: 93+(t-.25)*1230
    yaxis = lambda r: 381-246*r
    for left,label,color in [(88,"Yön önerilen denemelerin oranı",BLUE),(475,"Önerilen yönlerin doğruluğu",MINT)]:
        f.line(left,106,left+24,106,color,4)
        f.text(left+35,112,label,17,color,700)
    for rate in [0,.25,.5,.75,1]:
        f.text(74,yaxis(rate)+6,pct(rate,0),16,MUTED,400,"end")
        f.line(90,yaxis(rate),900,yaxis(rate))
    curves = [[],[]]
    for i in range(25,91):
        t = i/100
        use = p.max(1)>=t
        for points,val in zip(curves,[use.mean(),valid[use].mean()]):
            points.append(f"{x(t):.2f},{yaxis(val):.2f}")
        if i==75:
            assert use.sum()==len(y)-report["both"]["group"]["stopped"]
            f.line(x(t),130,x(t),381,FG,1.5,"5 5")
            for val,color,offset in [(use.mean(),BLUE,-13),(valid[use].mean(),MINT,30)]:
                f.dot(x(t),yaxis(val),color,7)
                f.text(x(t)+13,yaxis(val)+offset,pct(val,2),18,color,700)
    for points,color in zip(curves,[BLUE,MINT]):
        f.items.append(f'<polyline fill="none" stroke="{color}" stroke-width="4" points="{" ".join(points)}"/>')
    for v in (.25,.4,.5,.6,.75,.9):
        f.text(x(v),410,pct(v,0),17,FG if v==.75 else MUTED,700,"middle")
    f.text(493,442,"Karar için gereken en düşük skor",17,MUTED,400,"middle")
    f.save("esik")


def repeats():
    data = read("transfer/repeated.json")
    f = Figure(430, "Aynı görev tekrarlandığında tahmin nasıl değişiyor?",
               "İkinci gün   /   Tek pencere ölçümü ve aynı etiketli kayıtlarla çevrimdışı simülasyon")
    f.rect(246,135,711,223,"#14283b",6)
    f.text(140,118,"Tek deneme",17,MUTED,700,"middle")
    f.text(598,118,"Tekrar simülasyonu",17,MUTED,700,"middle")
    for left,key,color in [(0,"day2",BLUE),(1,"calibrated",MINT)]:
        for i in range(1,6):
            n,h,_,_ = np.sum(list(data[key+str(i)].values()), axis=0)
            x = 137+(i-1)*181+left*66-33
            height = 206*h/n
            f.rect(x-24,347-height,48,height,color,3)
            f.text(x,335-height,pct(h/n),16,color,700,"middle")
            if not left:
                f.text(x+33,382,f"{i} pencere",17,FG,700,"middle")
    f.line(44,347,957,347,MUTED)
    for left,label,color in [(240,"Kalibrasyonsuz",BLUE),(548,"İlk günle kalibre edilmiş",MINT)]:
        f.rect(left,400,14,14,color)
        f.text(left+24,413,label,17,color,700)
    f.save("tekrar")


if __name__ == "__main__":
    cohort = read("cohort/metrics.json")
    report = read("transfer/metrics.json")
    cover()
    progress(cohort,report)
    persons(report)
    confusion(report)
    threshold(report)
    repeats()
