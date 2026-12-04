# Bağımsız test sorgusu yazma rehberi

*(English note: guide for the lawyer writing independent test queries. Written in Turkish because
its reader is Turkish-speaking; the file format is described in `docs/query_format.md`.)*

## Bu dosyalar nasıl kullanılır (kapak notu)

Merhaba,

Bu küçük paket, geliştirdiğim hukuki arama motorunun gerçekten işe yarayıp yaramadığını bağımsız bir
hukukçunun gözüyle sınamak için hazırlandı. Teknik bilgi gerekmez. Sırası önemli olduğu için adımları
aşağıdaki sırayla izlemenizi rica ederim.

1. **Bu rehberi okuyun** (birkaç sayfa). Sorguların nasıl yazılacağını anlatır.
2. **10–20 sorgu yazın.** Bunu **konu kataloğuna veya herhangi bir karara bakmadan** yapın. Sorgular,
   bir müvekkilin ya da bir meslektaşın size soracağı türden kısa sorular veya olay anlatımlarıdır.
   Gerçek müvekkil bilgisi kullanmayın; yalnızca kurgusal ve anonim senaryolar yazın.
3. **Sorguları bana gönderin.** Düz bir metin, e-posta veya Word dosyası yeterlidir; her satıra bir
   sorgu yazın. Biçime çevirme işini ben yaparım.
4. **Ancak bundan sonra "Konu kataloğu" dosyasını inceleyin.** Bu dosya, sistemin denendiği yapay
   (sentetik) kararların hukuki içeriğini özetler. Her konunun altındaki "İnceleme notu" kutusuna
   düzeltme ve yorumlarınızı yazabilirsiniz: yanlış madde atıfları, yapay duran gerekçeler, gerçekte
   yaşanan karışıklıklar.
5. **Daha sonra size bir değerlendirme formu göndereceğim** (Excel veya Word). Formda her sorgunuz
   için sistemin bulduğu kararlar karışık sırayla ve hangi yöntemin bulduğu gizlenerek yer alacak. Her
   satıra yalnızca bir puan vereceksiniz: **2** = tam ilgili, **1** = kısmen ilgili, **0** = ilgisiz.

Bilmeniz gerekenler:

- **Kararlar şimdilik yapaydır.** Katalogdaki ve formdaki kararlar gerçek Yargıtay kararı değildir;
  numaraları, tarihleri ve tarafları uydurmadır. Gerçek kararlarla çalışma ayrıca ve izin alındıktan
  sonra yapılacak.
- **Gizlilik.** Sorgularınız ve puanlarınız yalnızca benim bilgisayarımda, bu çalışmanın
  değerlendirmesi için kullanılır; hiçbir dış servise gönderilmez.
- **Neden bu sıra?** Kararları veya kataloğu önceden görmek, sorgulara farkında olmadan oradaki
  kelimelerin girmesine yol açar. Bu da sistemi olduğundan başarılı gösterir. Bağımsız sorgular bu
  çalışmanın en değerli parçasıdır.

Sorunuz olursa bana her zaman yazabilirsiniz. Katkınız için çok teşekkür ederim.

Çetin

## Neden bu rehber var

Şu anki halk dili sorguları, sentetik kararları yazan aynı kaynak (üretici) tarafından yazıldı. Bu
yüzden sorgular kararlarda geçen olgu kelimelerini taşıyor (örneğin "bisiklet", "emekli aylığı") ve
sistemin başarısını olduğundan iyi gösterebilir (`reports/circularity_v2.md`). Sistemi gerçekten
sınamak için, kararları görmemiş birinin, gerçek bir müvekkilin anlatacağı gibi yazdığı sorgulara
ihtiyaç var.

## Kurallar

1. **Önce yazın, sonra bakın.** Sorguları sentetik kararlara, `docs/catalog_for_review.md` dosyasına
   veya arama demosunun sonuçlarına bakmadan yazın. Katalog incelemesini sorgular bittikten sonra
   yapın.
2. **Karar dilini kopyalamayın.** Bir karardan, şablondan veya kitaptan cümle almayın. Aklınızdaki
   meseleyi kendi kelimelerinizle yazın.
3. **10–20 sorgu yeterli.** Az ama özenli sorgular, çok sayıda aceleyle yazılmış sorgudan daha
   değerlidir.
4. **Yalnızca anonim, kurgusal senaryolar.** Gerçek müvekkil bilgisi, dosya numarası, isim, adres,
   tarih, şirket adı veya bir kişiyi tanınır kılacak ayrıntı **kullanmayın**. Gerçek bir dosyadan
   esinlenecekseniz olguları değiştirip genelleştirin ("İstanbul'daki X Ltd." yerine "çalıştığım
   şirket"). Avukatlık sır saklama yükümlülüğü ve KVKK açısından bu kesin bir kuraldır.
5. **Çeşitlilik.** Mümkünse şunları karıştırın:
   - **müvekkil dili** (hukuki terim olmadan, ör. "ev sahibi beni çıkarmak istiyor");
   - **avukat dili** (terimlerle, ör. "temerrüt nedeniyle tahliye, ihtarname şartı");
   - **madde atıflı** sorgular (ör. "TBK 315 süre şartı");
   - **benzer kelimeli ama farklı meseleli** sorgular (ör. "tahliye" kelimesi geçen ama kira değil
     ceza infazı ile ilgili bir soru). Bunlar tuzak sorgulardır.
6. **Alanlar.** Sentetik veri şu alanları kapsıyor: iş, kira, aile, trafik kazası tazminatı,
   tüketici, icra-iflas, ceza, miras. Sorguların çoğunu bu alanlardan seçin. Birkaç tane alan dışı
   sorgu da olabilir; bunlar sistemin "ilgisiz" sonuç verip vermediğini görmek için işe yarar.
7. **Her sorgu tek bir soru.** Bir sorguya birden çok bağımsız mesele koymayın.

## Nasıl teslim edilir

En kolay yol: her satıra bir sorgu yazdığınız düz bir metin dosyası veya bir e-posta taslağı.
İsterseniz her sorgunun yanına kısa bir not ekleyin:

```
1. Ev sahibi oğlunun evleneceğini söyleyip beni çıkarmak istiyor, başka evleri de var.   [müvekkil dili]
2. Haklı nedenle derhal fesihte ihbar tazminatı istenebilir mi?                       [avukat dili]
```

Dosya biçimine (`queries/expert_queries.template.jsonl`) çevirme işini Çetin yapar. Bu aşamada
"hangi kararlar doğru cevap" sorusuyla uğraşmanıza gerek yok. Doğru cevaplar sonra ayrıca
etiketlenecek:

- Birkaç arama yönteminin ilk sonuçları karıştırılır ve hangi yöntemden geldikleri gizlenir. Size bir
  değerlendirme formu (Excel veya Word) olarak gönderilir; her sonuca 0 / 1 / 2 puanı verirsiniz. Bu
  önce sentetik kararlarla, gerçek veri için izin alındıktan sonra da gerçek kararlarla yapılır.

## Sorgular nerede kullanılacak

Sorgular yalnızca bu projenin değerlendirmesinde, Çetin'in bilgisayarında kullanılır. Dış bir
servise gönderilmez. Sonuçlar sentetik sonuçlardan ayrı raporlanır. Arama yöntemleri ve ayarları
sorgularınızı görmeden önce sabitlendi (`docs/preregistration.md`). Bu yüzden sorgularınızla hiçbir
ayar yapılmaz; sorguların tamamı yalnızca ölçüm için kullanılır.
