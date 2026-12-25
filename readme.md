# Vox Mentis

![Vox Mentis, motor imgeleme deneyi için 22 elektrodun şematik yerleşimi. C3, Cz ve C4 vurgulanmıştır.](docs/figures/vox-mentis.svg)

**Bir kişi hareket etmeden sol elini, sağ elini, iki ayağını veya dilini hareket ettirdiğini hayal ettiğinde, üç saniyelik EEG kaydından hangi görevi yaptığını tahmin edebilir miyiz?** Vox Mentis bu soruyu iki araştırma merkezinin açık kayıtlarında inceliyor. HandPilot Car önizlemesi, modelin seçtiği görevi bir yön komutuna çeviriyor.

[Sunum ve konuşmacı rehberi](sunum/) · [Sonuçlar](#sonuclar) · [Veri ve yöntem](#yontem) · [Paneller](#paneller) · [Kurulum](#kurulum) · [Laboratuvar](#laboratuvar) · [EVET/HAYIR el kitabı](#el-kitabi) · [Dosyalar](#dosyalar)

> [!IMPORTANT]
> **Yeni katılımcılarda tek deneme doğruluğu %55,75.** İlk gün verisiyle kişiselleştirme, aynı ikinci gün kayıtlarında doğruluğu %56,77’den %65,89’a çıkardı. %70–80 hedefi, kalibrasyonsuz tek denemede karşılanmadı. Tekrar simülasyonunda elde edilen daha yüksek oranlar canlı sürüşte doğrulanmadı.

<a id="paneller"></a>

## Sonuçları tarayıcıda inceleyin

[Depoyu ZIP olarak indirin](https://github.com/furkhangul/Vox-Mentis/archive/refs/heads/main.zip), arşivi açın ve aşağıdaki HTML dosyalarından birini tarayıcıda çalıştırın. İki panel de çevrimdışı açılır. Python kurulumu veya EEG cihazı gerekmez.

| Panel | Ne gösteriyor? | İlk bakılacak karşılaştırma |
|---|---|---|
| [VoxMentis.html](eeg/VoxMentis.html) | 24 katılımcı, iki merkez, kalibrasyon ve tekrar sayısı | Bir pencere seçin. İkinci günü kalibrasyon açık ve kapalıyken karşılaştırın. |
| [HandPilot.html](eeg/HandPilot.html) | İlk iki modelin deneme bazında yön tahminleri, skorları ve ESP32 komut önizlemesi | A03 ve A07’yi seçin. Model değiştiğinde doğru ve yanlış komut sayılarını inceleyin. |

Paneller kayıtlı tahminleri oynatır. USB veya Wi-Fi üzerinden araca komut göndermez. [EVET/HAYIR araştırması](#el-kitabi) ayrı bir çalışma planıdır.

<a id="sonuclar"></a>

## 1. Deney sonuçları

### Yeni bir kullanıcıda ne kadar başarılı?

Her test turunda bir kişinin **iki gününe ait tüm kayıtlar** grup eğitiminin dışında kaldı. Dört görev eşit sayıda deneme içerdiğinden rastgele seçimin beklenen doğruluğu %25. Aşağıdaki değerler, herhangi bir skor eşiği uygulamadan en yüksek puanlı yön seçildiğinde elde edildi.

| Test koşulu | Katılımcı | Doğru / toplam | Doğruluk |
|---|---:|---:|---:|
| Graz, iki gün | 9 | 2.795 / 5.184 | %53,92 |
| Zhejiang, iki gün | 15 | 6.785 / 12.000 | %56,54 |
| **İki merkez, iki gün** | **24** | **9.580 / 17.184** | **%55,75** |
| Yalnızca ikinci gün, kalibrasyonsuz | 24 | 4.878 / 8.592 | %56,77 |
| Yalnızca ikinci gün, ilk günle kalibre edilmiş | 24 | 5.661 / 8.592 | **%65,89** |

İki merkezdeki her denemeye eşit ağırlık verildiğinde sonuç %55,75, her katılımcıya eşit ağırlık verildiğinde %55,56. Zhejiang katılımcılarının kişi başına daha fazla denemesi olduğu için iki ortalama biraz farklı.

[Ölçüm dosyası](eeg/transfer/metrics.json) · [Deneme bazında skorlar](eeg/transfer/predictions.npz) · [Deney raporu](eeg/TRANSFER.md)

### Tek kişiden üç veri kaynağına

İlk model A01’in birinci günündeki 273 denemeden öğrendi. Aynı kişinin ikinci gününde [246/288 doğru tahminle %85,42](eeg/demo/metrics.json) elde etti. A02’ye uygulandığında [75/288 doğru tahminle %26,04](eeg/demo/transfer_metrics.json) düzeyinde kaldı. Bu fark, sonraki deneylerde katılımcıları eğitim ve test arasında ayırmamızın temel gerekçesiydi.

![Graz’daki aynı sekiz kişinin ikinci gününde ilk model %33,51, grup modeli %49,52, üç kaynaklı model %51,13 doğruluk elde etti.](docs/figures/modeller.svg)

**Ortak karşılaştırma kümesi** A02–A09 katılımcılarının ikinci günündeki 2.304 denemeden oluşuyor. A01 ilk modelin eğitiminde yer aldığı için bu ortalamaya girmiyor.

| Sürüm | Eğitim düzeni | Doğru | Doğruluk | Önceki sürüme göre |
|---|---|---:|---:|---:|
| [İlk model](eeg/train.py) | A01’in ilk günü, lojistik regresyon | 772 | %33,51 | — |
| [Graz grup modeli](eeg/cohort.py) | Test kişisi dışındaki 8 kişi, oturum hizalama ve aynalama | 1.141 | %49,52 | +16,02 puan |
| [Üç kaynaklı model](eeg/transfer.py) | 23 kişinin dört görevli verisi ve 109 kişinin el imgeleme kayıtları | 1.178 | **%51,13** | +1,61 puan |

Son sürüm, önceki grup modeline göre aynı testte **37 ek doğru tahmin** üretti. Veri miktarıyla birlikte sınıflandırıcı ve hizalama yöntemi de değişti. Artışın ne kadarının yalnızca ek veriden geldiğini bu karşılaştırma belirlemiyor.

<details>
<summary>Katılımcı bazında üç sürüm ve ek kontrol deneyleri</summary>

| İkinci gün | İlk model | Graz grubu | Üç kaynak |
|---|---:|---:|---:|
| A02 | %26,04 | %29,86 | %27,08 |
| A03 | %43,06 | %72,22 | %78,47 |
| A04 | %29,86 | %43,06 | %42,71 |
| A05 | %25,00 | %39,58 | %40,97 |
| A06 | %27,08 | %44,10 | %41,67 |
| A07 | %44,44 | %38,54 | %56,25 |
| A08 | %35,76 | %68,40 | %66,32 |
| A09 | %36,81 | %60,42 | %55,56 |

- Graz grup yöntemini yalnızca A01’in ilk günüyle eğittiğimizde aynı testte 1.041 doğru tahmin (%45,18) aldık. Sekiz kişiden öğrenen sürüm 1.141 denemeyi doğru sınıflandırdı (%49,52).
- Sekiz kişilik eğitimde oturum geçmişine göre hizalama yerine sabit eğitim referansı kullandığımızda sonuç 924 doğruya (%40,10) düştü.
- Graz’ın dokuz kişisini ve iki gününü içeren 5.184 denemede grup modeli %52,51, üç kaynaklı model %53,92 elde etti.

[Grup modeli ölçümleri](eeg/cohort/metrics.json) · [İlk iki deneyin ayrıntıları](eeg/README.md)

</details>

### Kişisel kalibrasyonun etkisi

İlk günün etiketli örnekleriyle modele kişisel ağırlıklar ekledik. İki yöntemi aynı 8.592 ikinci gün denemesinde karşılaştırdık. Kalibrasyon **783 ek doğru tahmin** sağladı. Doğruluk 20 kişide arttı, üç kişide azaldı ve bir kişide aynı kaldı.

![İkinci gün doğruluğu için 24 katılımcının kalibrasyondan önceki ve sonraki sonuçları. Z02, Z09 ve Z10’da düşüş, Z15’te değişmeyen sonuç var.](docs/figures/kalibrasyon.svg)

A kodları Graz, Z kodları Zhejiang katılımcılarını gösterir. Örneğin A07’de doğruluk %56,25’ten %83,68’e yükseldi. Z09’da ise %54,50’den %49,75’e geriledi. Kalibrasyon kararı için her kullanıcının ayrı bir günde değerlendirilmesi gerekiyor.

### En sık karıştırılan yönler

![Dört sınıflı karışıklık matrisi. En yüksek sınıf başarısı sağda %61,3, en düşük başarı ileride %47,0.](docs/figures/karisiklik.svg)

En sık karışan iki görev **ayak ve dil hareketlerini hayal etmek** oldu. Gerçek hedef ileri olduğunda model 1.059 kez geri, geri olduğunda 1.119 kez ileri seçti. Bu iki hata toplam 2.178 denemeyi etkiledi. Her satırdaki yüzde, ilgili gerçek göreve ait 4.296 deneme üzerinden hesaplandı.

### Model hangi durumda DUR veriyor?

Dört sınıflı model her pencerede dört skor üretir. En yüksek skor belirlenen eşiğin altında kalırsa önizleme **DUR** gösterir. Skorlar için olasılık kalibrasyonu yapılmadı. Örneğin 0,75 puan, tek bir komutun doğru olma olasılığının %75 olduğu anlamına gelmez.

![Skor eşiği arttıkça yön önerilen denemelerin oranı düşüyor. %75 eşikte kapsam %15,82 ve önerilen yönlerde doğruluk %81,24.](docs/figures/esik.svg)

| En düşük skor | Yön önerilen denemeler | Doğru yön | Yanlış yön | DUR | Önerilen yönlerde doğruluk |
|---|---:|---:|---:|---:|---:|
| Eşik yok | %100 | 9.580 | 7.604 | 0 | %55,75 |
| 0,50 | %61,42 | 6.887 | 3.668 | 6.629 | %65,25 |
| 0,60 | %38,11 | 4.723 | 1.826 | 10.635 | %72,12 |
| **0,75** | **%15,82** | **2.209** | **510** | **14.465** | **%81,24** |
| 0,90 | %3,01 | 449 | 68 | 16.667 | %86,85 |

Varsayılan 0,75 eşiğinde model 17.184 denemenin sadece 2.719’unda yön önerdi. **%81,24 bu 2.719 kararın doğruluğudur.** Denemelerin %84,18’inde sistem yön vermedi. Bu deneyde katılımcılara her seferinde bir hareket görevi verildiği için DUR sayısından dinlenmeyi tanıma başarısı çıkarılamaz.

### Tekrar simülasyonu

Aynı hareket birkaç kez hayal edilseydi kararın nasıl değişebileceğini araştırdık. Her kişinin aynı gündeki, aynı gerçek etiketi taşıyan kayıtlarını sırasıyla ve çakışmadan grupladık. Grup skorlarını normalize edilmiş geometrik ortalamayla birleştirdik. Sonda eksik kalan gruplar hesaba girmedi.

![İkinci günün tek pencere ve tekrar karşılaştırması. Kalibrasyonlu iki tekrar %74,21, üç tekrar %78,76.](docs/figures/tekrar.svg)

| Pencere sayısı | Karar için gereken EEG | İki gün, kalibrasyonsuz | 2. gün, kalibrasyonsuz | 2. gün, kalibrasyonlu |
|---|---:|---:|---:|---:|
| **1 — ölçülen tek deneme** | 3 sn | %55,75 | %56,77 | %65,89 |
| 2 — simülasyon | 6 sn | %62,90 | %64,13 | %74,21 |
| 3 — simülasyon | 9 sn | %65,79 | %67,16 | %78,76 |
| 4 — simülasyon | 12 sn | %67,55 | %68,30 | %82,26 |
| 5 — simülasyon | 15 sn | %70,33 | %71,83 | %83,74 |

> [!WARNING]
> Gruplar, kayıtların doğru etiketleri bilindikten sonra oluşturuldu. Beş tekrarda %70,33, **3.408 yapay karar grubundan 2.397’sinin** doğru sınıflandırılmasıdır. Katılımcıların aynı komutu gerçekten art arda verdiği bir deney henüz yapılmadı. Programdaki hazırlık ve aralarla beş pencere yaklaşık 27,5 saniye sürer.

[Simülasyon kodu](eeg/repeated.py) · [Kişi ve tekrar sayısına göre sonuçlar](eeg/transfer/repeated.json)

<a id="yontem"></a>

## 2. Veri ve yöntem

### Üç veri kaynağının rolü

| Veri kümesi | Katılımcı | Örnekleme | Son eğitimde kullanılan deneme | Görev |
|---|---:|---:|---:|---|
| [Graz · BNCI 001-2014](https://bnci-horizon-2020.eu/database/data-sets) | 9 | 250 Hz | 4.696 | Dört hareket |
| [Zhejiang · ZJU-MI-EEG MI4](https://huggingface.co/datasets/Jiaheng-Wang/ZJU-MI-EEG/blob/main/MI4/README.md) | 15 | 256 Hz | 12.000 | Dört hareket |
| [PhysioNet · EEGMMIDB](https://physionet.org/content/eegmmidb/1.0.0/) | 109 | 160 veya 128 Hz | 4.917 | Yalnızca sol ve sağ el |

**133 katılımcının kayıtları eğitime katkı sağladı.** Dört yönlü değerlendirme Graz ve Zhejiang’daki 24 kişiyi kapsıyor. PhysioNet’te dil imgelemesi bulunmadığı için yalnızca 04, 08 ve 12 numaralı el imgeleme kayıtlarını kullandık. Bu yardımcı model sol ve sağ el skorları arasındaki farkı değiştiriyor.

Graz’ın 5.184 denemesinden uzmanların işaretlediği 488 denemeyi eğitimden çıkardık. Testte tüm denemeleri koruduk. Bu nedenle yayımlanan son modelin dört sınıflı eğitiminde **16.696**, çapraz doğrulamada **17.184** deneme var. Aynalama ile türetilen örnekler bu sayılara dahil edilmedi.

### EEG’den komut önizlemesine

| Hayal edilen hareket | Model etiketi | Önizleme | `d` | `s` | `t` |
|---|---|---|---:|---:|---|
| Sol el | SOL | İleri yönde sola kavis | 1 | 120 | L |
| Sağ el | SAĞ | İleri yönde sağa kavis | 1 | 120 | R |
| İki ayak | İLERİ | Düz ileri | 1 | 120 | N |
| Dil | GERİ | Düz geri | −1 | 120 | N |
| Skor eşiğinin altında kalan karar | DUR | Hareket yok | 0 | 0 | N |

Bu eşleştirmeler proje için seçildi. Örneğin model, dil hareketini hayal etme göreviyle ilişkili bir örüntü bulduğunda [önizleme kodu](eeg/bridge.py) GERİ değerini üretir. `d` sürüş yönünü, `s` motor hız komutunu, `t` direksiyon yönünü temsil eder.

1. **Kanal ve etiket eşleştirme.** Üç kaynaktaki ortak 22 EEG kanalını adlarına göre sıraladık. Zhejiang’ın 3 numaralı dil ve 4 numaralı ayak etiketlerini ortak sınıf sırasına dönüştürdük. Göz hareketi kanallarını sınıflandırıcıya vermedik.
2. **Pencereleme ve süzme.** Görsel ipucundan 0,5–3,5 saniye sonraki bölümü kaydın kendi örnekleme hızında aldık. Her pencereyi 8–12, 12–16, 16–22, 22–30 ve 8–30 Hz bantlarında çift yönlü süzdük. Kenar etkilerini azaltmak için iki uçtan 0,2’şer saniye çıkardık.
3. **Özellik çıkarımı.** Her bantta 22 × 22 kanal kovaryans matrisini hesapladık. Hizalamadan sonra matris logaritmasının üst üçgeninden 253 değer aldık. Beş bant toplam **1.265 özellik** verdi.
4. **Eğitim.** İlk iki sürümde lojistik regresyon, son sürümde düzenlileştirilmiş doğrusal diskriminant analizi kullandık. Grup eğitiminde sağ ve sol elektrotları aynalarken ilgili el etiketlerini de değiştirdik.
5. **Tahmin.** Oturum başında referansı eğitim verisinden başlattık. Her yeni kararda hizalama için yalnızca tamamlanmış önceki pencereleri kullandık. Sistem bir tahmin vermeden önce üç saniyelik pencerenin tümünü bekler.

[Ön işleme](eeg/eeg.py) · [Veri okuyucuları](eeg/extra_data.py) · [Grup modeli](eeg/cohort.py) · [Son sınıflandırıcı](eeg/transfer.py)

### Eğitim ve test ayrımı

- **Katılımcı dışarıda bırakmalı çapraz doğrulama (LOSO).** 24 turda sırayla bir kişi test için ayrıldı. Her turda diğer 23 kişinin dört görevli kayıtları ve bağımsız PhysioNet el modeli kullanıldı.
- **Kalibrasyonsuz test.** Test kişisinin görev etiketleri tahminde kullanılmadı. Oturum içindeki geçmiş sinyaller etiketsiz hizalama için kullanılabildi. Yeni güne geçildiğinde geçmiş sıfırlandı.
- **Kişisel kalibrasyon.** Dışarıda bırakılan kişinin ilk günündeki etiketli örneklerden kişisel ağırlıklar öğrenildi. Başarı yalnızca ikinci gün ölçüldü.
- **Yayımlanan model.** [Son model dosyası](eeg/transfer/model.npz) tüm katılımcılarla eğitildi. README’deki oranlar dışarıda bırakılan kişilerin tahminlerinden geliyor. Son dosya henüz bağımsız bir laboratuvar grubunda sınanmadı.

<a id="kurulum"></a>

## 3. Kurulum ve yeniden üretme

### Ortamı hazırlama

Panelleri görüntülemek için bu adımlar gerekmez. Eğitim ve testler için **Python 3.12**, Git ve `curl` kullanıldı. Aşağıdaki komutlar macOS ve Linux içindir.

```sh
git clone https://github.com/furkhangul/Vox-Mentis.git
cd Vox-Mentis
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r eeg/requirements.txt
```

<details>
<summary>Windows PowerShell ile kurulum</summary>

```powershell
git clone https://github.com/furkhangul/Vox-Mentis.git
Set-Location Vox-Mentis
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r eeg/requirements.txt
```

Ek veri indiricisi çalışırken `curl.exe` sistem yolunda bulunmalıdır. Python ortamını etkinleştirdikten sonra aşağıdaki Python komutlarını aynı sırayla çalıştırabilirsiniz.

</details>

### Yalnızca README grafiklerini üretme

Depo kökünden çalıştırın. Grafik betiği, kaydedilmiş JSON ve NPZ sonuçlarını okur. Eğitim yapmaz ve ham EEG indirmez.

```sh
python tools/readme_figures.py
```

[Grafik betiği](tools/readme_figures.py) altı SVG dosyasını [docs/figures](docs/figures/) klasörüne yazar. Kapaktaki çizim 22 kanalın şematik yerleşimidir. Diğer beş görsel deney sonuçlarından hesaplanır.

### Tüm eğitimleri sırasıyla çalıştırma

İlk çalıştırma, ham kayıtlar için yaklaşık **5,5 GB** indirir. Önbellekler ek disk alanı kullanır. Komutlar ilgili model, rapor, tahmin ve panel dosyalarını yeniden oluşturur. Mevcut sonuçları korumak için temiz bir depo kopyası kullanın.

```sh
cd eeg
python train.py
python cohort.py
python extra_data.py
python transfer.py
python repeated.py
python -m unittest -v test_eeg test_cohort test_transfer
cd ..
python tools/readme_figures.py
```

| Adım | Üretilen çıktı |
|---|---|
| [train.py](eeg/train.py) | A01 ile eğitilen model, A01 ve A02 ikinci gün sonuçları |
| [cohort.py](eeg/cohort.py) | Dokuz kişilik çapraz doğrulama, karşılaştırma paneli ve grup modeli |
| [extra_data.py](eeg/extra_data.py) | Zhejiang ve PhysioNet dosyalarının doğrulanması, ortak kanallar ve ara kovaryanslar |
| [transfer.py](eeg/transfer.py) | Üç kaynaklı model, 24 katılımcının test skorları ve kişisel kalibrasyon sonuçları |
| [repeated.py](eeg/repeated.py) | Tekrar simülasyonları ve güncel sonuç paneli |

Ham kayıtlar ve ara hesaplamalar `eeg/data/` altında yerel kalır. İndirilen dosyalar [Graz](eeg/bnci-sha256.json) ve [ek veri kaynakları](eeg/extra-sha256.json) için kaydedilmiş SHA-256 özetleriyle kontrol edilir. Ön işleme veya pencere tanımını değiştirirseniz eski önbelleklerin yeniden kullanılmaması için sürüm anahtarlarını da güncelleyin.

### Testler

**19 otomatik test geçti.** Testler, özgün dosyalardan kanal ve etiket okuma, eğitim ve test kişilerini ayırma, tek tek ve toplu tahminlerin tutarlılığı, kayıtlı ölçümleri yeniden hesaplama, komut eşleştirme ve zaman aşımı davranışını kapsar. Testlerden biri A02’nin iki gününü de baştan dışarıda tutarak yeniden eğitir ve kaydedilen tahminlerle karşılaştırır.

[Testler ve komutlar](eeg/test_eeg.py) · [Katılımcı ayrımı](eeg/test_cohort.py) · [Yeni model, kalibrasyon ve tekrar](eeg/test_transfer.py)

<a id="laboratuvar"></a>

## 4. Laboratuvar ve canlı veri akışı

Lab Streaming Layer (LSL) bağlantısı, EEG verilerini terminalde sınamak için hazırlandı. macOS ve Linux’ta [liblsl](https://github.com/sccn/liblsl/releases/tag/v1.17.7) kitaplığını kurun. Gerekirse `PYLSL_LIB` ortam değişkenine kitaplığın tam yolunu verin.

| Yayın özelliği | Üç kaynaklı modelin beklediği değer |
|---|---|
| Tür ve ad | Türü `EEG` olan tek bir yayın. Komutlardaki `MyEEG` yerine gerçek yayın adını yazın. |
| Hız ve birim | 250 veya 256 Hz, mikrovolt (µV) |
| Kanal bilgisi | Aşağıdaki 22 etiketin her biri yayında bir kez bulunmalı. Kod kanalları isme göre sıralar. |
| Çıktı | Yön, en yüksek model skoru ve HandPilot komut önizlemesi |

```text
Fz FC3 FC1 FCz FC2 FC4 C5 C3 C1 Cz C2 C4 C6 CP3 CP1 CPz CP2 CP4 P1 Pz P2 POz
```

Depo kökünden başlayın. [Sentetik yayın testi](eeg/test_lsl.py) üç kanallı örnek bir yayın oluşturur. Yapılan testte kanal sırası ve 100 Hz hızındaki 300 örnek doğrulandı. Bu kontrol bağlantıyı sınar. Gerçek EEG cihazında sınıflandırma başarısı ölçülmedi.

```sh
cd eeg
python test_lsl.py
python personal.py dene --stream MyEEG --transfer
```

<details>
<summary>Kişisel kayıt, kalibrasyon ve dinlenme sınıfı</summary>

Aşağıdaki örneklerde çalışma dizini `eeg/`. Her denemede iki saniye ara, yarım saniye hazırlık ve üç saniye kayıt var. Beş görev için otuzar denemelik ilk oturum molalar hariç yaklaşık 14 dakika sürer. Bu kısa pilot, açık veri setlerindeki tam günlük kalibrasyondan daha az örnek içerir.

```sh
python personal.py kaydet gun1 --stream MyEEG --channels Fz FC3 FC1 FCz FC2 FC4 C5 C3 C1 Cz C2 C4 C6 CP3 CP1 CPz CP2 CP4 P1 Pz P2 POz --n 30
python personal.py dene --stream MyEEG --transfer --calibration gun1 --repeats 2
```

Üç kaynaklı modelin kalibrasyonu yalnızca dört hareket sınıfını kullanır. Dinlenmeyi ayrı bir sınıf olarak öğrenen kişisel model için farklı bir günde aynı cihaz, kanal sırası, referans ve örnekleme hızıyla ikinci oturumu kaydedin.

```sh
python personal.py kaydet gun2 --stream MyEEG --channels Fz FC3 FC1 FCz FC2 FC4 C5 C3 C1 Cz C2 C4 C6 CP3 CP1 CPz CP2 CP4 P1 Pz P2 POz --n 30
python personal.py egit gun1 gun2
python personal.py dene --stream MyEEG
```

Kişisel raporda `false_moves / idle_trials` dinlenme sırasında yanlış yön önerilen denemelerin oranını verir. Gerçek kullanıcı için henüz bu oran ölçülmedi.

</details>

**Veri gizliliği.** Kişisel kayıtlar ve modeller `eeg/personal/` altında tutulur. Klasör Git dışında kalır ancak uygulama dosyaları şifrelemez. Kayıt öncesinde onam, erişim ve saklama koşullarını laboratuvarla belirleyin.

**Fiziksel kullanım sınırı.** Yazılım şu anda yalnızca ekrana komut yazar. Görsel ipuçları, göz hareketleri ve kas etkinliği sonuçları etkileyebilir. Dinlenmede yanlış komut sıklığı, kesintisiz kullanımda gecikme, bağlantı kaybı ve bağımsız acil durdurma ayrıca sınanmalıdır.

### Sonraki deneyler

- [ ] Eğitim verilerinde yer almayan gönüllülerle, farklı günlerde kalibrasyonlu ve kalibrasyonsuz ölçüm yapmak.
- [ ] Gerçek zamanlı iki, üç ve beş tekrarlı komut bloklarını rastgele sırayla sunmak. Doğrulukla birlikte karar süresini ve ret oranını ölçmek.
- [ ] Dinlenme sırasında dakika başına yanlış hareket sayısını ve ileri–geri karışıklığını raporlamak.
- [ ] Göz ve kas etkilerini kontrol etmek için eşzamanlı EOG veya EMG kaydının uygulanabilirliğini değerlendirmek.

[Laboratuvar görüşme notları ve pilot deney planı](eeg/GORUSME.md)

<a id="el-kitabi"></a>

## 5. Türkçe EVET/HAYIR araştırması

Bu ayrı araştırma planı, katılımcının belirli bir zaman aralığında iç sesiyle tekrarladığı **EVET** ve **HAYIR** sözcüklerinin EEG ile ayırt edilip edilemeyeceğini ele alıyor. Bu görev için doğrulanmış bir model veya ölçülmüş doğruluk sonucu henüz yok.

[38 sayfalık teknik el kitabı (PDF)](docs/Vox_Mantis_Teknik_El_Kitabi.pdf) · [Düzenlenebilir Word belgesi](docs/Vox_Mantis_Teknik_El_Kitabi.docx)

| Bölümler | Kapsam |
|---|---|
| 1–7 | Araştırma sorusu, bilimsel sınırlar, donanım, elektrot yerleşimi, etik ve kurulum |
| 8–15 | Oturumlar, uyaran zamanlaması, kontrol deneyleri, olay etiketleri ve sinyal kalitesi |
| 16–22 | Özellik çıkarımı, modelleme, veri sızıntısını önleme, belirsizlik ve yanıt vermeme kararı |
| 23–32 | Yazılım mimarisi, uygulama arayüzleri, testler, ekip görevleri ve teslim ölçütleri |

Belge sürümü 1.0, 24 Kasım 2026. El kitabının iç başlığında “Vox Mantis” yazıyor. Donanım, bütçe ve kabul eşikleri araştırma planındaki varsayımlardır.

<a id="dosyalar"></a>

## 6. Modeller, kaynaklar ve lisanslar

| Deney | Model | Ölçümler | Kayıtlı tahminler |
|---|---|---|---|
| Tek katılımcı | [model.joblib](eeg/demo/model.joblib) | [A01](eeg/demo/metrics.json) · [A02](eeg/demo/transfer_metrics.json) | [A01](eeg/demo/predictions.npz) · [A02](eeg/demo/transfer_predictions.npz) |
| Graz grubu | [model.joblib](eeg/cohort/model.joblib) | [metrics.json](eeg/cohort/metrics.json) | [predictions.npz](eeg/cohort/predictions.npz) |
| Üç kaynak | [model.npz](eeg/transfer/model.npz) | [metrics.json](eeg/transfer/metrics.json) · [repeated.json](eeg/transfer/repeated.json) | [predictions.npz](eeg/transfer/predictions.npz) |

Yalnızca güvendiğiniz kaynaklardan gelen `.joblib` dosyalarını yükleyin. Deneylerin teknik ayrıntıları [ilk iki modelin raporunda](eeg/README.md) ve [üç kaynaklı modelin raporunda](eeg/TRANSFER.md) bulunuyor.

- **Graz.** [BCI Competition IV, 2a deney protokolü](https://www.bbci.de/competition/iv/desc_2a.pdf), [Tangermann ve ark. (2012)](https://doi.org/10.3389/fnins.2012.00055). Veri lisansı [CC BY-ND 4.0](https://creativecommons.org/licenses/by-nd/4.0/).
- **Zhejiang.** [Wang, Yao ve Wang (2025)](https://doi.org/10.1109/TNSRE.2025.3591254). [ZJU-MI-EEG ve ODC-BY lisansı](https://huggingface.co/datasets/Jiaheng-Wang/ZJU-MI-EEG).
- **PhysioNet.** [Schalk (2009), EEG Motor Movement/Imagery Dataset](https://doi.org/10.13026/C28G6P), [BCI2000 (2004)](https://doi.org/10.1109/TBME.2004.827072) ve [PhysioNet (2026)](https://doi.org/10.1038/s44360-026-00096-z).
- **Yöntem.** [He ve Wu, EEG kayıtlarının etiketsiz hizalanması](https://pubmed.ncbi.nlm.nih.gov/31034407/). Uygulama, tamamlanan pencereleri kullanarak referansı güncelliyor.
- **Araç önizlemesi.** [HandPilot-Car kaynak modülleri](https://github.com/furkhangul/handpilot-car/tree/204a9a58beb90495d0a45294e3471511c4828a2f/handpilot), Furkan Gül ve HandPilot-Car ekibinin [MIT lisansıyla](handpilot/LICENSE) birlikte depoda bulunuyor.
