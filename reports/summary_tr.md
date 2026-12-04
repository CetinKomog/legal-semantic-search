# Türk Hukuk Metinlerinde Anlamsal Arama – Ara Özet

*CetinKomog – Matematik Mühendisliği. Tarih: 4 Kasım 2026 (güncelleme 2). Durum: prototip, yalnızca sentetik veri.*

> **Önemli:** Aşağıdaki bütün sonuçlar şablonlardan üretilmiş **sentetik (yapay)** kararlar üzerinde
> ölçülmüştür. Yöntemlerin kontrollü koşullarda nasıl davrandığını gösterir; gerçek Yargıtay kararlarında
> veya gerçek kullanıcılarda başarı kanıtı **değildir**.

## 1. Problem

Avukatlar emsal kararı çoğunlukla anahtar kelimeyle arar. Aynı hukuki mesele farklı kelimelerle
anlatıldığında ("kiracı kirayı ödemiyor" ↔ "temerrüt nedeniyle tahliye") kelime eşleşmesine dayalı arama
ilgili kararı kaçırır; tersine, aynı kelimeleri içeren ama başka bir meseleye ait kararları öne çıkarabilir.
Amaç: doğal dille yazılmış bir soruya anlamca en yakın kararları getiren, ölçülebilir bir arama motoru.

## 2. Yöntem (sade anlatım)

- **Embedding (vektör temsili):** Her metin parçası, çok dilli bir dil modeliyle (varsayılan
  `multilingual-e5-small`, 384 boyut) sabit uzunlukta bir vektöre çevrilir. Anlamca yakın metinlerin
  vektörleri birbirine yakın olur.
- **Kosinüs benzerliği = matris çarpımı:** Sorgu vektörleri satırlara dizilip uzunluğu 1'e
  normalize edilir (Q̂), belge parçaları da aynı şekilde (D̂). Tüm benzerlikler tek bir çarpımla bulunur:
  **S = Q̂ · D̂ᵀ**, yani S[i, j] = cos(qᵢ, dⱼ). Her sorgu için en büyük k değer seçilir (top-k).
  Hazır arama servisi kullanılmadı; dizin ve arama NumPy ile yazıldı, FAISS ile karşılaştırıldı
  (aynı sonuçlar; bu boyutta FAISS'e gerek yok).
- **Parçalama (chunking):** Kararlar uzun olduğu için ~100–200 kelimelik parçalara bölünür; belgenin skoru
  en iyi parçasının skorudur. Parçalamadan dense arama belirgin şekilde kötüleşiyor (0.62'ye karşı ~0.75).
- **BM25:** Klasik kelime tabanlı sıralama (terim sıklığı, nadir kelimelere yüksek ağırlık, belge
  uzunluğu düzeltmesi). Türkçe için küçük harf, aksan katlama ve ilk 5 harfe kırpma (kaba kök) kullanıldı.
- **Hibrit (RRF):** İki sıralama birleştirilir: RRF(d) = Σ 1/(60 + sıra(d)). Başlık sistem önceden
  sabitlendi: **BM25 + e5-small, ayarsız RRF (k = 60)**. Başka birleşimler yalnızca ek analizdir.
- **Değerlendirme:** Sorgular sabit olarak %30 dev / %70 test ayrıldı. Bütün ayarlar yalnızca dev'de
  seçildi, sonuç test'te bir kez ölçüldü. Ölçüt nDCG@10 (ilk 10 sonucun derecelendirilmiş kalitesi,
  0–1); %95 güven aralıkları bootstrap ile.

Mimari şema: `reports/figures/architecture.png` (üstte anlamsal arama, altta kelime tabanlı arama, sağda
RRF birleştirme ve değerlendirme).

## 3. Veri ve neden sentetik

336 sentetik karar (8 hukuk alanı, 24 hukuki mesele), uzunluk 300–3000 kelime. Belgeler bilerek
"dağınık" üretildi: ilgisiz paragraflar, tekrarlar, kalıp cümleler, farklı atıf biçimleri.
Sorgu grupları:

- **standart (none):** hukuki terimlerle yazılmış soru;
- **lexical_gap:** aynı mesele, halk diliyle, kararın hukuki terimleri kullanılmadan;
- **lexical_trap:** aynı kelimeler, farklı mesele (tuzak belgeler).

Neden sentetik: (1) doğru cevaplar önceden bilindiği için ölçüm yapılabiliyor; (2) gerçek karar verisinin
kullanım koşulları ve KVKK (kişisel veri) yükümlülükleri henüz netleşmedi. Gerçek veri bu aşamada
indirilmedi.

İki sorgu seti var: v1 (116 sorgu) ve v2 (158 sorgu). **v2, v1'in bütün sorgularını içerir**; yani
bağımsız bir doğrulama değil, daha büyük bir tekrardır.

## 4. Ana sonuçlar (v2 test, n = 110, nDCG@10 [%95 GA])

| sistem | tümü | standart (n=51) | lexical_gap (n=34) | lexical_trap (n=25) |
|---|---|---|---|---|
| **Hibrit BM25 + e5-small (RRF)** | **0.83** [0.78, 0.87] | 0.95 [0.90, 0.98] | **0.70** [0.59, 0.80] | 0.76 [0.64, 0.86] |
| BM25 | 0.79 [0.72, 0.85] | 0.96 [0.92, 0.99] | 0.55 [0.41, 0.69] | 0.73 [0.60, 0.86] |
| TF-IDF | 0.77 [0.71, 0.83] | 0.94 [0.90, 0.97] | 0.58 [0.45, 0.71] | 0.68 [0.56, 0.80] |
| e5-small (yalnız dense) | 0.76 [0.70, 0.81] | 0.90 [0.85, 0.94] | 0.60 [0.49, 0.72] | 0.67 [0.58, 0.77] |

v1 test (n = 81): hibrit 0.84 [0.78, 0.89], BM25 0.81 [0.73, 0.87]; lexical_gap'te 0.66'ya karşı 0.43.

Hibrit − BM25 (aynı sorgularda eşli fark, %95 GA): lexical_gap **+0.14 [+0.07, +0.23]** (v2),
+0.23 [+0.12, +0.35] (v1); standart −0.015 [−0.027, −0.003]; lexical_trap +0.02 [−0.04, +0.09].

Grafik: `reports/figures/ndcg_by_group_v2.png` (grup bazında nDCG@10 ve güven aralıkları).
Ayrıntılar: `reports/results_v2.md`, `reports/discussion.md`.

## 5. Sağlam bulgu

**Halk diliyle yazılmış sorgularda hibrit arama, BM25'ten tutarlı biçimde daha iyi.** Fark v1 ve v2'de
aynı yönde ve güven aralıkları sıfırı içermiyor. Farkın büyüklüğü belirsiz (+0.07 ile +0.35 arası).
v2 v1'i içerdiği için bu iki bağımsız sonuç değil, büyüyen bir sette tekrarlanan tek bir bulgudur.

## 6. Desteklenmeyen iddialar

- **Tuzak sorgular çözülmedi:** lexical_trap grubunda hiçbir yöntem BM25'ten güvenilir şekilde iyi değil.
- **Model sıralaması yok:** e5-small, e5-base ve Türkçe BERT'in güven aralıkları örtüşüyor; dev'de ve
  test'te sıralama değişiyor. "Büyük model" veya "Türkçe model daha iyi" denemez.
- **Standart sorgularda dense'in üstünlüğü yok:** Burada BM25 neredeyse tavanda. Bunun büyük ölçüde
  sentetik verinin bir yan etkisi olduğunu düşünüyoruz (aşağıya bakınız).

## 7. Hata analizi (v2 test, başlık hibrit)

Bir sorgu "başarısız" sayıldı: nDCG@10 < 0.5 ya da ilk doğru belge 3. sıradan aşağıda.
Halk dili sorgularının **9/34**'ü, tuzak sorguların **5/25**'i başarısız (`reports/error_analysis.md`).
Gözlenen örüntüler (14 başarısız sorgudan çıkarılmış **hipotezler**, kanıt değil):

- **Birleştirmenin seyreltmesi:** 14 başarısızlığın 8'inde yalnız dense arama ilk doğru belgeyi
  hibritten daha yukarıda buluyor; BM25 çok yanıldığında RRF doğru sonuçları aşağı itiyor.
- **"Merkez" belgeler:** BM25'te uzun anlatılı dolandırıcılık kararları ("para", "hesap" gibi gündelik
  kelimeler), dense'te haczedilmezlik kararları birçok sorguda yanlış sonuç olarak çıkıyor.
- **Kardeş meseleler:** Doğru alan bulunuyor ama yanlış mesele öne çıkıyor (kira tespiti ↔ kira
  temerrüdü, ayıplı mal ↔ cayma hakkı).
- **Miras dili:** "Annem vefat etti, kardeşime bıraktı" ile "tenkis, saklı pay" arasında ortak kelime yok.
- **Tek bir tuzak çifti:** Tuzak başarısızlıklarının 4/5'i nafaka ↔ maaş haczi çifti. Bu örtüşme
  kısmen gerçek hukuktan geliyor; bazı "tuzak" etiketleri bir avukat tarafından gözden geçirilmeli.

## 8. Ucuz iyileştirme denemeleri

Üç yöntem ailesi aynı protokolle denendi: her ailede tek varyant dev'de seçildi, test'te başlık sisteme
göre eşli fark ölçüldü. **Başlık sistem değiştirilmedi**; bunlar ayrı raporlanıyor
(`reports/improvements_v2.md`).

| deneme (dev'de seçilen) | tümü | lexical_gap | lexical_trap |
|---|---|---|---|
| Türkçe kök bulma (6 harfe kırpma; Snowball ve ek atma daha kötü) | −0.016 [−0.039, +0.007] | −0.023 [−0.089, +0.039] | −0.037 [−0.084, +0.008] |
| Sorgu genişletme (PRF: BM25 + dense) | **+0.032** [+0.015, +0.049] | +0.046 [+0.006, +0.086] | +0.042 [+0.000, +0.084] |
| Cross-encoder ile yeniden sıralama (ilk 20) | +0.001 [−0.014, +0.016] | +0.035 [−0.000, +0.071] | −0.042 [−0.080, −0.010] |

- **Kök bulma:** Kazanç yok; basit 5 harf kırpma kalıyor.
- **Sorgu genişletme (PRF):** İlk birkaç sonucun kelimeleriyle sorgu genişletiliyor. Güven aralığı
  sıfırı içermeyen tek aile. **Ancak bu kazanç büyük olasılıkla sentetik veriden şişiyor:** her mesele
  için ~14–19 benzer şablon belge olduğundan ilk sonuçlar neredeyse hep doğru kümeden geliyor ve
  onların kelimeleri tam olarak o şablonun kelimeleri. Gerçek veride ilk sonuçlar karışık olacağından
  PRF çok daha az yardım edebilir, hatta zarar verebilir. Ayrıca 19 varyant arasından 48 dev
  sorgusuyla seçildi. **İyileştirme değil, gerçek veride önceden tanımlanmış biçimde test edilecek
  bir aday.**
- **Cross-encoder:** Genel amaçlı (hukuk dışı) bir model; toplamda kazanç yok, tuzak sorgularda zarar,
  işlemcide sorgu başına ≈ 1,3 sn. Kullanılmadı.

## 9. Web arayüzü (prototip)

Yerel bir web arayüzü eklendi (FastAPI, yalnızca bu bilgisayarda `127.0.0.1` üzerinde çalışır):
arama kutusu; hibrit / dense / BM25 seçimi; her sonuçta kararın en ilgili parçası, sorgu
kelimeleri vurgulanmış olarak; daire türü, daire, ilk derece mahkemesi ve karar tarihi filtreleri;
sayfanın üstünde sürekli görünen **"SENTETİK VERİ"** uyarısı. Sorgu başına yanıt süresi ≈ 25–40 ms.
Kullanıcı çalışması henüz yapılmadı.

## 10. Tez iskeleti (`thesis/`)

- **Plan:** giriş, ilgili çalışmalar, yöntem, veri, deneyler, tartışma, sınırlılıklar, sonuç ve gelecek
  çalışma (`thesis/00_plan.md`).
- **İlk taslaklar:** Yöntem (`03_yontem.md`) ve Deneyler (`05_deneyler.md`). Taslaklardaki her sayı bir
  rapor dosyasından alındı ve kaynak dosyası yanında yazılı. Eksik yerler "YER TUTUCU" olarak işaretli.
- **Kaynakça:** 30 kaynak (`thesis/references.md`); hepsi bu çalışmada açılıp okundu, hafızadan künye
  yazılmadı.
  - **Tam metni okunan:** 4 kaynak (BM25, RRF, nDCG, ilgililik modelleri).
  - **Yalnızca özet sayfası okunan:** 21 kaynak; tez metninde kullanılmadan önce tam metin okunmalı.
  - **Diğer:** 4 model kartı ve 1 veri deposu sayfası.
  - **Doğrulanamayan künyeler** ayrı bir listede işaretli.
  - **Türkçe çalışmalar da var:** Yargıtay kararlarında sonuç tahmini ve emsal arama (BERTurk-Legal)
    çalışmaları ve ODTÜ yüksek lisans tezleri.

## 11. Bağımsız değerlendirme altyapısı

Döngüsellik sorununu çözmek için, bir avukatın bağımsız yazacağı sorgularla ölçüm yapacak araçlar
hazırlandı.

- **Körleştirilmiş değerlendirme formu:** Beş sabit sistemin her sorgu için ilk 10 sonucu birleştirilir.
  Sonuçları hangi sistemin bulduğu gizlenir ve satırlar karıştırılır. Avukat her satıra 0 / 1 / 2 puan
  verir (Excel veya Word). Sistemleri ele veren anahtar dosya avukata gönderilmez.
- **Puanlama:** Doldurulmuş form okunur. nDCG@10, Recall@10 ve MRR %95 güven aralıklarıyla
  hesaplanır; sistem farkları eşli olarak verilir.
- **Önceden kayıt** (`docs/preregistration.md`): Hipotezler, testler, ölçütler, en az sorgu sayısı ve
  karar kuralları veri görülmeden yazıldı. Karar kuralı üç sonuçludur: destekleniyor / çürütüldü /
  belirsiz.
  - **H1 (ana hipotez):** Halk dili sorgularında hibrit, BM25'ten iyidir.
  - **H2:** Sorgu genişletme kazanç sağlar.
  - **H3:** RRF birleştirmesi, yoğun aramanın bulduğu doğru sonuçları aşağı iter. Bunu sınamak için
    yoğun aramaya iki kat ağırlık veren bir birleşim, hiçbir veriye bakılmadan sabitlendi.
  - **H4:** Hata sonuçlarında sürekli öne çıkan "merkez belgeler" sentetik şablonların ürünüdür.
- **Açıkça belirtilen tanım değişikliği (H4):** "Merkez belge" için ilk tanımım (birçok sorguda yanlış
  sonuç olarak çıkan tek tek belgeler) sentetik veride hiç belge yakalamadı. Hata analizindeki etki tek
  belgelerde değil, konu kümelerindeydi. Bu yüzden tanımı, **herhangi bir gerçek veri görülmeden**, bir
  yoğunlaşma oranıyla değiştirdim: yanlış sonuçların ne kadarını derlemin en sık yanlış çıkan %5'lik
  belgeleri dolduruyor. Değişiklik, kayıt sabitlenmeden önce yapıldı. Önceden kayıt belgesine ise
  sabitlemeden sonra, tarihli bir ek (Amendment A1) olarak açıkça yazıldı; ilerleme kaydında da yer alıyor.
- **Doğrulama:** 14 sentetik sorguyla uçtan uca denendi. Sabit sistemler kayıtlı deney sıralamalarını
  14/14 sorguda aynen verdi; Excel ve Word formları aynı sonucu verdi. Bu denemenin sayıları sonuç olarak
  kullanılmadı.

## 12. Sonuç tahmini

**Yalnızca tasarım notu var; hiçbir model eğitilmedi** (`thesis/outcome_prediction_design.md`).

- **Neden eğitilmedi:** Sentetik kararlardaki sonuçlar (onama, bozma, …) rastgele atanmıştır. Bunlarla
  eğitilen bir model hiçbir şey öğrenmez; ölçülen skor da yanıltıcı olur.
- **Notun içeriği:**
  - görev tanımları;
  - gerekli etiketli veri;
  - sızıntı riskleri: hüküm ve gerekçe sonucu ele verir, aynı dosyanın birden çok kararı olabilir,
    zaman sızıntısı;
  - seçim yanlılığı: yalnızca temyiz edilen ve yayımlanan kararlar görülür;
  - değerlendirme planı.
- **Önerilen ilk adım:** Kesin bir tahmin vermek değil, benzer emsallerin sonuç dağılımını
  belirsizliğiyle birlikte göstermek.

## 13. Gerçek veri planı

Gerçek veri için yalnızca araştırma yapıldı; **hiçbir karar indirilmedi**
(`docs/real_data_plan.md`).

- Aday kaynaklar ve yasal çerçeve incelendi: FSEK m. 31 ve KVKK maddeleri resmi metinlerinden aktarıldı.
- Kaynak sitelerin **kullanım koşulları hâlâ doğrulanmadı**; sitelerin çoğunda telif satırından başka
  bir koşul metni görünmüyor.
- Küçük bir örneklem planı hazır. Uygulanması onaya bağlı.

## 14. Sentetik verinin sınırları

- **Kelime sızıntısı:** Sorgular ve belgeler aynı şablonlardan geliyor ve kelime paylaşıyor. Bu durum
  BM25'i şişiriyor.
- **Döngüsellik:** Halk dili sorguları, belgeleri yazan aynı kaynak (üretici) tarafından yazıldı. Bu
  nedenle "bağımsız bir kullanıcının sorusu" sayılmaz. v2'de bu sorguların %71'i, cevap belgelerine
  özgü en az bir olgu kelimesi içeriyor (ör. "bisiklet", "emekli"; `reports/circularity_v2.md`).
  Hibrit kazancı bağımsız yazılmış sorgularda farklı çıkabilir.
- **Düşük çeşitlilik ve yapay ilgililik:** 24 mesele ve az sayıda şablon var. "İlgili" etiketi bir
  avukatın yargısı değil, üretimden geliyor.
- **Küçük ve bağımlı sorgu setleri:** Güven aralıkları gerçekte olduğundan dar görünebilir.
- **Sonuç tahmini yapılmadı:** Sentetik karar sonuçları rastgele; bu modül ileri çalışma olarak kaldı.

## 15. Sonraki adımlar

1. **Avukat sorguları (sürüyor):** Bir avukat, kararlara ve kataloğa bakmadan 10–20 anonim senaryo
   sorgusu yazıyor (rehber ve katalog Word olarak hazır). Ardından körleştirilmiş form doldurulup önceden
   kayıtlı kurallarla puanlanacak. Bu ilk ölçüm hâlâ sentetik kararlar üzerinde olacak.
2. **Danışman kararları:**
   - Tez için gerçek veri zorunlu mu, yoksa sentetik veri ve bağımsız sorgular yeterli mi?
   - Etik kurul onayı veya veri kullanım izni gerekiyor mu?
   - Tezin biçimi ve teslim tarihi ne?
3. **Gerçek örneklem:** Kullanım koşulları ve KVKK anonimleştirmesi netleşip **onay verildikten sonra**
   küçük bir örneklem alınacak. Sentetik sonuçlardan ayrı raporlanacak.
4. **Tez planı (öneri):**
   - (a) Gerçek örnekte aynı protokolle tekrar.
   - (b) Bölüm farkında parçalama.
   - (c) Türk hukuk metinleriyle alan uyarlaması.
   - (d) Avukat kullanıcı çalışması.
   - (e) Sonuç tahmini; yalnızca gerçek veriyle ve ayrı bir araştırma sorusu olarak.
