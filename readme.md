# Vox Mentis

## Türkçe teknik el kitabı

EEG ile sessizce düşünülen EVET/HAYIR kelimelerinin sınıflandırılmasına yönelik 38 sayfalık teknik el kitabı.

- [PDF el kitabı](docs/Vox_Mantis_Teknik_El_Kitabi.pdf)
- [Düzenlenebilir Word belgesi](docs/Vox_Mantis_Teknik_El_Kitabi.docx)

El kitabı; bilimsel sınırlamalar, donanım ve elektrot yerleşimi, güvenlik ve etik, deney protokolü, veri toplama, ön işleme, artefakt kontrolü, modelleme, veri sızıntısını önleyen doğrulama, canlı tahmin, modüler mimari, API, testler, ekip görevleri ve kabul kriterlerini kapsar.

Donanım, bütçe ve başarı eşikleri tasarım varsayımlarıdır. Belge, uygulanacak araştırma ve geliştirme planını tanımlar; doğrulanmış bir sistem veya düşünce okuma garantisi sunmaz.

**Belge sürümü:** 1.0 — 24 Kasım 2026. Belgelerin iç başlığında “Vox Mantis” adı kullanılmıştır.

## HandPilot Car ile dört yönlü EEG deneyi

Bu deneyde sol el, sağ el, iki ayak ve dil hareketi imgelemesi dört araç komutuna eşleniyor. Yukarıdaki EVET/HAYIR çalışması ayrı bir araştırma konusudur. Buradaki sonuçlar yalnızca hareket imgelemesine aittir.

| Test | Doğruluk |
|---|---:|
| 24 kişi, iki gün, kişisel kalibrasyon olmadan tek deneme | %55,75 |
| Aynı grubun ikinci gününde, kalibrasyon olmadan | %56,77 |
| İkinci gün, ilk gün verileriyle kişisel kalibrasyon sonrası | %65,89 |

Dört yön modeli için 24 kişinin, yardımcı sol ve sağ el ayrımı için 109 ek kişinin kayıtları kullanıldı. Beş tekrar simülasyonundaki %70,33 sonucu, aynı etikete sahip kayıtların sonradan birleştirilmesiyle elde edildi. Canlı araç kontrolü doğrulanmadı.

### Raporlar ve dosyalar

- [Üç veri kaynağıyla eğitim ve sonuçlar](eeg/TRANSFER.md) · [Son model](eeg/transfer/model.npz) · [Ölçümler](eeg/transfer/metrics.json) · [Tekrar simülasyonu](eeg/transfer/repeated.json)
- [İlk deneyler ve kişi bazında karşılaştırma](eeg/README.md) · [Tek kişilik model](eeg/demo/) · [Dokuz kişilik model](eeg/cohort/)
- [Laboratuvar görüşmesi ve kayıt planı](eeg/GORUSME.md)
- [24 kişilik sonuç paneli](eeg/VoxMentis.html) · [Önceki modellerin karşılaştırma paneli](eeg/HandPilot.html)

Panelleri kullanmak için [depoyu ZIP olarak indirin](https://github.com/furkhangul/Vox-Mentis/archive/refs/heads/main.zip), arşivi açın ve `eeg/VoxMentis.html` dosyasını tarayıcıda açın. Panel çevrimdışı çalışır. Python kurulumu veya EEG cihazı gerektirmez.

Eğitim kodu, testler ve veri dosyalarının doğrulama özetleri [eeg klasöründedir](eeg/). Ham EEG kayıtları depoya dahil edilmedi. Komut önizlemesi için gereken [HandPilot-Car modülleri](https://github.com/furkhangul/handpilot-car/tree/204a9a58beb90495d0a45294e3471511c4828a2f/handpilot) [MIT lisansıyla](handpilot/LICENSE) birlikte yer alıyor.
