# Konu kataloğu – hukukçu incelemesi için

Bu belge, sentetik (yapay) karar üreticisinin kullandığı hukuki içeriğin okunabilir özetidir. `src/legal_search/synth/catalog.py` dosyasından otomatik üretilir.

**Belgeler gerçek Yargıtay kararı değildir.** Esas/karar numaraları, tarihler, taraf baş harfleri ve tutarlar rastgeledir. Şablonlardaki `{şehir}`, `{tutar}` gibi alanlar üretim sırasında doldurulur.

## İnceleme sırasında özellikle bakılması rica edilen noktalar

1. Kanun maddesi atıfları doğru mu, güncel mi? (madde numarası, fıkra)
2. Gerekçe metinleri hukuken doğru ve Yargıtay üslubuna uygun mu?
3. Daire ve ilk derece mahkemesi eşleştirmeleri makul mü? (Daire iş bölümü yıllara göre değiştiği için basitleştirildi.)
4. Sorgular bir hukukçunun gerçekten yazacağı türden mi? Eksik/yapay olanlar hangileri?
5. Her konunun 'ilgili belge' tanımı doğru mu? (Aynı konudaki karar = tam ilgili; konu yalnızca ikincil ise = kısmen ilgili)
6. 'Tuzak' eşleşmeleri (aynı kelime, farklı anlam) gerçekte karşılaşılan karışıklıkları yansıtıyor mu?

Notlarınızı doğrudan bu dosyaya, ilgili konunun altına yazabilirsiniz.

Toplam: 8 alan, 24 konu, 6 tuzak eşleşmesi.

## İş Hukuku

### `is_kidem` – kıdem ve ihbar tazminatı alacaklarının tahsili

- **Yargıtay dairesi:** 9. Hukuk Dairesi, 22. Hukuk Dairesi
- **İlk derece mahkemesi:** İş Mahkemesi
- **Atıf yapılan hükümler:** 1475 sayılı İş Kanunu m. 14; 4857 sayılı İş Kanunu m. 24; 4857 sayılı İş Kanunu m. 25/II
- **Birlikte görülebilen konular:** is_fazlamesai

**Olay (dava dilekçesi) varyantları:**

1. Davacı vekili dava dilekçesinde; müvekkilinin davalıya ait işyerinde {start_date} tarihinden {end_date} tarihine kadar {job} olarak çalıştığını, iş sözleşmesinin işverence haklı bir neden gösterilmeksizin feshedildiğini, kıdem ve ihbar tazminatlarının ödenmediğini ileri sürerek {amount} TL kıdem tazminatı ile ihbar tazminatının faiziyle birlikte davalıdan tahsilini talep etmiştir.
2. Davacı, yaklaşık {years} yıl boyunca davalı şirkette {job} olarak görev yaptığını, son aylık brüt ücretinin {wage} TL olduğunu, {end_date} tarihinde sözlü olarak işten çıkarıldığını, SGK'ya bildirilen çıkış kodunun gerçeğe aykırı olduğunu belirterek kıdem tazminatı alacağının hüküm altına alınmasını istemiştir.
3. Davacı vekili, müvekkilinin ücretlerinin son {months} aydır düzenli ödenmediğini, bu nedenle müvekkilinin noter ihtarnamesiyle iş sözleşmesini haklı nedenle feshettiğini, buna rağmen kıdem tazminatının ödenmediğini ileri sürmüştür.

**Savunma varyantları:**

1. Davalı vekili, davacının işyerine mazeretsiz olarak art arda {n} gün devam etmediğini, iş sözleşmesinin İş Kanunu m. 25/II uyarınca haklı nedenle feshedildiğini, bu nedenle kıdem ve ihbar tazminatına hak kazanılmadığını savunarak davanın reddini istemiştir.
2. Davalı, davacının kendi isteğiyle istifa ettiğini, el yazısı istifa dilekçesinin dosyaya sunulduğunu, tazminat taleplerinin yersiz olduğunu savunmuştur.

**Gerekçe paragrafları:**

1. Kıdem tazminatına hak kazanılabilmesi için işçinin en az bir yıl çalışmış olması ve iş sözleşmesinin 1475 sayılı Kanun m. 14 kapsamında sayılan hallerden biriyle sona ermesi gerekir. İş sözleşmesini fesheden taraf, feshin haklı nedene dayandığını ispatla yükümlüdür. Somut olayda davalı işveren, devamsızlık olgusunu usulüne uygun düzenlenmiş tutanak ve tanık beyanlarıyla ispatlayamamıştır.
2. Dosya kapsamındaki tanık anlatımlarına göre davacının işyerine gelmemesinin ücretlerinin düzenli ödenmemesinden kaynaklandığı anlaşılmaktadır. Bu durumda işçinin İş Kanunu m. 24 uyarınca haklı nedenle fesih hakkını kullandığının kabulü gerekir ve davacı kıdem tazminatına hak kazanır; ancak haklı nedenle kendisi fesheden işçi ihbar tazminatı isteyemez.
3. İstifa dilekçesinin işveren baskısı altında alındığı yönündeki iddia tanık beyanlarıyla doğrulanmış olup iradenin serbestçe oluşmadığı anlaşıldığından fesih işverence yapılmış sayılmalı, kıdem ve ihbar tazminatı talepleri kabul edilmelidir.

**Sorgular:**

- *Olay anlatımı:* İşveren devamsızlık iddiasıyla iş sözleşmesini feshetti ama devamsızlığı tutanakla ispatlayamadı; işçi kıdem ve ihbar tazminatı alabilir mi?
- *Olay anlatımı:* Ücretleri aylardır ödenmediği için iş sözleşmesini fesheden işçinin kıdem tazminatı hakkı
- *Kavram:* haksız fesih nedeniyle kıdem ve ihbar tazminatı, feshin ispat yükü
- *Madde atıflı:* 1475 sayılı Kanun 14. madde kıdem tazminatı, 4857 sayılı İş Kanunu 25/II devamsızlık
- *Halk dili (hukuki terim içermez):* Patronum maaşımı aylardır geç yatırıyordu, ben de işi bıraktım. Yıllarca çalıştığım için bana para ödemek zorunda mı?
- *Halk dili (hukuki terim içermez):* On yıl çalıştığım fabrikadan bir gün sebep göstermeden kapıya koydular, hangi paraları alabilirim?

> İnceleme notu: 

### `is_iseiade` – feshin geçersizliğinin tespiti ile işe iade

- **Yargıtay dairesi:** 9. Hukuk Dairesi, 22. Hukuk Dairesi
- **İlk derece mahkemesi:** İş Mahkemesi
- **Atıf yapılan hükümler:** 4857 sayılı İş Kanunu m. 18; 4857 sayılı İş Kanunu m. 21
- **Birlikte görülebilen konular:** —

**Olay (dava dilekçesi) varyantları:**

1. Davacı vekili, müvekkilinin {years} yıldır davalı işyerinde çalıştığını, işyerinde otuzdan fazla işçi bulunduğunu, iş sözleşmesinin performans düşüklüğü gerekçesiyle feshedildiğini ancak fesih bildiriminde somut bir neden gösterilmediğini ileri sürerek feshin geçersizliğine ve işe iadeye karar verilmesini talep etmiştir.
2. Davacı, ekonomik kriz gerekçesiyle yapılan işten çıkarmalar kapsamında sözleşmesinin sona erdirildiğini, ancak kendisinden kısa süre sonra aynı pozisyona yeni işçi alındığını belirterek feshin geçersizliğinin tespitini ve işe iadesini istemiştir.

**Savunma varyantları:**

1. Davalı vekili, feshin yeniden yapılanmaya ilişkin işletmesel karar sonucu geçerli nedene dayandığını, feshin son çare olması ilkesine uyulduğunu savunmuştur.
2. Davalı, davacının performans değerlendirmelerinde art arda düşük puan aldığını, kendisine yazılı uyarı verildiğini savunmuştur.

**Gerekçe paragrafları:**

1. İş Kanunu m. 18 uyarınca otuz veya daha fazla işçi çalıştıran işyerlerinde en az altı aylık kıdemi olan işçinin belirsiz süreli iş sözleşmesini fesheden işveren, işçinin yeterliliğinden veya davranışlarından ya da işletmenin, işyerinin veya işin gereklerinden kaynaklanan geçerli bir sebebe dayanmak zorundadır. Feshin geçerli nedene dayandığını ispat yükü işverendedir.
2. İşletmesel kararın tutarlı biçimde uygulanıp uygulanmadığı ve feshin kaçınılmaz olup olmadığı yargısal denetime tabidir. Fesihten sonra aynı unvanla yeni işçi alındığı tespit edildiğine göre işletmesel kararın tutarlı uygulanmadığı kabul edilmeli, İş Kanunu m. 21 uyarınca davacının işe iadesine, boşta geçen süre ücreti ile işe başlatmama tazminatının belirlenmesine karar verilmelidir.

**Sorgular:**

- *Olay anlatımı:* Ekonomik kriz denilerek işten çıkarılan işçinin yerine kısa süre sonra yeni işçi alınması feshi geçersiz kılar mı?
- *Kavram:* işe iade davası, geçerli fesih nedeni ve işverenin ispat yükü
- *Madde atıflı:* 4857 sayılı İş Kanunu 18, 20 ve 21. maddeleri işe iade
- *Halk dili (hukuki terim içermez):* Şirket küçülme var diyerek beni çıkardı ama bir ay sonra yerime başkasını aldı. Eski görevime geri dönmem mümkün mü?

> İnceleme notu: 

### `is_fazlamesai` – fazla çalışma, hafta tatili ve genel tatil ücreti alacaklarının tahsili

- **Yargıtay dairesi:** 9. Hukuk Dairesi
- **İlk derece mahkemesi:** İş Mahkemesi
- **Atıf yapılan hükümler:** 4857 sayılı İş Kanunu m. 41
- **Birlikte görülebilen konular:** is_kidem

**Olay (dava dilekçesi) varyantları:**

1. Davacı, haftanın altı günü sabah {h1} ile akşam {h2} saatleri arasında çalıştığını, hafta tatili ve ulusal bayram günlerinde de çalıştırıldığını, fazla çalışma ücretlerinin ödenmediğini ileri sürerek fazla mesai, hafta tatili ve genel tatil ücreti alacaklarının tahsilini istemiştir.
2. Davacı vekili, müvekkilinin {job} olarak vardiyalı sistemde çalıştığını, vardiya değişimlerinde düzenli olarak fazla çalışma yaptığını, bu çalışmaların bordrolara yansıtılmadığını ileri sürmüştür.

**Savunma varyantları:**

1. Davalı, fazla çalışma yapıldığı takdirde karşılığının bordrolara yansıtılarak ödendiğini, davacının ihtirazi kayıt koymadan imzaladığı bordroların bulunduğunu savunmuştur.

**Gerekçe paragrafları:**

1. Fazla çalışma yapıldığını ispat yükü işçidedir. İşçinin imzasını taşıyan ve fazla çalışma tahakkuku içeren bordrolar yönünden, ihtirazi kayıt bulunmadıkça bordro dışı fazla çalışmanın yazılı delille ispatı gerekir. Tahakkuk bulunmayan dönemler için tanık beyanıyla ispat mümkündür; ancak işverenle husumetli tanıkların beyanları başka delillerle desteklenmelidir.
2. İş Kanunu m. 41 uyarınca haftalık kırk beş saati aşan çalışmalar fazla çalışmadır. Bilirkişi raporunda tanık anlatımlarına göre haftalık çalışma süresi belirlenmiş, ancak tanık beyanına dayalı hesaplamalarda yapılması gereken hakkaniyet indirimi uygulanmamıştır.

**Sorgular:**

- *Olay anlatımı:* Bordrolarda fazla mesai görünmeyen dönemler için işçi tanıkla fazla çalışma yaptığını ispat edebilir mi?
- *Kavram:* fazla çalışma ücreti alacağının ispatı, tanık beyanı ve imzalı bordro
- *Madde atıflı:* 4857 sayılı İş Kanunu 41. madde fazla çalışma haftalık 45 saat
- *Halk dili (hukuki terim içermez):* Her gün akşam dokuza kadar çalıştırıldım, cumartesileri de gittim ama ekstra saatlerin parasını hiç vermediler.

> İnceleme notu: 

## Kira Hukuku

### `kira_temerrut` – kiracının temerrüdü nedeniyle kiralananın tahliyesi

- **Yargıtay dairesi:** 3. Hukuk Dairesi, 6. Hukuk Dairesi
- **İlk derece mahkemesi:** Sulh Hukuk Mahkemesi
- **Atıf yapılan hükümler:** 6098 sayılı Türk Borçlar Kanunu m. 315; 6098 sayılı Türk Borçlar Kanunu m. 352/2
- **Birlikte görülebilen konular:** —

**Olay (dava dilekçesi) varyantları:**

1. Davacı kiraya veren, davalı kiracının {months} aylık kira bedelini ödemediğini, kendisine noter aracılığıyla otuz günlük süre verilerek temerrüt ihtarı gönderildiğini, verilen süre içinde de ödeme yapılmadığını ileri sürerek kiralananın tahliyesini talep etmiştir.
2. Davacı, aynı kira yılı içinde iki ayrı ayın kira bedelinin geç ödenmesi nedeniyle davalıya iki haklı ihtar çekildiğini belirterek kira sözleşmesinin sona erdiğinin tespiti ile taşınmazın tahliyesini istemiştir.

**Savunma varyantları:**

1. Davalı kiracı, kira bedellerini elden ödediğini, ihtarnamenin usulüne uygun tebliğ edilmediğini savunmuştur.
2. Davalı, kira bedelinin bir kısmını süresi içinde banka hesabına yatırdığını, kalan kısmın ise kiralanandaki tadilat masraflarına mahsup edildiğini savunmuştur.

**Gerekçe paragrafları:**

1. TBK m. 315 uyarınca kiracı, kiralananın tesliminden sonra muaccel olan kira bedelini ödemezse kiraya veren yazılı olarak bir süre verip bu süre içinde de ödenmezse sözleşmeyi feshedeceğini bildirebilir; bu süre konut ve çatılı işyeri kiralarında en az otuz gündür. Kira bedelinin ödendiğinin ispatı kiracıya aittir ve yazılı belge ile yapılmalıdır.
2. TBK m. 352/2 uyarınca kiracı, bir kira yılı içinde kira bedelini ödemediği için kendisine yazılı olarak iki haklı ihtarda bulunulmasına sebep olmuşsa kiraya veren, kira süresinin ve bu sürenin bitiminden itibaren bir ay içinde dava açmak suretiyle kira sözleşmesini sona erdirebilir.

**Sorgular:**

- *Olay anlatımı:* Kiracı ihtarnamede verilen otuz günlük sürede birikmiş kira borcunu ödemedi, tahliye kararı verilebilir mi?
- *Kavram:* kira bedelinin ödenmemesi, temerrüt nedeniyle tahliye ve iki haklı ihtar
- *Madde atıflı:* TBK 315 temerrüt ihtarı, TBK 352/2 iki haklı ihtar
- *Halk dili (hukuki terim içermez):* Evimde oturan kişi aylardır parasını yatırmıyor, notere mektup da çektim. Onu evden çıkarabilir miyim?

> İnceleme notu: 

### `kira_ihtiyac` – ihtiyaç nedeniyle kiralananın tahliyesi

- **Yargıtay dairesi:** 3. Hukuk Dairesi, 6. Hukuk Dairesi
- **İlk derece mahkemesi:** Sulh Hukuk Mahkemesi
- **Atıf yapılan hükümler:** 6098 sayılı Türk Borçlar Kanunu m. 350; 6098 sayılı Türk Borçlar Kanunu m. 355
- **Birlikte görülebilen konular:** —

**Olay (dava dilekçesi) varyantları:**

1. Davacı, kiraya verdiği konuta kendisi ve eşinin emeklilik sonrasında oturmak üzere ihtiyaç duyduğunu, halen kirada oturduğunu ileri sürerek TBK m. 350 uyarınca kiralananın ihtiyaç nedeniyle tahliyesini istemiştir.
2. Davacı, oğlunun evlenecek olması nedeniyle {city} ilindeki taşınmaza konut ihtiyacı bulunduğunu belirterek kiralananın tahliyesine karar verilmesini talep etmiştir.

**Savunma varyantları:**

1. Davalı, ihtiyacın gerçek, samimi ve zorunlu olmadığını, davacının aynı ilçede başka konutları bulunduğunu savunmuştur.

**Gerekçe paragrafları:**

1. İhtiyaç nedeniyle açılan tahliye davalarında ihtiyacın gerçek, samimi ve zorunlu olması gerekir. Kiraya verenin aynı yerde ihtiyacını karşılayabilecek başka boş konutunun bulunması halinde ihtiyacın samimi olmadığı kabul edilir. Mahkemece tanık beyanları ve gerekirse keşif yoluyla ihtiyacın dava tarihinde mevcut olup olmadığı ve devam edip etmediği araştırılmalıdır.
2. Kiralananı ihtiyaç sebebiyle boşaltan kiraya veren, TBK m. 355 uyarınca haklı sebep olmaksızın kiralananı üç yıl geçmedikçe eski kiracısından başkasına kiralayamaz; bu düzenleme ihtiyaç iddiasının samimiyetinin değerlendirilmesinde de göz önünde tutulmalıdır.

**Sorgular:**

- *Olay anlatımı:* Ev sahibi emekli olunca kendisi oturmak istediğini söyleyerek tahliye davası açtı ama aynı ilçede boş başka dairesi var
- *Kavram:* konut ihtiyacı nedeniyle tahliye, ihtiyacın gerçek samimi ve zorunlu olması
- *Madde atıflı:* TBK 350 ihtiyaç sebebiyle tahliye, TBK 355
- *Halk dili (hukuki terim içermez):* Ev sahibim oğlu evlenecek diye evden çıkmamı istiyor ama başka evleri de var, buna zorlanabilir miyim?

> İnceleme notu: 

### `kira_tespit` – kira bedelinin tespiti

- **Yargıtay dairesi:** 3. Hukuk Dairesi
- **İlk derece mahkemesi:** Sulh Hukuk Mahkemesi
- **Atıf yapılan hükümler:** 6098 sayılı Türk Borçlar Kanunu m. 344
- **Birlikte görülebilen konular:** —

**Olay (dava dilekçesi) varyantları:**

1. Davacı kiraya veren, kira sözleşmesinin {years} yılı aşkın süredir devam ettiğini, kira bedelinin emsallerinin çok altında kaldığını ileri sürerek yeni kira döneminde kira bedelinin aylık {amount} TL olarak tespitini istemiştir.

**Savunma varyantları:**

1. Davalı, kira bedelinin her yıl TÜFE oranında artırıldığını, emsal kira bedellerinin abartılı gösterildiğini savunmuştur.

**Gerekçe paragrafları:**

1. TBK m. 344 uyarınca beş yıldan uzun süreli veya beş yıldan sonra yenilenen kira sözleşmelerinde yeni kira yılında kira bedeli, hâkim tarafından tüketici fiyat endeksindeki on iki aylık ortalamalara göre değişim oranı, kiralananın durumu ve emsal kira bedelleri göz önüne alınarak hakkaniyete uygun biçimde belirlenir.
2. Bilirkişi raporunda emsal olarak gösterilen taşınmazların kiralananla konum, yüzölçümü ve nitelik bakımından karşılaştırılabilir olması gerekir. Emsallerin kira sözleşmeleri dosyaya celbedilmeden ve mahallinde keşif yapılmadan rapora dayanılarak hüküm kurulması doğru değildir.

**Sorgular:**

- *Olay anlatımı:* Beş yılı aşan kira ilişkisinde ev sahibi emsal kiralar yüksek diye yeni kira bedelinin mahkemece belirlenmesini istiyor
- *Kavram:* kira bedelinin tespiti davası, emsal kira bedelleri ve hakkaniyet
- *Madde atıflı:* TBK 344 kira tespiti beş yıl
- *Halk dili (hukuki terim içermez):* Yedi yıldır aynı dairede oturuyorum, ev sahibi aylık ödememi mahkeme kararıyla iki katına çıkarmak istiyor.

> İnceleme notu: 

## Aile Hukuku

### `aile_bosanma` – evlilik birliğinin temelinden sarsılması nedeniyle boşanma ile maddi ve manevi tazminat

- **Yargıtay dairesi:** 2. Hukuk Dairesi
- **İlk derece mahkemesi:** Aile Mahkemesi
- **Atıf yapılan hükümler:** 4721 sayılı Türk Medeni Kanunu m. 166/1; 4721 sayılı Türk Medeni Kanunu m. 174
- **Birlikte görülebilen konular:** aile_nafaka, aile_velayet

**Olay (dava dilekçesi) varyantları:**

1. Davacı kadın, davalı kocanın kendisine fiziksel ve sözlü şiddet uyguladığını, ailesine hakaret ettiğini, evlilik birliğinin temelinden sarsıldığını ileri sürerek boşanmalarına, maddi ve manevi tazminata hükmedilmesini talep etmiştir.
2. Davacı koca, davalı kadının ortak konutu terk ederek ailesinin yanına gittiğini, eve dönmesi için yapılan girişimlerin sonuçsuz kaldığını belirterek TMK m. 166/1 uyarınca boşanmaya karar verilmesini istemiştir.

**Savunma varyantları:**

1. Davalı, boşanmaya neden olan olaylarda davacının da ağır kusurlu olduğunu, eşine güven vermeyen davranışlarının bulunduğunu savunmuş ve karşı dava açmıştır.

**Gerekçe paragrafları:**

1. Toplanan delillere göre davalı kocanın eşine fiziksel şiddet uyguladığı ve hakaret ettiği, davacı kadının ise eşine güven vermeyen davranışlarda bulunduğu anlaşılmaktadır. Bu durumda boşanmaya neden olan olaylarda davalı kocanın ağır kusurlu, davacı kadının ise az kusurlu olduğunun kabulü gerekir.
2. TMK m. 174 uyarınca mevcut veya beklenen menfaatleri boşanma yüzünden zedelenen kusursuz veya daha az kusurlu taraf, kusurlu taraftan uygun bir maddi tazminat isteyebilir; boşanmaya sebep olan olaylar yüzünden kişilik hakkı saldırıya uğrayan taraf manevi tazminat talep edebilir. Tazminat miktarı tarafların kusur durumu karşılaştırılarak hakkaniyete uygun belirlenmelidir.

**Sorgular:**

- *Olay anlatımı:* Eşine şiddet uygulayan koca ağır kusurlu sayılır mı, kadın maddi ve manevi tazminat alabilir mi?
- *Kavram:* evlilik birliğinin temelinden sarsılması nedeniyle boşanmada kusur belirlemesi
- *Madde atıflı:* TMK 166/1 boşanma, TMK 174 maddi ve manevi tazminat
- *Halk dili (hukuki terim içermez):* Kocam bana el kaldırıyor ve ailemi aşağılıyor. Ayrılmak istiyorum, ayrıca yaşadıklarım için para da isteyebilir miyim?

> İnceleme notu: 

### `aile_nafaka` – yoksulluk nafakası ve nafakanın artırılması

- **Yargıtay dairesi:** 2. Hukuk Dairesi, 3. Hukuk Dairesi
- **İlk derece mahkemesi:** Aile Mahkemesi
- **Atıf yapılan hükümler:** 4721 sayılı Türk Medeni Kanunu m. 175
- **Birlikte görülebilen konular:** aile_bosanma

**Olay (dava dilekçesi) varyantları:**

1. Davacı kadın, boşanma ile birlikte yoksulluğa düşeceğini, herhangi bir gelirinin bulunmadığını belirterek aylık {amount} TL yoksulluk nafakasına hükmedilmesini istemiştir.
2. Davacı, boşanma kararıyla hükmedilen nafakanın aradan geçen {years} yıllık sürede enflasyon karşısında yetersiz kaldığını ileri sürerek nafakanın artırılmasını talep etmiştir.

**Savunma varyantları:**

1. Davalı, davacının düzenli gelir elde ettiğini, sigortalı olarak çalıştığını, nafaka koşullarının oluşmadığını savunmuştur.

**Gerekçe paragrafları:**

1. TMK m. 175 uyarınca boşanma yüzünden yoksulluğa düşecek taraf, kusuru daha ağır olmamak koşuluyla geçimi için diğer taraftan mali gücü oranında süresiz olarak nafaka isteyebilir. Nafakanın belirlenmesinde tarafların sosyal ve ekonomik durumları ayrıntılı biçimde araştırılmalıdır.
2. Nafakanın artırılması davalarında, son nafaka hükmünden sonraki süreçte tarafların mali durumlarındaki değişiklik ve TÜFE oranı dikkate alınarak hakkaniyete uygun bir artış yapılmalıdır.

**Sorgular:**

- *Olay anlatımı:* Boşandıktan sonra hiçbir geliri olmayan kadın eski eşinden süresiz nafaka isteyebilir mi?
- *Kavram:* yoksulluk nafakasının koşulları ve nafakanın artırılması
- *Madde atıflı:* TMK 175 yoksulluk nafakası
- *Halk dili (hukuki terim içermez):* Eşimden ayrılınca hiç param kalmayacak, çalışmıyorum. Eski eşim bana her ay geçimim için ödeme yapmak zorunda mı?

> İnceleme notu: 

### `aile_velayet` – velayetin değiştirilmesi

- **Yargıtay dairesi:** 2. Hukuk Dairesi
- **İlk derece mahkemesi:** Aile Mahkemesi
- **Atıf yapılan hükümler:** 4721 sayılı Türk Medeni Kanunu m. 183
- **Birlikte görülebilen konular:** aile_bosanma

**Olay (dava dilekçesi) varyantları:**

1. Davacı baba, boşanma kararıyla velayeti anneye verilen müşterek çocuğun annesi tarafından ihmal edildiğini, çocuğun okul devamsızlığının arttığını ileri sürerek velayetin kendisine verilmesini talep etmiştir.

**Savunma varyantları:**

1. Davalı anne, çocuğun bakım ve eğitimiyle bizzat ilgilendiğini, davanın kötü niyetle açıldığını savunmuştur.

**Gerekçe paragrafları:**

1. Velayet düzenlemesinde esas olan çocuğun üstün yararıdır. TMK m. 183 uyarınca durumun değişmesi halinde hâkim, velayetin değiştirilmesine karar verebilir. Mahkemece uzman pedagog veya sosyal çalışmacı aracılığıyla sosyal inceleme raporu alınmalı, idrak çağındaki çocuğun görüşü dinlenmelidir.
2. Velayeti kendisine verilmeyen ebeveyn ile çocuk arasında, çocuğun yaşı ve ihtiyaçları gözetilerek kişisel ilişki tesis edilmelidir.

**Sorgular:**

- *Olay anlatımı:* Boşandıktan sonra çocuğu ihmal eden annenin elinden velayet alınıp babaya verilebilir mi?
- *Kavram:* velayetin değiştirilmesi, çocuğun üstün yararı ve sosyal inceleme raporu
- *Madde atıflı:* TMK 183 velayetin değiştirilmesi
- *Halk dili (hukuki terim içermez):* Ayrıldığım eşim oğlumuzla ilgilenmiyor, okula bile düzgün göndermiyor. Çocuğun benim yanımda kalmasını sağlayabilir miyim?

> İnceleme notu: 

## Trafik Kazası Tazminatı

### `trafik_destek` – trafik kazası nedeniyle destekten yoksun kalma tazminatı

- **Yargıtay dairesi:** 4. Hukuk Dairesi, 17. Hukuk Dairesi
- **İlk derece mahkemesi:** Asliye Ticaret Mahkemesi, Asliye Hukuk Mahkemesi
- **Atıf yapılan hükümler:** 2918 sayılı Karayolları Trafik Kanunu m. 85; 6098 sayılı Türk Borçlar Kanunu m. 53
- **Birlikte görülebilen konular:** —

**Olay (dava dilekçesi) varyantları:**

1. Davacılar, murisleri {deceased}'nin {date} tarihinde davalı sigorta şirketine zorunlu mali sorumluluk sigortası ile sigortalı aracın çarpması sonucu vefat ettiğini, murisin eşi ve çocukları olarak destekten yoksun kaldıklarını ileri sürerek destekten yoksun kalma tazminatı talep etmişlerdir.
2. Davacı anne ve baba, {date} tarihinde meydana gelen kazada {years} yaşındaki çocuklarının hayatını kaybettiğini, ileride kendilerine destek olacağını ileri sürerek destek tazminatı ile manevi tazminat istemişlerdir.

**Savunma varyantları:**

1. Davalı sigorta şirketi, kazada murisin de yaya olarak kusurlu olduğunu, sorumluluğunun poliçe limitiyle sınırlı bulunduğunu savunmuştur.

**Gerekçe paragrafları:**

1. TBK m. 53 uyarınca ölüm halinde ölenin desteğinden yoksun kalan kişilerin bu sebeple uğradıkları kayıplar tazmin edilir. Destek tazminatı hesaplanırken murisin gelir durumu, desteklenenlerin yaşları, bakiye ömürleri ve destek payları belirlenmeli; hesaplamada güncel yaşam tablosu ve progresif rant yöntemi esas alınmalıdır.
2. KTK m. 85 uyarınca motorlu aracın işletilmesi bir kişinin ölümüne neden olursa işleten ve aracın bağlı olduğu teşebbüs sahibi müteselsilen sorumludur. Kusur oranının belirlenmesinde ceza dosyasındaki rapor hukuk hâkimini bağlamaz; çelişki bulunması halinde Adli Tıp Kurumu Trafik İhtisas Dairesinden rapor alınmalıdır.

**Sorgular:**

- *Olay anlatımı:* Trafik kazasında ölen babanın eşi ve çocukları sigorta şirketinden tazminat isteyebilir mi, yayanın kusuru tazminatı azaltır mı?
- *Kavram:* destekten yoksun kalma tazminatının hesaplanması ve sigorta şirketinin sorumluluğu
- *Madde atıflı:* TBK 53 destekten yoksun kalma, KTK 85 işletenin sorumluluğu
- *Halk dili (hukuki terim içermez):* Babam karşıdan karşıya geçerken bir arabanın çarpmasıyla öldü. Annem ve biz kardeşler onun bize bakmasından mahrum kaldık; kimden ne isteyebiliriz?

> İnceleme notu: 

### `trafik_bedensel` – trafik kazası nedeniyle sürekli iş göremezlik ve manevi tazminat

- **Yargıtay dairesi:** 4. Hukuk Dairesi, 17. Hukuk Dairesi
- **İlk derece mahkemesi:** Asliye Hukuk Mahkemesi
- **Atıf yapılan hükümler:** 6098 sayılı Türk Borçlar Kanunu m. 52; 6098 sayılı Türk Borçlar Kanunu m. 54
- **Birlikte görülebilen konular:** trafik_arac

**Olay (dava dilekçesi) varyantları:**

1. Davacı, {date} tarihinde davalının sevk ve idaresindeki aracın kırmızı ışıkta geçerek motosikletine çarpması sonucu yaralandığını, %{pct} oranında kalıcı maluliyetinin bulunduğunu ileri sürerek sürekli iş göremezlik tazminatı ile manevi tazminat talep etmiştir.
2. Davacı vekili, müvekkilinin yaya geçidinde davalıya ait aracın çarpması sonucu ağır yaralandığını, uzun süre tedavi gördüğünü, mesleğini icra edemez hale geldiğini ileri sürmüştür.

**Savunma varyantları:**

1. Davalılar, davacının kask takmadığını, müterafik kusurunun bulunduğunu, maluliyet oranının fazla belirlendiğini savunmuştur.

**Gerekçe paragrafları:**

1. TBK m. 54 uyarınca bedensel zararlar; tedavi giderleri, kazanç kaybı, çalışma gücünün azalmasından ya da yitirilmesinden doğan kayıplar ve ekonomik geleceğin sarsılmasından doğan kayıplardır. Maluliyet oranı, kaza tarihinde yürürlükte olan yönetmeliğe göre ve Adli Tıp Kurumundan alınacak raporla belirlenmelidir.
2. Kask takılmamasının yaralanmanın ağırlaşmasına etkisi varsa TBK m. 52 uyarınca tazminattan indirim yapılabilir; manevi tazminat miktarı ise olayın oluş şekli, kusur oranları ve tarafların ekonomik durumu gözetilerek belirlenmelidir.

**Sorgular:**

- *Olay anlatımı:* Kırmızı ışıkta geçen aracın çarpması sonucu kalıcı sakat kalan motosikletli kask takmamışsa tazminattan indirim yapılır mı?
- *Kavram:* sürekli iş göremezlik, maluliyet oranı ve tazminat hesabı
- *Madde atıflı:* TBK 54 bedensel zarar, TBK 52 müterafik kusur indirimi
- *Halk dili (hukuki terim içermez):* Motorla giderken bir araba ışıkta durmadı, bacağım kalıcı olarak hasar gördü ve eskisi gibi çalışamıyorum. Kaskım yoktu diye alacağım para düşer mi?

> İnceleme notu: 

### `trafik_arac` – trafik kazası nedeniyle araç hasarı ve değer kaybı tazminatı

- **Yargıtay dairesi:** 17. Hukuk Dairesi, 4. Hukuk Dairesi
- **İlk derece mahkemesi:** Asliye Ticaret Mahkemesi
- **Atıf yapılan hükümler:** 2918 sayılı Karayolları Trafik Kanunu m. 85
- **Birlikte görülebilen konular:** —

**Olay (dava dilekçesi) varyantları:**

1. Davacı, aracının {date} tarihinde davalıya ait aracın arkadan çarpması sonucu hasar gördüğünü, onarıma rağmen aracında değer kaybı oluştuğunu, onarım süresince ikame araç kiralamak zorunda kaldığını belirterek araç hasar bedeli, değer kaybı ve kazanç kaybı talep etmiştir.

**Savunma varyantları:**

1. Davalı sigorta şirketi, hasar bedelinin ödendiğini, değer kaybı talebinin poliçe genel şartlarına göre hesaplanması gerektiğini savunmuştur.

**Gerekçe paragrafları:**

1. Araçta meydana gelen değer kaybı, aracın kaza tarihindeki hasarsız piyasa değeri ile onarıldıktan sonraki piyasa değeri arasındaki fark olarak belirlenmelidir. Daha önce ağır hasar kaydı bulunan araçlarda ayrıca değer kaybı oluşmayacağı kabul edilir.
2. Onarım süresi makul süre ile sınırlı tutularak ikame araç gideri hesaplanmalı, KTK m. 85 kapsamında işletenin ve sigortacının sorumluluk sınırları ayrı ayrı belirlenmelidir.

**Sorgular:**

- *Olay anlatımı:* Arkadan çarpılan ve tamir edilen aracın piyasa değerinin düşmesi için tazminat istenebilir mi?
- *Kavram:* araç değer kaybının hesaplanması, onarım süresi ve ikame araç bedeli
- *Madde atıflı:* KTK 85 araç hasarı değer kaybı zorunlu mali sorumluluk sigortası
- *Halk dili (hukuki terim içermez):* Arabama arkadan çarptılar, tamir ettirdim ama artık satarken çok daha az para ediyor. Bu farkı karşı taraftan alabilir miyim?

> İnceleme notu: 

## Tüketici Hukuku

### `tuketici_ayipli` – ayıplı malın ayıpsız misli ile değiştirilmesi veya bedel iadesi

- **Yargıtay dairesi:** 3. Hukuk Dairesi, 13. Hukuk Dairesi
- **İlk derece mahkemesi:** Tüketici Mahkemesi
- **Atıf yapılan hükümler:** 6502 sayılı Kanun'un 8. maddesi
- **Birlikte görülebilen konular:** —

**Olay (dava dilekçesi) varyantları:**

1. Davacı tüketici, davalıdan satın aldığı {product_gen} kısa süre içinde arızalandığını, servise birden fazla kez gönderilmesine rağmen arızanın giderilmediğini ileri sürerek malın ayıpsız misli ile değiştirilmesini, bu mümkün olmazsa bedel iadesini talep etmiştir.
2. Davacı, {date} tarihinde satın aldığı {product_gen} teslimden itibaren üçüncü ayında aynı arızayı tekrar verdiğini, satıcının değişim talebini reddettiğini belirtmiştir.

**Savunma varyantları:**

1. Davalı, arızanın kullanıcı hatasından kaynaklandığını, garanti kapsamı dışında olduğunu savunmuştur.

**Gerekçe paragrafları:**

1. 6502 sayılı Kanun'un 8. maddesi uyarınca sözleşmeye uygun olmayan mal ayıplı maldır. Aynı Kanun'un 11. maddesi gereği malın ayıplı olduğunun anlaşılması durumunda tüketici; sözleşmeden dönme, satış bedelinden indirim, ücretsiz onarım veya malın ayıpsız misli ile değiştirilmesi seçimlik haklarından birini kullanabilir. Satıcı, tüketicinin tercih ettiği bu talebi yerine getirmekle yükümlüdür.
2. Ayıbın kullanıcı hatasından kaynaklanıp kaynaklanmadığının belirlenmesi için uzman bilirkişiden rapor alınmalıdır; teslim tarihinden itibaren altı ay içinde ortaya çıkan ayıpların teslim tarihinde var olduğu kabul edilir.

**Sorgular:**

- *Olay anlatımı:* Garanti süresinde defalarca arızalanan buzdolabının satıcı tarafından yenisiyle değiştirilmesi talebi
- *Kavram:* ayıplı mal, tüketicinin seçimlik hakları ve bedel iadesi
- *Madde atıflı:* 6502 sayılı Kanun 8 ve 11. madde ayıplı mal
- *Halk dili (hukuki terim içermez):* Aldığım çamaşır makinesi ikinci ayında bozuldu, tamire götürdüm yine aynı sorun çıktı. Parasını geri alabilir miyim?

> İnceleme notu: 

### `tuketici_kredi` – kredi sözleşmesi nedeniyle tahsil edilen masrafların iadesi

- **Yargıtay dairesi:** 3. Hukuk Dairesi, 13. Hukuk Dairesi
- **İlk derece mahkemesi:** Tüketici Mahkemesi, {city} Tüketici Hakem Heyeti kararına itiraz üzerine Tüketici Mahkemesi
- **Atıf yapılan hükümler:** —
- **Birlikte görülebilen konular:** —

**Olay (dava dilekçesi) varyantları:**

1. Davacı, davalı bankadan kullandığı konut kredisi nedeniyle kendisinden {amount} TL dosya masrafı, ekspertiz ücreti ve hayat sigortası primi adı altında kesinti yapıldığını, bu kesintilerin haksız olduğunu ileri sürerek iadesini talep etmiştir.

**Savunma varyantları:**

1. Davalı banka, kesintilerin sözleşmede açıkça yer aldığını ve davacının imzasıyla kabul edildiğini savunmuştur.

**Gerekçe paragrafları:**

1. Tüketici kredisi ve konut finansmanı sözleşmelerinde tüketiciden alınabilecek ücret, masraf ve komisyonlar ilgili mevzuatla sınırlıdır. Bankanın tahsil ettiği masrafların gerçekten yapıldığını ve hizmet karşılığı olduğunu belgelemesi gerekir.
2. Önceden hazırlanmış genel işlem koşulu niteliğindeki ve tüketicinin içeriğine etki edemediği sözleşme hükümleri, tüketici aleyhine dengesizlik yaratıyorsa haksız şart niteliğindedir ve tüketici yönünden kesin hükümsüzdür.

**Sorgular:**

- *Olay anlatımı:* Banka konut kredisi verirken dosya masrafı ve ekspertiz ücreti kesti, bu paralar geri istenebilir mi?
- *Kavram:* kredi dosya masrafının iadesi ve haksız şart
- *Madde atıflı:* 6502 sayılı Kanun haksız şart, tüketici kredisi masrafları
- *Halk dili (hukuki terim içermez):* Ev almak için finans kuruluşundan borç aldım, bir sürü kalem adı altında benden ekstra para kestiler. Bunları geri alabilir miyim?

> İnceleme notu: 

### `tuketici_cayma` – mesafeli satış sözleşmesinden cayma nedeniyle bedel iadesi

- **Yargıtay dairesi:** 3. Hukuk Dairesi, 13. Hukuk Dairesi
- **İlk derece mahkemesi:** Tüketici Mahkemesi
- **Atıf yapılan hükümler:** 6502 sayılı Kanun'un 48. maddesi
- **Birlikte görülebilen konular:** —

**Olay (dava dilekçesi) varyantları:**

1. Davacı, internet üzerinden satın aldığı {product_acc} teslim aldıktan sonra on dört gün içinde iade etmek istediğini, ancak davalı satıcının ambalajın açıldığı gerekçesiyle iadeyi kabul etmediğini ileri sürerek ödediği bedelin iadesini istemiştir.

**Savunma varyantları:**

1. Davalı, ürünün kullanıldığını ve yeniden satılabilir özelliğini yitirdiğini savunmuştur.

**Gerekçe paragrafları:**

1. 6502 sayılı Kanun'un 48. maddesi ve Mesafeli Sözleşmeler Yönetmeliği uyarınca tüketici, on dört gün içinde herhangi bir gerekçe göstermeksizin ve cezai şart ödemeksizin mesafeli sözleşmeden cayma hakkına sahiptir.
2. Malın yalnızca ambalajının açılmış olması, mal niteliği itibarıyla iadesi mümkün olmayan mallar kapsamında değilse cayma hakkının kullanılmasına engel değildir; malın olağan kullanımı dışında yıpratılıp yıpratılmadığı ayrıca değerlendirilmelidir.

**Sorgular:**

- *Olay anlatımı:* İnternetten alınan ürün ambalajı açıldı diye on dört gün içinde iade edilemez mi?
- *Kavram:* mesafeli satışta cayma hakkı ve ambalajın açılması
- *Madde atıflı:* 6502 sayılı Kanun 48. madde mesafeli sözleşmeler cayma hakkı
- *Halk dili (hukuki terim içermez):* Online siteden kulaklık aldım, kutusunu açtım ama beğenmedim. Bir hafta sonra geri göndermek istedim, kabul etmiyorlar.

> İnceleme notu: 

## İcra ve İflas Hukuku

### `icra_itirazin_iptali` – itirazın iptali ve icra inkâr tazminatı

- **Yargıtay dairesi:** 19. Hukuk Dairesi, 3. Hukuk Dairesi
- **İlk derece mahkemesi:** Asliye Ticaret Mahkemesi, Asliye Hukuk Mahkemesi
- **Atıf yapılan hükümler:** 2004 sayılı İcra ve İflas Kanunu m. 67
- **Birlikte görülebilen konular:** —

**Olay (dava dilekçesi) varyantları:**

1. Davacı alacaklı, davalı borçlu hakkında {amount} TL fatura alacağına dayalı olarak ilamsız icra takibi başlattığını, borçlunun borca haksız olarak itiraz etmesi üzerine takibin durduğunu ileri sürerek itirazın iptaline, takibin devamına ve icra inkâr tazminatına hükmedilmesini talep etmiştir.

**Savunma varyantları:**

1. Davalı, faturaya konu malların kendisine teslim edilmediğini, ticari defterlerinde böyle bir borç kaydı bulunmadığını savunmuştur.

**Gerekçe paragrafları:**

1. İİK m. 67 uyarınca takibe itiraz edilen alacaklı, itirazın tebliğinden itibaren bir yıl içinde genel hükümlere göre alacağının varlığını ispat ederek itirazın iptalini dava edebilir. İcra inkâr tazminatına hükmedilebilmesi için alacağın likit, yani belirli veya borçlu tarafından belirlenebilir olması gerekir.
2. Tarafların ticari defterleri üzerinde bilirkişi incelemesi yaptırılarak faturaya konu malların teslim edilip edilmediği belirlenmeli, sevk irsaliyeleri ve teslim belgeleri dosyaya celbedilmelidir.

**Sorgular:**

- *Olay anlatımı:* Fatura alacağı için başlatılan icra takibine borçlu itiraz etti, alacaklı ne yapmalı ve inkâr tazminatı alabilir mi?
- *Kavram:* itirazın iptali davası, icra inkâr tazminatı ve likit alacak
- *Madde atıflı:* İİK 67 itirazın iptali icra inkâr tazminatı
- *Halk dili (hukuki terim içermez):* Bana borcu olan firma, alacağım için başlattığım yasal süreci 'borcum yok' diyerek durdurdu. Parayı nasıl tahsil ederim?

> İnceleme notu: 

### `icra_menfi_tespit` – borçlu olmadığının tespiti (menfi tespit)

- **Yargıtay dairesi:** 19. Hukuk Dairesi, 11. Hukuk Dairesi
- **İlk derece mahkemesi:** Asliye Ticaret Mahkemesi
- **Atıf yapılan hükümler:** 2004 sayılı İcra ve İflas Kanunu m. 72
- **Birlikte görülebilen konular:** —

**Olay (dava dilekçesi) varyantları:**

1. Davacı, davalı tarafından aleyhine bonoya dayalı olarak kambiyo senetlerine mahsus haciz yoluyla takip başlatıldığını, senetteki imzanın kendisine ait olmadığını ve davalıya herhangi bir borcu bulunmadığını ileri sürerek borçlu olmadığının tespitini istemiştir.

**Savunma varyantları:**

1. Davalı, senedin taraflar arasındaki ticari ilişki kapsamında verildiğini, imzanın davacıya ait olduğunu savunmuştur.

**Gerekçe paragrafları:**

1. İİK m. 72 uyarınca borçlu, icra takibinden önce veya sonra menfi tespit davası açabilir. İmza inkârı halinde imzanın borçluya ait olduğunu ispat yükü senede dayanan alacaklıdadır ve mahkemece Adli Tıp Kurumu veya uzman bilirkişiden imza incelemesi yaptırılmalıdır.
2. Davanın kabulü halinde, takibin haksız ve kötü niyetli olduğu anlaşılırsa alacaklı aleyhine yüzde yirmiden aşağı olmamak üzere tazminata hükmedilir.

**Sorgular:**

- *Olay anlatımı:* Üzerindeki imzayı atmadığım senede dayanarak hakkımda icra takibi başlatıldı, borçlu olmadığımı nasıl tespit ettiririm?
- *Kavram:* menfi tespit davası ve imza inkârında ispat yükü
- *Madde atıflı:* İİK 72 menfi tespit kambiyo senedi
- *Halk dili (hukuki terim içermez):* Benim yazmadığım ve altında benim olmayan bir isim bulunan bir kâğıda dayanarak benden para istiyorlar. Borcum olmadığını mahkemeye nasıl kanıtlatırım?

> İnceleme notu: 

### `icra_haczedilmezlik` – haczedilmezlik şikâyeti

- **Yargıtay dairesi:** 12. Hukuk Dairesi
- **İlk derece mahkemesi:** İcra Hukuk Mahkemesi
- **Atıf yapılan hükümler:** 2004 sayılı İcra ve İflas Kanunu m. 82; 2004 sayılı İcra ve İflas Kanunu m. 83
- **Birlikte görülebilen konular:** —

**Olay (dava dilekçesi) varyantları:**

1. Şikâyetçi borçlu, alacaklı tarafından başlatılan takip kapsamında emekli maaşına haciz konulduğunu, ayrıca ailesiyle birlikte oturduğu tek evinin haczedildiğini ileri sürerek haczedilmezlik şikâyetinin kabulünü istemiştir.

**Savunma varyantları:**

1. Alacaklı vekili, evin borçlunun haline münasip olanın çok üzerinde değerde olduğunu, borçlunun emekli maaşının haczine kredi sözleşmesinde muvafakat ettiğini savunmuştur.

**Gerekçe paragrafları:**

1. İİK m. 82 uyarınca borçlunun haline münasip evi haczedilemez; ancak evin değeri fazla ise borçlu ve ailesinin ihtiyacına yetecek değerde bir evin alınabileceği bedelin dışında kalan kısım için satış yapılabilir. Mahkemece kıymet takdiri ve keşif yoluyla evin haline münasip olup olmadığı belirlenmelidir.
2. İİK m. 83 uyarınca maaşlar, borçlu ve ailesinin geçimi için zaruri olan miktar tenzil edildikten sonra haczedilebilir. Emekli maaşının haczi ise ancak borçlunun açık muvafakati ile mümkündür; kredi sözleşmesinin matbu hükümlerine dayanan muvafakat geçerli kabul edilmez.

**Sorgular:**

- *Olay anlatımı:* Borçlunun ailesiyle oturduğu tek evi ve emekli maaşı haczedilebilir mi?
- *Kavram:* haczedilmezlik şikâyeti, haline münasip ev ve emekli maaşı haczi
- *Madde atıflı:* İİK 82 haline münasip ev, İİK 83 maaş haczi
- *Halk dili (hukuki terim içermez):* Borcum yüzünden evime ve emekli aylığıma el konulmak isteniyor, oturduğum başka yer yok. Bunu durdurabilir miyim?

> İnceleme notu: 

## Ceza Hukuku

### `ceza_hirsizlik` – nitelikli hırsızlık

- **Yargıtay dairesi:** 2. Ceza Dairesi, 13. Ceza Dairesi
- **İlk derece mahkemesi:** Asliye Ceza Mahkemesi
- **Suç (başlıkta):** nitelikli hırsızlık
- **Atıf yapılan hükümler:** 5237 sayılı Türk Ceza Kanunu m. 141; 5237 sayılı Türk Ceza Kanunu m. 142; 5237 sayılı Türk Ceza Kanunu m. 168
- **Birlikte görülebilen konular:** ceza_tutukluluk

**Olay (dava dilekçesi) varyantları:**

1. Sanığın, {date} günü gece saatlerinde katılana ait işyerinin kapısını zorlayarak içeri girdiği ve kasada bulunan {amount} TL ile cep telefonunu alarak olay yerinden uzaklaştığı iddia olunmuştur.
2. Sanığın, apartman girişinde bulunan ve kilitli olmayan bisikleti alıp götürdüğü, olay yerindeki güvenlik kamerası kayıtlarından teşhis edildiği anlaşılmıştır.

**Savunma varyantları:**

1. Sanık savunmasında, olay günü başka bir şehirde bulunduğunu, kamera kayıtlarındaki kişinin kendisi olmadığını beyan etmiştir.
2. Sanık, suçlamayı kabul ederek pişmanlık duyduğunu, katılanın zararını gidermek istediğini belirtmiştir.

**Gerekçe paragrafları:**

1. TCK m. 141 basit hırsızlığı, TCK m. 142 ise nitelikli hırsızlık hallerini düzenlemektedir. Bina veya eklentileri içinde bulunan eşya hakkında işlenen hırsızlık nitelikli hal oluşturur; işyerine geceleyin girilmesi nedeniyle işyeri dokunulmazlığının ihlali suçunun da ayrıca değerlendirilmesi gerekir.
2. TCK m. 168 kapsamındaki etkin pişmanlık hükümleri, sanığın katılanın zararını kovuşturma evresinde, hüküm verilmeden önce gidermesi halinde uygulanmalıdır; kısmi iade halinde katılanın rızası aranmalıdır.

**Sorgular:**

- *Olay anlatımı:* Gece işyerinin kapısını zorlayıp kasadaki parayı alan sanığa hangi suçtan ceza verilir, zararı giderirse indirim olur mu?
- *Kavram:* nitelikli hırsızlık ve zararın giderilmesi nedeniyle etkin pişmanlık
- *Madde atıflı:* TCK 141 ve 142 hırsızlık, TCK 168 etkin pişmanlık
- *Halk dili (hukuki terim içermez):* Dükkânıma gece biri girip çekmecedeki paraları alıp kaçtı. Yakalanan kişi parayı geri öderse cezası hafifler mi?

> İnceleme notu: 

### `ceza_dolandiricilik` – nitelikli dolandırıcılık

- **Yargıtay dairesi:** 15. Ceza Dairesi, 11. Ceza Dairesi
- **İlk derece mahkemesi:** Ağır Ceza Mahkemesi
- **Suç (başlıkta):** nitelikli dolandırıcılık
- **Atıf yapılan hükümler:** 5237 sayılı Türk Ceza Kanunu m. 157; 5237 sayılı Türk Ceza Kanunu m. 158
- **Birlikte görülebilen konular:** ceza_tutukluluk

**Olay (dava dilekçesi) varyantları:**

1. Sanığın, kendisini banka görevlisi olarak tanıtıp katılanı telefonla aradığı, hesabının güvenliği için para transferi yapması gerektiğini söyleyerek katılanın {amount} TL'yi kendi kullanımındaki hesaba göndermesini sağladığı iddia olunmuştur.
2. Sanığın, internet üzerinden ilan vererek satışa sunduğu aracı göndermeyeceği halde katılandan kapora adı altında {amount} TL aldığı anlaşılmıştır.

**Savunma varyantları:**

1. Sanık, banka hesabını tanımadığı bir kişiye kullandırdığını, paranın kendisi tarafından çekilmediğini savunmuştur.

**Gerekçe paragrafları:**

1. TCK m. 157 kapsamındaki dolandırıcılık suçu, hileli davranışlarla bir kimseyi aldatıp onun veya başkasının zararına olarak kendisine veya başkasına yarar sağlanmasıyla oluşur. Hilenin, mağdurun denetim imkânını ortadan kaldıracak yoğunlukta olup olmadığı somut olayda tartışılmalıdır.
2. Suçun banka veya kredi kurumlarının ya da bilişim sistemlerinin araç olarak kullanılması suretiyle işlenmesi TCK m. 158 uyarınca nitelikli hal oluşturur. Hesabını başkasına kullandıran sanığın eylemine iştirak iradesinin bulunup bulunmadığı araştırılmalıdır.

**Sorgular:**

- *Olay anlatımı:* Kendini banka görevlisi gibi tanıtıp telefonda para transferi yaptıran kişinin eylemi nitelikli dolandırıcılık mıdır?
- *Kavram:* bilişim sistemleri kullanılarak nitelikli dolandırıcılık ve hile
- *Madde atıflı:* TCK 157 ve 158 nitelikli dolandırıcılık
- *Halk dili (hukuki terim içermez):* Biri arayıp bankadan aradığını söyledi, hesabım tehlikedeymiş, parayı başka hesaba atmamı istedi. Kandırıldım, bu kişi nasıl bir ceza alır?

> İnceleme notu: 

### `ceza_tutukluluk` – tutukluluğun devamı, tahliye ve mahsup

- **Yargıtay dairesi:** 1. Ceza Dairesi, 3. Ceza Dairesi
- **İlk derece mahkemesi:** Ağır Ceza Mahkemesi
- **Suç (başlıkta):** yağma
- **Atıf yapılan hükümler:** 5237 sayılı Türk Ceza Kanunu m. 63; 5271 sayılı Ceza Muhakemesi Kanunu m. 100
- **Birlikte görülebilen konular:** —

**Olay (dava dilekçesi) varyantları:**

1. Sanığın {date} tarihinde yakalanarak tutuklandığı, yargılama süresince {months} ay tutuklu kaldığı, müdafiin her duruşmada sanığın tahliyesini talep ettiği, mahkemece tahliye talebinin reddine karar verildiği anlaşılmıştır.
2. Sanık müdafii, sanığın uzun süredir tutuklu bulunduğunu, delillerin toplandığını, kaçma şüphesinin bulunmadığını ileri sürerek adli kontrol hükümleri uygulanarak tahliyesini istemiştir.

**Savunma varyantları:**

1. Sanık müdafii, tutukluluğun ölçüsüz olduğunu ve tutukluluğun devamına ilişkin kararların matbu gerekçelerle verildiğini ileri sürmüştür.

**Gerekçe paragrafları:**

1. CMK m. 100 uyarınca tutuklama kararı verilebilmesi için kuvvetli suç şüphesinin varlığını gösteren somut delillerin ve bir tutuklama nedeninin bulunması gerekir; işin önemi, verilmesi beklenen ceza veya güvenlik tedbiri ile ölçülü olmayan tutuklama kararı verilemez. Her duruşmada tutukluluğun devamı gerekip gerekmediği somut gerekçelerle tartışılmalıdır.
2. TCK m. 63 uyarınca hükümden önce gerçekleşen ve şahsi hürriyeti sınırlayan bütün haller nedeniyle geçirilen süreler hükmolunan hapis cezasından mahsup edilir. Mahkemece hükümle birlikte sanığın tahliyesine karar verilmiş, ancak tutuklulukta geçen sürenin mahsubu gözetilmemiştir.

**Sorgular:**

- *Olay anlatımı:* Uzun süredir tutuklu yargılanan sanığın tutukluluğunun devamına matbu gerekçeyle karar verilmesi hukuka aykırı mı?
- *Kavram:* tutukluluğun devamında ölçülülük, tahliye talebi ve mahsup
- *Madde atıflı:* CMK 100 tutuklama nedenleri, TCK 63 mahsup
- *Halk dili (hukuki terim içermez):* Kardeşim bir yıldır cezaevinde mahkemenin sonucunu bekliyor, hâkim her duruşmada aynı cümleyle bırakmıyor. Bu yasal mı?

> İnceleme notu: 

## Miras Hukuku

### `miras_tenkis` – saklı payın ihlali nedeniyle tenkis

- **Yargıtay dairesi:** 1. Hukuk Dairesi, 3. Hukuk Dairesi
- **İlk derece mahkemesi:** Asliye Hukuk Mahkemesi
- **Atıf yapılan hükümler:** 4721 sayılı Türk Medeni Kanunu m. 560
- **Birlikte görülebilen konular:** —

**Olay (dava dilekçesi) varyantları:**

1. Davacılar, murisin sağlığında maliki olduğu taşınmazların tamamını davalı oğluna bağışladığını, bu tasarrufla saklı paylarının ihlal edildiğini ileri sürerek tenkis talebinde bulunmuşlardır.
2. Davacı, murisin düzenlediği vasiyetname ile mirasının tamamını davalıya bıraktığını, saklı payına tecavüz edildiğini belirterek tenkise karar verilmesini istemiştir.

**Savunma varyantları:**

1. Davalı, bağışların murisin bakımını üstlenmesi karşılığında yapıldığını, ayrıca davanın hak düşürücü süre geçtikten sonra açıldığını savunmuştur.

**Gerekçe paragrafları:**

1. TMK m. 560 uyarınca mirasbırakan tasarruf yetkisini aşarsa, saklı paylı mirasçılar saklı paylarını elde edemedikleri takdirde, aşılan kısmın tenkisini dava edebilirler. Tenkis hesabında terekenin aktif ve pasifi belirlenmeli, sağlararası kazandırmalar terekeye eklenerek tasarruf nisabı ve saklı paylar hesaplanmalıdır.
2. Tenkis davası, mirasçıların saklı paylarının zedelendiğini öğrendikleri tarihten itibaren bir yıl ve her halde vasiyetnamelerde vasiyetnamenin açılması, diğer tasarruflarda mirasın açılması tarihinden itibaren on yıl içinde açılmalıdır.

**Sorgular:**

- *Olay anlatımı:* Babam ölmeden önce bütün evlerini ağabeyime bağışladı, diğer kardeşler saklı paylarını isteyebilir mi?
- *Kavram:* saklı payın ihlali, tenkis davası ve tasarruf nisabı
- *Madde atıflı:* TMK 560 tenkis saklı pay
- *Halk dili (hukuki terim içermez):* Annem vefat etmeden önce her şeyini tek bir kardeşimize bıraktı, bize hiçbir şey kalmadı. Bir kısmını geri alabilir miyiz?

> İnceleme notu: 

### `miras_muvazaa` – muris muvazaası nedeniyle tapu iptali ve tescil

- **Yargıtay dairesi:** 1. Hukuk Dairesi
- **İlk derece mahkemesi:** Asliye Hukuk Mahkemesi
- **Atıf yapılan hükümler:** 01.04.1974 tarihli ve 1/2 sayılı İçtihadı Birleştirme Kararı
- **Birlikte görülebilen konular:** —

**Olay (dava dilekçesi) varyantları:**

1. Davacılar, murisin maliki olduğu taşınmazı mirasçılardan mal kaçırmak amacıyla davalıya tapuda satış göstererek devrettiğini, gerçekte bir bedel ödenmediğini, işlemin muvazaalı olduğunu ileri sürerek tapu iptali ve tescil talep etmişlerdir.

**Savunma varyantları:**

1. Davalı, taşınmazı gerçek bedelini ödeyerek satın aldığını, ödemenin elden yapıldığını savunmuştur.

**Gerekçe paragrafları:**

1. 01.04.1974 tarihli ve 1/2 sayılı İçtihadı Birleştirme Kararı uyarınca, mirasbırakanın gerçekte bağışlamak istediği taşınmazını mirasçılarından mal kaçırmak amacıyla tapuda satış gibi göstermesi halinde muvazaa nedeniyle tapu iptali ve tescil istenebilir.
2. Murisin gerçek iradesinin belirlenmesinde satış bedeli ile taşınmazın gerçek değeri arasındaki fark, alıcının ödeme gücü, murisin satış için makul bir nedeninin bulunup bulunmadığı ve yerel örf ve adetler birlikte değerlendirilmelidir.

**Sorgular:**

- *Olay anlatımı:* Dede ölmeden önce tarlasını torunlarından birine tapuda satış gibi gösterip devretti ama para alınmadı
- *Kavram:* muris muvazaası, tapu iptali ve tescil, mal kaçırma kastı
- *Madde atıflı:* 01.04.1974 tarihli 1/2 sayılı İçtihadı Birleştirme Kararı muris muvazaası
- *Halk dili (hukuki terim içermez):* Babam yaşarken evi damadına satmış gibi yaptı ama hiç para el değiştirmedi, amacı bizi mirastan mahrum bırakmaktı. Evi geri alabilir miyiz?

> İnceleme notu: 

### `miras_red` – mirasın hükmen reddinin tespiti

- **Yargıtay dairesi:** 14. Hukuk Dairesi, 7. Hukuk Dairesi
- **İlk derece mahkemesi:** Sulh Hukuk Mahkemesi, Asliye Hukuk Mahkemesi
- **Atıf yapılan hükümler:** 4721 sayılı Türk Medeni Kanunu m. 605
- **Birlikte görülebilen konular:** —

**Olay (dava dilekçesi) varyantları:**

1. Davacılar, murislerinin ölümünden sonra terekenin borca batık olduğunu öğrendiklerini ileri sürerek mirasın hükmen reddinin tespitini talep etmişlerdir.
2. Davacı, babasının {date} tarihinde vefat ettiğini, geride yalnızca banka borçlarının kaldığını, kendisine karşı mirasçılık sıfatıyla icra takibi başlatıldığını belirtmiştir.

**Savunma varyantları:**

1. Davalı alacaklı banka, davacının terekeye ait aracı kullanmak suretiyle terekeye el attığını, reddin geçersiz olduğunu savunmuştur.

**Gerekçe paragrafları:**

1. TMK m. 605 uyarınca yasal ve atanmış mirasçılar mirası reddedebilir; ölüm tarihinde mirasbırakanın ödemeden aczi açıkça belli veya resmen tespit edilmiş ise miras reddedilmiş sayılır. Terekenin borca batık olup olmadığının belirlenmesi için ölüm tarihi itibarıyla aktif ve pasif kalemleri ayrıntılı biçimde araştırılmalıdır.
2. Mirası ret süresi üç aydır; mirasçının mirasın açılmasından sonra terekeye el atması veya terekeye ilişkin olağan yönetim işleri dışında işlem yapması ret hakkını ortadan kaldırır.

**Sorgular:**

- *Olay anlatımı:* Ölen babanın borçları mal varlığından fazlaysa çocukları bu borçları ödemek zorunda mı?
- *Kavram:* mirasın hükmen reddi ve terekenin borca batıklığı
- *Madde atıflı:* TMK 605 mirasın reddi üç aylık süre
- *Halk dili (hukuki terim içermez):* Babam vefat etti, geriye sadece borçlar kaldı. Bankalar bizden para istiyor, bu yükü üstlenmemenin bir yolu var mı?

> İnceleme notu: 

## Tuzak eşleşmeleri (aynı kelimeler, farklı konu)

Aşağıdaki sorgular **hedef konu** ile ilgilidir; ancak kelimeleri **tuzak konudaki** kararlarda da (başka anlamda) geçer. Tuzak kararlar ilgisiz kabul edilir.

### Hedef: `kira_temerrut` – Tuzak: `ceza_tutukluluk`

Sorgular:

- tahliye talebinin reddine dair karar, kiracı süresinde ödeme yaptığını ileri sürüyor
- kiralananın tahliyesi talebi reddedildi, süre ve ödeme itirazı
- ödeme yapılmadığı için tahliye talebi, mahkemenin tahliyeye karar vermemesi

Tuzak kararlara eklenen paragraf(lar):

- Sanık müdafiinin duruşmada sözlü olarak tahliye talebinde bulunduğu, mahkemece tahliye talebinin reddine karar verildiği, bu karara karşı süresi içinde itiraz edildiği anlaşılmıştır.
- Sanığın tahliyesine ilişkin talebin reddine dair kararda, tutuklulukta geçen sürenin uzunluğu ve delillerin toplanmış olduğu yönündeki itirazların tartışılmadığı görülmüştür.

> İnceleme notu: 

### Hedef: `ceza_tutukluluk` – Tuzak: `kira_temerrut`

Sorgular:

- tahliye talebinin reddi ve tahliye kararına itiraz
- tutukluluk sırasında tahliye talebinin reddine itiraz ve süre
- tahliye talebinin reddi, tutuklu sanık

Tuzak kararlara eklenen paragraf(lar):

- İlk derece mahkemesince tahliye talebinin reddine karar verilmiş, karar davacı tarafından istinaf edilmiş ve davacı vekili tahliye kararına ilişkin itirazlarını tekrarlamıştır.

> İnceleme notu: 

### Hedef: `aile_bosanma` – Tuzak: `trafik_destek`

Sorgular:

- tarafların kusur oranının belirlenmesi, tam kusurlu tarafın maddi ve manevi tazminat ödemesi, eşler arasında
- ağır kusurlu tarafın ödeyeceği manevi tazminat miktarı, eşin kusuru
- kusur durumuna göre maddi ve manevi tazminat takdiri, evlilik

Tuzak kararlara eklenen paragraf(lar):

- Kusur bilirkişisi raporunda davalı sürücünün tam kusurlu, murisin ise kusursuz olduğu belirlenmiş, maddi ve manevi tazminat miktarları bu kusur oranına göre hesaplanmıştır.

> İnceleme notu: 

### Hedef: `trafik_bedensel` – Tuzak: `aile_bosanma`

Sorgular:

- kusur oranı belirlenirken tam kusurlu tarafın manevi tazminat sorumluluğu, kaza sonrası yaralanma
- tam kusurlu taraf manevi tazminat miktarı, yaralanma sonrası ağır etki
- kusur oranına göre manevi tazminat takdiri, kaza

Tuzak kararlara eklenen paragraf(lar):

- Tarafların kusur oranı belirlenirken davalının tam kusurlu olduğu kabul edilmiş, manevi tazminat miktarı bu kusur durumu ve yaşanan olayların davacı üzerindeki ağır etkisi gözetilerek takdir edilmiştir.

> İnceleme notu: 

### Hedef: `aile_nafaka` – Tuzak: `icra_haczedilmezlik`

Sorgular:

- nafaka miktarı belirlenirken borçlunun maaşı ve geliri, nafaka alacağı
- nafaka alacağı ve borçlunun maaşının dörtte biri, geçim
- maaşına göre nafaka ödemesi, eski eşin geliri

Tuzak kararlara eklenen paragraf(lar):

- Borçlunun maaşı üzerine konulan hacizlerde nafaka alacakları için yapılan haczin öncelikli olduğu, nafaka alacağı nedeniyle maaşın dörtte birini aşan kısmının da haczedilebileceği, borçlunun gelirinin nafaka miktarı dikkate alınarak paylaştırılması gerektiği belirtilmiştir.

> İnceleme notu: 

### Hedef: `is_kidem` – Tuzak: `kira_temerrut`

Sorgular:

- noterden gönderilen ihtarname ile sözleşmenin haklı nedenle feshi ve ödenmeyen alacaklar
- noter ihtarnamesi ile verilen süre içinde ödenmeyen alacaklar nedeniyle sözleşmenin feshi
- ödenmeyen alacaklar için ihtarname çekilmesi ve haklı nedenle fesih, işçi

Tuzak kararlara eklenen paragraf(lar):

- Kiraya veren tarafından noter aracılığıyla gönderilen ihtarname ile ödenmeyen alacaklar için süre verildiği, aksi halde sözleşmenin haklı nedenle feshedileceğinin bildirildiği anlaşılmıştır.

> İnceleme notu: 

