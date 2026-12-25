# HandPilot Car • EEG laboratuvarı için görüşme notu

**Araştırma sorusu**
Bir kişi hareket etmeden dört hareketi ayrı ayrı hayal ettiğinde, EEG kayıtlarından hangi görevi yaptığını farklı bir günde ayırt edebilir miyiz? Hiçbir komut vermediğinde sistem ne sıklıkla yanlış hareket öneriyor?

**Güncel deney**
[Panelde](VoxMentis.html) iki merkezin dört görevli kayıtlarında yeni kullanıcılardaki tek deneme başarısı %55,75. Tekrar simülasyonunu canlı doğrulamak için laboratuvarda aynı görev art arda iki, üç ve beş defa rastgele bloklarda uygulanabilir. Kalibrasyonlu ve kalibrasyonsuz sonuçları, karar süresini, reddedilen komutları ve dinlenme sırasında yanlış hareketleri ayrı ölçün.

**Önceki deney**
[Paneli açın](HandPilot.html). Aynı 2.304 denemede ilk model %33,5, çok kişili model %49,5 doğru yön seçti. Test edilen kişinin verileri o turdaki eğitimin dışında tutuldu. A03 ve A07’yi seçerek iyileşen ve gerileyen birer örneği karşılaştırın. Her kişi için iki model arasında geçiş yapabilirsiniz. Eşiği yükseltirken kaç doğru komuttan vazgeçildiğini ve kaç yanlış komutun elendiğini inceleyin. A01 kişisel sonucu karşılaştırma ortalamasının dışındadır.

## Laboratuvara sorulacaklar

- Cihazın marka ve modeli nedir? Ham, sürekli, çok kanallı EEG verisine ve kanal başına zaman damgalarına erişebilir miyiz?
- C3, Cz ve C4 konumları ile yakınlarına elektrot yerleştirebilir miyiz? Kanal listesi, referans, örnekleme hızı ve sinyal birimi nedir? Karşılaştırma için açık veri 22 EEG kanalı ve 250 Hz kullanıyor. Bunlar cihaz satın alma şartı değildir.
- Mikrovolt cinsinden, kanal adları bulunan bir Lab Streaming Layer (LSL) yayını var mı? Yoksa SDK veya olay zamanlarını içeren EDF, BDF, CSV gibi bir örnek kayıt alabilir miyiz? Dosya veya SDK için ayrıca okuyucu yazmak gerekecek.
- Göz kırpma, dil ve çene kasları ile gerçek el hareketlerinin sonuçları etkilemesini nasıl izleyeceğiz? EOG veya EMG kaydı mümkün mü?
- İki ayrı günde aynı elektrot yerleşimiyle çalışma yapabilir miyiz? Gönüllü onamı, kurum onayı, dosya saklama ve erişim konularında laboratuvarın izlediği süreç nedir?

## İlk pilot önerisi

1. İlk gün araç kapalıyken sinyal kalitesini ve görev zamanlarını doğrulayın. Beş görevi kısa bir prova ile açıklayın. Eller, ayaklar ve dil hareketsiz kalmalı.
2. Sol el, sağ el, iki ayak, dil hareketi imgelemesi ve dinlenmeyi rastgele sırada, her görev için 30 kez kaydedin. Her deneme 2 saniye ara, 0,5 saniye hazırlık ve 3 saniye kayıttan oluşur. 150 deneme molalar hariç yaklaşık 14 dakika sürer. Bu sayı başlangıç önerisidir.
3. İkinci gün yeni veriyi ayrı tutun. Modeli ilk günle eğitin. İkinci gün her yönün başarısını, kaç komutun reddedildiğini ve dinlenme sırasında kaç yanlış hareket çıktığını ölçün. Daha sonra uzun, serbest dinlenme dönemlerinde yanlış hareket/dakika ve tepki süresini ayrıca ölçün.
4. Önce ekrandaki sonuçları değerlendirin. Dört görev yeterince ayrışmazsa sol el, sağ el ve dinlenmeyle daha küçük bir pilot tasarlayın. Fiziksel araç aşaması için bağımsız durdurma, kısa komut süresi ve bağlantı kaybı testlerini ayrıca planlayın.

[Elektrot konumları ve motor imgeleme](https://pmc.ncbi.nlm.nih.gov/articles/PMC5397651/) · [Graz deney protokolü](https://www.bbci.de/competition/iv/desc_2a.pdf) · [BNCI 001-2014](https://bnci-horizon-2020.eu/database/data-sets)
