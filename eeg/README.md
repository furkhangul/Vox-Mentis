# HandPilot Car • EEG prototipi

[Çevrimdışı paneli aç](HandPilot.html) · [Laboratuvar görüşme notu](GORUSME.md)

Panel tarayıcıda tek dosya olarak çalışır. İki modelin aynı oturumlardaki önceden hesaplanmış tahminlerini karşılaştırır. Oynat düğmesi kayıtlar arasında ilerler. Kullanıcının o anki düşüncesi hakkında bilgi vermez.

## Üç veri kaynağıyla güncel deney

[24 kişilik test paneli](VoxMentis.html) · [Eğitim, kalibrasyon ve tekrar deneyi](TRANSFER.md) · [Son model](transfer/model.npz)

Dört yön modelinde 24, sol ve sağ el ayrımında ayrıca 109 katılımcı kullanıldı. Kalibrasyonsuz tek deneme doğruluğu %55,75. Çoklu tekrar simülasyonları ayrı raporlandı.

## Önceki sonuç • Dokuz katılımcı

[Çok kişili model](cohort/model.joblib) · [Eğitim ve tahmin kodu](cohort.py) · [Ayrıntılı ölçümler](cohort/metrics.json)

İlk model sadece A01T ile eğitildi. Önceki %26,0 sonucu yalnız A02E içindi. Karşılaştırmayı A02–A09 katılımcılarının ikinci günlerine genişlettik. Bu kişilerin hiçbiri ilk modelin eğitiminde yoktu. Yeni model her seferinde test edilen kişinin iki oturumu da çıkarılarak diğer sekiz kişiyle yeniden eğitildi. İki yöntem tam olarak aynı 2.304 denemeyi sınıflandırdı.

| İkinci gün | İlk model | Çok kişili model |
|---|---:|---:|
| A02 | %26,0 | %29,9 |
| A03 | %43,1 | %72,2 |
| A04 | %29,9 | %43,1 |
| A05 | %25,0 | %39,6 |
| A06 | %27,1 | %44,1 |
| A07 | %44,4 | %38,5 |
| A08 | %35,8 | %68,4 |
| A09 | %36,8 | %60,4 |
| **Tümü** | **772/2.304 (%33,5)** | **1.141/2.304 (%49,5)** |

Doğruluk 16,0 yüzde puan arttı. A07'de geriledi. Dört sınıf dengeli olduğu için rastgele tahminin beklenen doğruluğu %25. %75 skor eşiğinde yeni model bu 2.304 denemede 251 doğru yön, 93 yanlış yön ve 1.960 DUR verdi. Yüksek ret oranı nedeniyle düşük yanlış komut sayısını tek başına başarı ölçütü olarak kullanmayın.

**Yöntem ve karşılaştırmalar**

- Eğitimde işaretli denemeler dışarıda bırakıldı. Her oturumun ortalama kovaryansına göre frekans bantları ayrı ayrı hizalandı. Sağ ve sol elektrotları ve el etiketlerini değiştirerek eğitim örnekleri çoğaltıldı. Lojistik regresyonda düzenlileştirme artırıldı.
- [He ve Wu'nun etiketsiz hizalama yaklaşımından](https://pubmed.ncbi.nlm.nih.gov/31034407/) esinlenen uygulama, testte eğitim ortalamasını iki pencere ağırlığıyla başlatır. Her kararda sadece daha önce tamamlanmış pencereler referansa katılır. Her yeni oturumda geçmiş sıfırlanır. Test etiketleri ve gelecekteki pencereler tahminde kullanılmaz.
- Aynı 2.304 denemede yeni yöntem sadece A01T ile eğitildiğinde %45,2, sekiz kişinin iki günlük kayıtlarıyla %49,5 elde etti. Böylece ek kayıtların karşılığı yaklaşık 4,3 puan oldu. Çok kişili modelde geçmişle hizalamayı kapatıp sabit eğitim referansını kullanınca doğruluk %40,1 oldu.
- Dokuz kişiyi sırayla dışarıda bırakıp her iki günün tüm 5.184 denemesini değerlendirdiğimizde 2.722 doğru (%52,5) elde edildi. Bu sayı farklı bir test kümesine aittir. Testte işaretli denemeler dahil edildi. Sadece aynı veri setindeki ipuçlu deneyler değerlendirildi.
- Son kayıtlı model 18 oturumun tümüyle, 488 işaretli deneme elenerek 4.696 gerçek denemeden eğitildi. Yukarıdaki sonuçlar dışarıda bırakılan kişilerdeki çapraz doğrulamaya aittir. Son model bağımsız onuncu bir kişiyle sınanmadı.

## Komutlar

[bridge.py](bridge.py), projenin [DriveCommand](../handpilot/controller.py) sınıfını kullanır. Her pencere bağımsızdır. HandPilot yapılandırmasındaki ileri kavis davranışı ve SPEED_MIN değeri önizlemede kullanılır. Yön eşleştirmeleri bu deney için seçildi.

| Hayal edilen hareket | Komut | d | s | t |
|---|---|---:|---:|---|
| Sol el | Sola kavis | 1 | 120 | L |
| Sağ el | Sağa kavis | 1 | 120 | R |
| İki ayak | İleri | 1 | 120 | N |
| Dil | Geri | -1 | 120 | N |
| Düşük skor veya kişisel modelde dinlenme | DUR | 0 | 0 | N |

EEG kodu USB veya Wi-Fi üzerinden sürüş komutu göndermez. Mevcut kamera sürüşü ve ESP32 yazılımı değişmedi. Üç saniyelik pencere aralarında eski bir komutu otomatik tekrar etmek tehlikeli olabilir. Projedeki araç istemcisi son komutu 0,3 saniye arayla tekrarlar ve firmware 1 saniyelik zaman aşımı kullanır. Fiziksel sürüş için ayrı bir izin düğmesi, bağımsız acil durdurma, süresi sınırlı komutlar ve hata testleri tasarlanmalı. Bu deney fiziksel kullanım için doğrulanmadı.

## İlk model ve ortak sinyal işleme adımları

[train.py](train.py) açık veriyi indirip SHA-256 değerlerini kontrol eder. A01T oturumunun 288 denemesinden işaretli 15 tanesi eğitimden çıkarıldı. Geriye 273 deneme kaldı. Her test oturumundaki 288 denemenin tamamı kullanıldı. Test oturumları eğitimde kullanılmadı.

- 250 Hz, 22 EEG kanalı, görsel ipucundan 0,5–3,5 saniye sonrası. Üç göz sinyali kanalı sınıflandırmaya girmiyor.
- 8–12, 12–16, 16–22, 22–30 ve 8–30 Hz bantlarında pencere içi çift yönlü filtreleme. Her uçtan 0,2 saniye atılıyor. Düzenlenmiş kovaryanslar eğitim ortalaması ile beyazlatılıyor. Matris logaritmasının üst üçgeni lojistik regresyona giriyor.
- Görsel ipucu, göz ve kas etkileri tamamen dışlanmadı. Skorlar kalibre edilmedi. %75 eşiği örnektir. Dört görevli açık veride dinlenme sınıfı yoktur. DUR düşük skorlu tahminin elenmesidir.

| Test | Eşiksiz doğru | Eşikle doğru yön | Yanlış yön | DUR |
|---|---:|---:|---:|---:|
| [A01E, aynı kişi farklı gün](demo/metrics.json) | 246/288 (%85,4) | 183 | 10 | 95 |
| [A02E, başka kişi](demo/transfer_metrics.json) | 75/288 (%26,0) | 56 | 160 | 72 |

[Model](demo/model.joblib) A01T ile eğitildi. JSON dosyalarındaki matrislerde satırlar gerçek, sütunlar tahmin edilen sınıflardır. Sıra SOL, SAĞ, İLERİ, GERİ olarak verilir. Yalnızca güvendiğiniz yerel joblib dosyalarını yükleyin.

## Çalıştırma

Depo kökünde Python 3.12 ile ayrı bir ortam oluşturun. macOS ve Linux için örnek komutlar aşağıda yer alıyor.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
cd eeg
python -m pip install -r requirements.txt
python train.py
python cohort.py
python -m unittest -v test_eeg test_cohort
```

LSL yayını için macOS ve Linux üzerinde [liblsl](https://github.com/sccn/liblsl/releases/tag/v1.17.7) gerekir. Gerekirse PYLSL_LIB değişkenine kitaplığın tam yolunu verin. Sentetik yayını `python test_lsl.py` ile sınayabilirsiniz.

İlk modelin üç dosyası yaklaşık 130 MB, dokuz kişilik eğitimin toplam 18 dosyası yaklaşık 790 MB yer kaplar. Yazılım indirmeleri bnci-sha256.json dosyasına göre doğrular ve ara kovaryansları data klasöründe saklar. Pencereyi veya sinyal işlemeyi değiştirirseniz önbellek sürümünü de değiştirin. Üç veri kaynaklı modelin adımları [güncel rapordadır](TRANSFER.md).

## Cihaz geldiğinde

Grup modelini ekranda denemek için 250 Hz, mikrovolt ve aşağıdaki 22 etiketin tamamı gerekir. LSL kanalları adlarına göre yeniden sıralanır. Elektrot konumları ve referans düzeninin uyumunu ayrıca doğrulayın. Bu model dinlenmeyi tanımaz. Oturum veya kullanıcı değişince programı yeniden başlatın.

```text
Fz FC3 FC1 FCz FC2 FC4 C5 C3 C1 Cz C2 C4 C6 CP3 CP1 CPz CP2 CP4 P1 Pz P2 POz
```

```sh
python personal.py dene --group --stream MyEEG
```

### Kişisel model

Örneklerde MyEEG ve elektrot adlarını gerçek LSL yayınına göre değiştirin. Yayın türü EEG olmalı. Seçilen kanallar mikrovolt cinsinden, doğru etiketli, sürekli ve 100–2048 Hz arası tam sayı hızında olmalı. İki oturumda da aynı cihaz, referans, elektrot yerleri ve kanal sırasını koruyun. Yalnızca EEG kanallarını seçin. Kayıt öncesi [görüşme notunu](GORUSME.md) okuyun.

```sh
python personal.py kaydet gun1 --stream MyEEG --channels C3 Cz C4 FC3 FC4 CP3 CP4 --n 30
python personal.py kaydet gun2 --stream MyEEG --channels C3 Cz C4 FC3 FC4 CP3 CP4 --n 30
python personal.py egit gun1 gun2
python personal.py dene --stream MyEEG
```

İlk iki komut bağımsız oturumlarda uygulanır. Tamamlanmamış oturumlar eğitime alınmaz. Kayıtlar, kişisel model ve rapor Git dışında tutulan `personal/` klasöründe yerel olarak saklanır. Bu klasör şifrelenmez. Kayıtları paylaşmayın. Yeni kişisel eğitim önceki kişisel model ve raporu yeniler.

Kişisel eğitimde beşinci sınıf dinlenmedir. Raporda `false_moves / idle_trials`, dinlenme sırasında eşik sonrası yanlış hareket oranını verir. `dene` varsayılan olarak kişisel modeli kullanır ve komut önizlemesini terminale yazar. Zaman damgası, kayıt gecikmesi ve genlik kontrolleri basit ön kontrollerdir. Bağlantı veya veri hatasında DUR yazıp çıkar. Ctrl+C testi sonlandırır.

## Kaynaklar

[BNCI Horizon 2020, 001-2014](https://bnci-horizon-2020.eu/database/data-sets), Institute for Knowledge Discovery, Graz University of Technology, [CC BY-ND 4.0](https://creativecommons.org/licenses/by-nd/4.0/). [BCI Competition IV, 2a deney protokolü](https://www.bbci.de/competition/iv/desc_2a.pdf). Tangermann ve ark. (2012), [Review of the BCI Competition IV](https://doi.org/10.3389/fnins.2012.00055). [LSL veri alımı](https://labstreaminglayer.readthedocs.io/projects/liblsl/ref/inlet.html).
