# Vox Mentis • Üç veri kaynağıyla EEG yön tahmini

[Sonuç paneli](VoxMentis.html) · [Eğitilmiş model](transfer/model.npz) · [Ölçümler](transfer/metrics.json) · [Tekrar deneyi](transfer/repeated.json)

**Tek denemede, kişisel kalibrasyon olmadan %70–80 hedefine ulaşılmadı.** Yeni modelin 24 kişideki 17.184 denemede ham doğruluğu %55,75. Kişilere eşit ağırlık verilirse ortalama %55,56. Dört yön dengeli, rastgele tahmin düzeyi %25.

## Eğitim verileri

| Kaynak | Kişi | Kullanılan örnek | Modeldeki görev |
|---|---:|---:|---|
| [Graz BNCI 001-2014](https://bnci-horizon-2020.eu/database/data-sets) | 9 | 4.696 | Sol el, sağ el, ayaklar, dil |
| [Zhejiang ZJU-MI-EEG MI4](https://huggingface.co/datasets/Jiaheng-Wang/ZJU-MI-EEG/blob/main/MI4/README.md) | 15 | 12.000 | Aynı dört sınıf |
| [PhysioNet EEGMMIDB](https://physionet.org/content/eegmmidb/1.0.0/) | 109 | 4.917 | Yardımcı sol ve sağ el ayrımı |

Toplam 133 katılımcı kaydı. Dört yön için 24 kişi değerlendirildi. Yardımcı modelin 109 kişisi dört yön testinde yer almıyor. Son kayıtlı model tüm katılımcıları kullanır. Rapor, 24 ayrı eğitim ve test turundan gelir. Son dosyanın tamamen yeni bir kişiyle yapılan canlı test sonucu yoktur.

## Deney düzeni

1. Üç kaynaktaki aynı 22 elektrot ismen eşleştirildi. Her dosyanın kendi örnekleme hızında ipucundan 0,5–3,5 saniye sonrası alındı. Zhejiang kaynak kodları 3=dil ve 4=ayak olarak dönüştürüldü. PhysioNet’te sadece 04, 08 ve 12 numaralı sol ve sağ el imgeleme kayıtları kullanıldı. Bu kayıtların 3 kişideki hızı 128 Hz, diğerlerinde 160 Hz. En az 3,5 saniye süren, tam ve sabit kanal içermeyen pencereler alındı.
2. Ana sınıflandırıcı, beş frekans bandındaki hizalanmış kovaryansların matris logaritmasını ve düzenlileştirilmiş doğrusal diskriminant analizini kullanıyor. Eğitimde sol ve sağ elektrotların aynalanmış örnekleri de kullanıldı. PhysioNet modeli yalnızca sol ve sağ sınıf puanları arasındaki farkı etkiler. Önceki modele göre veri, sınıflandırıcı ve hizalama değişti. İyileşmenin tamamını kişi sayısına bağlayamayız.
3. Her turda test kişisinin iki oturumu da grup eğitimi dışında tutuldu. Model kalan 23 kişiden öğrendi. Her test gününde hizalama yeniden başlatıldı. Etiketsiz referans yalnızca geçmiş pencereleri kullanır. İlk gün kalibrasyonu seçildiğinde ayrıca kişinin birinci günündeki etiketli denemelerden öğrenilir ve sadece ikinci gün ölçülür.
4. Graz eğitiminde işaretli 488 deneme dışarıda tutuldu. Testte işaretli denemeler de dahil. Deneyler görsel ipuçlarıyla kaydedildi. Göz ve kas etkileri tamamen elenmiş olmayabilir. Serbest dinlenme veya sürekli sürüş bu veriyle doğrulanamaz.

| Eşiksiz tek deneme | Önceki grup modeli | Yeni grup modeli |
|---|---:|---:|
| Önceki karşılaştırmayla aynı 8 kişi, 2. gün, 2.304 deneme | %49,52 | %51,13 |
| Graz, 9 kişi, 5.184 deneme | %52,51 | %53,92 |
| Zhejiang, 15 kişi, 12.000 deneme | — | %56,54 |
| İki merkez, 24 kişi, iki gün | — | %55,75 |

Kalibrasyonun etkisi aynı 8.592 ikinci gün denemesinde karşılaştırıldı. Kalibrasyonsuz 4.878 doğru (%56,77), ilk günle kalibre edildiğinde 5.661 doğru (%65,89). Kişisel kalibrasyon sonuçları kullanıcının ilk günkü verilerine bağlıdır.

**Reddetme ve tekrar sonuçları**

- Kalibrasyonsuz tek denemede %75 skor eşiğini geçen 2.719 kararın 2.209’u doğru (%81,24), 510’u yanlış. 14.465 karar DUR olarak reddedildi. Yalnızca %15,82’sinde yön önerildi. Skorlar olasılık kalibrasyonu görmedi.
- Tekrar simülasyonu aynı kişi ve günde aynı gerçek etikete sahip ayrı denemeleri sıra içinde, çakışmasız gruplara ayırır. Eksik son gruplar atılır. Grup puanı, tahminlerin geometrik ortalamasının normalize edilmesiyle hesaplanır. Tekrar sayıları sonuçlara bakılarak incelendi. Bu analiz yeni bir bağımsız doğrulama değildir.
- Kalibrasyonsuz beş tekrar %70,33 (2.397/3.408). İlk gün kalibrasyonu ile ikinci gün iki tekrar %74,21 (3.188/4.296), üç tekrar %78,76 (2.240/2.844). Bunlar eşik öncesi simülasyon değerleridir. Gerçek kullanımda kişi aynı görevi art arda yapmalı. Aynı etiketi taşıyan denemeleri sonradan seçmek canlı koşulları temsil etmeyebilir. Beş tekrar için en az 15 saniye EEG gerekir. Programın aralarıyla birlikte bu yaklaşık 27,5 saniyedir.

## Çalıştırma

Paneli doğrudan tarayıcıda açabilirsiniz. Python ile çalışmak için depo kökünde sanal ortamı oluşturun. macOS ve Linux için kurulum komutları aşağıdadır.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
cd eeg
python -m pip install -r requirements.txt
```

Aktif bir LSL EEG yayını varsa aşağıdaki komutlar sadece terminale tahmin yazar. MyEEG yerine yayın adını kullanın. 250 veya 256 Hz, mikrovolt cinsinde ve [kanal listesindeki](README.md) 22 elektrodun tamamı gerekir.

```sh
python personal.py dene --stream MyEEG --transfer
python personal.py dene --stream MyEEG --transfer --repeats 5
```

Kişisel kalibrasyon istenirse ilk gün kaydı ve sonraki gün önizlemesi aşağıdaki gibi yapılır. Kayıt akışındaki dinlenme örnekleri bu dört sınıflı modelin kalibrasyonuna girmez. Örnek komuttaki 30 deneme/sınıf, kamu veri setlerindeki tam günlük kalibrasyondan daha azdır. Aynı başarı beklenmemeli.

```sh
python personal.py kaydet gun1 --stream MyEEG --channels Fz FC3 FC1 FCz FC2 FC4 C5 C3 C1 Cz C2 C4 C6 CP3 CP1 CPz CP2 CP4 P1 Pz P2 POz --n 30
python personal.py dene --stream MyEEG --transfer --calibration gun1 --repeats 2
```

DUR, düşük skorlu kararın elenmesidir. Araç bağlantısı yok. Bu sürüm dinlenmeyi öğrenmez ve motorlara komut göndermez.

## Yeniden üretme

Aşağıdaki sıra Python 3.12 ve curl gerektirir. İlk iki komut önceki modelleri üretir. Yeni ham veriler yaklaşık 4,7 GB tutar. Kayıtlar ve önbellek Git dışındaki data klasöründe tutulur. Ön işleme kodunu değiştirirseniz önbellek sürümlerini de güncelleyin.

```sh
python train.py
python cohort.py
python extra_data.py
python transfer.py
python repeated.py
python -m unittest -v test_eeg test_cohort test_transfer
```

Graz verisi için [Tangermann ve ark., 2012](https://doi.org/10.3389/fnins.2012.00055), CC BY-ND 4.0. Zhejiang Üniversitesi verisi için [J. Wang, L. Yao ve Y. Wang, 2025](https://doi.org/10.1109/TNSRE.2025.3591254), [ODC-BY](https://huggingface.co/datasets/Jiaheng-Wang/ZJU-MI-EEG). PhysioNet için [Schalk, 2009](https://doi.org/10.13026/C28G6P), [BCI2000, 2004](https://doi.org/10.1109/TBME.2004.827072) ve [PhysioNet, 2026](https://doi.org/10.1038/s44360-026-00096-z). Kayıtların erişim ve lisans bilgileri yukarıdaki veri sayfalarındadır.
