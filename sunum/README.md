# Vox Mentis araştırma sunumu

**EEG ile dört yön tahmini** çalışması için [konuşmacı notlu PowerPoint’i indirin](https://github.com/furkhangul/Vox-Mentis/raw/refs/heads/main/sunum/Vox-Mentis.pptx) veya [PDF’yi açın](Vox-Mentis.pdf). PowerPoint’teki grafik ve tablolar düzenlenebilir. Her slaydın notlarında anlatım önerileri ve kaynaklar bulunur.

## 15 dakikalık sunum akışı

| Slayt | Süre | Ana soru |
|---|---:|---|
| 1–5 | 3 dk | Bir kişinin hayal ettiği hareketi nasıl yön komutuna çeviriyoruz? |
| 6–8 | 3 dk | Test kişisinin eğitim verisine girmesini nasıl önlüyoruz? |
| 9–14 | 6 dk | Daha fazla veri, kişisel kalibrasyon ve tekrarlar sonucu nasıl değiştiriyor? |
| 15–17 | 3 dk | Gerçek EEG ile hangi ölçümleri yapmalıyız ve laboratuvardan ne istiyoruz? |
| 18–23 | Soru-cevap | Katılımcı sonuçları, kontrol deneyleri, eşik ve tekrar tabloları, iç konuşma planı ve kaynaklar |

**Açılış önerisi**

“Bir kişi elini hareket ettirmeden yalnızca hareketi hayal ettiğinde, üç saniyelik EEG kaydından hangi eli düşündüğünü anlayabilir miyiz? Projede bu soruyu dört harekete genişlettim. En önemli sınav, modelin eğitimde hiç görmediği kişideki başarısıydı.”

**Kapanış önerisi**

“Bir sonraki aşamada iki ayrı günde, araç kapalıyken yeni gönüllülerle çalışmak istiyorum. Önce cihaz uyumluluğunu ve kurumun onay sürecini birlikte değerlendirebilir miyiz?”

## Bir dakikalık çevrimdışı gösterim

[Depoyu indirin](https://github.com/furkhangul/Vox-Mentis/archive/refs/heads/main.zip) ve arşivi açın. Aşağıdaki iki HTML dosyası doğrudan tarayıcıda çalışır. Paneller önceden kaydedilmiş tahminleri gösterir.

1. [Vox Mentis panelinde](../eeg/VoxMentis.html) iki merkezi ve tek pencereyi seçin. İkinci günü kalibrasyonsuz ve ilk günle kalibre edilmiş koşullarda karşılaştırın. Aynı 8.592 denemede doğruluk %56,77’den %65,89’a çıkar.
2. Kalibrasyonu açık tutup üç pencereye geçin. %78,76 sonucunun gerçek etiketlerle sonradan gruplanan kayıtların simülasyonuna ait olduğunu açıklayın.
3. [HandPilot Car panelinde](../eeg/HandPilot.html) grup modelini ve A02’yi seçin. İlk denemede gerçek hedef SOL iken model SAĞ seçer. Eşiği değiştirerek yön yerine DUR görülmesini gösterin. Bu panel ilk iki modeli karşılaştırır ve araca komut göndermez.

## Soru-cevap

**133 kişinin tamamı dört yönde test edildi mi?**

Graz ve Zhejiang’dan 24 kişinin dört görevini değerlendirdik. PhysioNet’teki 109 kişinin verileri yalnızca sol ve sağ el ayrımına katkı sağladı. [Deney tasarımı](../eeg/TRANSFER.md)

**%70–80 hedefi karşılandı mı?**

Kalibrasyonsuz tek denemede 9.580 doğru tahmin ve 17.184 deneme üzerinden %55,75 elde ettik. Kalibrasyonlu ikinci gün simülasyonunda iki pencerede %74,21, üç pencerede %78,76 gördük. Art arda verilmiş canlı komutlarla bu sonuçları henüz sınamadık. [Ölçümler](../eeg/transfer/metrics.json) ve [tekrar sonuçları](../eeg/transfer/repeated.json)

**%81,24 doğruluk hangi kararları kapsıyor?**

0,75 eşiğini geçen 2.719 yön kararının 2.209’u doğruydu. Geri kalan 14.465 denemede sistem yön önermedi. Bu yüzden dinlenme sırasında yanlış komut sıklığını ayrı bir deneyde ölçmeliyiz. [Eşik grafiği](../docs/figures/esik.svg)

**Yeni kullanıcı için ne kadar kalibrasyon gerekiyor?**

Açık veri deneyinde ilk günün etiketli kayıtlarını kullandık. Laboratuvar için önerdiğimiz 30’ar denemelik kısa protokolün aynı kazancı sağlayıp sağlamayacağını henüz bilmiyoruz. [Pilot planı](../eeg/GORUSME.md)

**Araç gerçekten EEG ile sürüldü mü?**

Çalışma şu anda komut önizlemesi aşamasında. Fiziksel kullanım öncesinde dinlenme hataları, gecikme, bağlantı kaybı ve bağımsız acil durdurma ayrıca sınanmalı. [Komut eşleştirmesi](../eeg/bridge.py)

**EVET ve HAYIR sözcükleri için bir sonuç var mı?**

[İç konuşma el kitabı](../docs/Vox_Mantis_Teknik_El_Kitabi.pdf) ayrı bir araştırma planı sunuyor. Bu görevde henüz doğruluk ölçmedik.

[Proje ana sayfasına dön](../readme.md)
