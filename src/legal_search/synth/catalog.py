"""Catalog of legal domains and issues used by the synthetic generator.

Each Issue is a latent "legal question". Documents are generated around one primary
issue (plus optional secondary issues); queries are labeled by issue, which is how
ground-truth relevance is defined.

Content notes / assumptions:
  * Text is Turkish because the target system indexes Turkish legal text.
  * Statute references are chosen to be plausible and are believed to be correct at
    article level, but the catalog is NOT legal advice and was not reviewed by a
    lawyer. Chamber assignments (which Yargıtay chamber hears what) are simplified.
  * Names are always initials (A.Y.), matching anonymized published decisions.

Template slots ({city}, {amount}, ...) are filled by the generator; [[LAW ART]] markers
are rendered by laws.render_citations.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Issue:
    """One legal issue with all text material needed to write documents and queries."""

    issue_id: str
    domain: str
    title_en: str
    subject: str  # completes "Dava, ... istemine ilişkindir." / "SUÇ : ..."
    chambers: tuple[str, ...]
    first_instance: tuple[str, ...]
    facts: tuple[str, ...]
    defenses: tuple[str, ...]
    reasoning: tuple[str, ...]
    queries: dict[str, tuple[str, ...]]  # query_type -> templates
    key_terms: tuple[str, ...]  # legal vocabulary; lay_paraphrase queries must avoid all of them
    co_issues: tuple[str, ...] = field(default_factory=tuple)
    crime: str = ""  # criminal issues only: offence shown in the "SUÇ" header line


DOMAINS: dict[str, str] = {
    "is": "Labor law",
    "kira": "Tenancy law",
    "aile": "Family law",
    "trafik": "Traffic accident compensation",
    "tuketici": "Consumer law",
    "icra": "Enforcement and bankruptcy",
    "ceza": "Criminal law",
    "miras": "Inheritance law",
}

CRIMINAL_DOMAINS = {"ceza"}

ISSUES: tuple[Issue, ...] = (
    # ------------------------------------------------------------------ LABOR
    Issue(
        issue_id="is_kidem",
        domain="is",
        title_en="Severance and notice pay after unjustified termination",
        subject="kıdem ve ihbar tazminatı alacaklarının tahsili",
        chambers=("9. Hukuk Dairesi", "22. Hukuk Dairesi"),
        first_instance=("{city} {n}. İş Mahkemesi",),
        facts=(
            "Davacı vekili dava dilekçesinde; müvekkilinin davalıya ait işyerinde {start_date} tarihinden {end_date} tarihine kadar {job} olarak çalıştığını, iş sözleşmesinin işverence haklı bir neden gösterilmeksizin feshedildiğini, kıdem ve ihbar tazminatlarının ödenmediğini ileri sürerek {amount} TL kıdem tazminatı ile ihbar tazminatının faiziyle birlikte davalıdan tahsilini talep etmiştir.",
            "Davacı, yaklaşık {years} yıl boyunca davalı şirkette {job} olarak görev yaptığını, son aylık brüt ücretinin {wage} TL olduğunu, {end_date} tarihinde sözlü olarak işten çıkarıldığını, SGK'ya bildirilen çıkış kodunun gerçeğe aykırı olduğunu belirterek kıdem tazminatı alacağının hüküm altına alınmasını istemiştir.",
            "Davacı vekili, müvekkilinin ücretlerinin son {months} aydır düzenli ödenmediğini, bu nedenle müvekkilinin noter ihtarnamesiyle iş sözleşmesini haklı nedenle feshettiğini, buna rağmen kıdem tazminatının ödenmediğini ileri sürmüştür.",
        ),
        defenses=(
            "Davalı vekili, davacının işyerine mazeretsiz olarak art arda {n} gün devam etmediğini, iş sözleşmesinin [[IK 25/II]] uyarınca haklı nedenle feshedildiğini, bu nedenle kıdem ve ihbar tazminatına hak kazanılmadığını savunarak davanın reddini istemiştir.",
            "Davalı, davacının kendi isteğiyle istifa ettiğini, el yazısı istifa dilekçesinin dosyaya sunulduğunu, tazminat taleplerinin yersiz olduğunu savunmuştur.",
        ),
        reasoning=(
            "Kıdem tazminatına hak kazanılabilmesi için işçinin en az bir yıl çalışmış olması ve iş sözleşmesinin [[IK1475 14]] kapsamında sayılan hallerden biriyle sona ermesi gerekir. İş sözleşmesini fesheden taraf, feshin haklı nedene dayandığını ispatla yükümlüdür. Somut olayda davalı işveren, devamsızlık olgusunu usulüne uygun düzenlenmiş tutanak ve tanık beyanlarıyla ispatlayamamıştır.",
            "Dosya kapsamındaki tanık anlatımlarına göre davacının işyerine gelmemesinin ücretlerinin düzenli ödenmemesinden kaynaklandığı anlaşılmaktadır. Bu durumda işçinin [[IK 24]] uyarınca haklı nedenle fesih hakkını kullandığının kabulü gerekir ve davacı kıdem tazminatına hak kazanır; ancak haklı nedenle kendisi fesheden işçi ihbar tazminatı isteyemez.",
            "İstifa dilekçesinin işveren baskısı altında alındığı yönündeki iddia tanık beyanlarıyla doğrulanmış olup iradenin serbestçe oluşmadığı anlaşıldığından fesih işverence yapılmış sayılmalı, kıdem ve ihbar tazminatı talepleri kabul edilmelidir.",
        ),
        queries={
            "fact_narrative": (
                "İşveren devamsızlık iddiasıyla iş sözleşmesini feshetti ama devamsızlığı tutanakla ispatlayamadı; işçi kıdem ve ihbar tazminatı alabilir mi?",
                "Ücretleri aylardır ödenmediği için iş sözleşmesini fesheden işçinin kıdem tazminatı hakkı",
            ),
            "concept": ("haksız fesih nedeniyle kıdem ve ihbar tazminatı, feshin ispat yükü",),
            "citation": ("1475 sayılı Kanun 14. madde kıdem tazminatı, 4857 sayılı İş Kanunu 25/II devamsızlık",),
            "lay_paraphrase": (
                "Patronum maaşımı aylardır geç yatırıyordu, ben de işi bıraktım. Yıllarca çalıştığım için bana para ödemek zorunda mı?",
                "On yıl çalıştığım fabrikadan bir gün sebep göstermeden kapıya koydular, hangi paraları alabilirim?",
            ),
        },
        key_terms=("kıdem", "ihbar", "tazminat", "fesih", "feshet", "feshed", "iş sözleşmesi", "1475", "devamsızlık"),
        co_issues=("is_fazlamesai",),
    ),
    Issue(
        issue_id="is_iseiade",
        domain="is",
        title_en="Reinstatement after invalid termination",
        subject="feshin geçersizliğinin tespiti ile işe iade",
        chambers=("9. Hukuk Dairesi", "22. Hukuk Dairesi"),
        first_instance=("{city} {n}. İş Mahkemesi",),
        facts=(
            "Davacı vekili, müvekkilinin {years} yıldır davalı işyerinde çalıştığını, işyerinde otuzdan fazla işçi bulunduğunu, iş sözleşmesinin performans düşüklüğü gerekçesiyle feshedildiğini ancak fesih bildiriminde somut bir neden gösterilmediğini ileri sürerek feshin geçersizliğine ve işe iadeye karar verilmesini talep etmiştir.",
            "Davacı, ekonomik kriz gerekçesiyle yapılan işten çıkarmalar kapsamında sözleşmesinin sona erdirildiğini, ancak kendisinden kısa süre sonra aynı pozisyona yeni işçi alındığını belirterek feshin geçersizliğinin tespitini ve işe iadesini istemiştir.",
        ),
        defenses=(
            "Davalı vekili, feshin yeniden yapılanmaya ilişkin işletmesel karar sonucu geçerli nedene dayandığını, feshin son çare olması ilkesine uyulduğunu savunmuştur.",
            "Davalı, davacının performans değerlendirmelerinde art arda düşük puan aldığını, kendisine yazılı uyarı verildiğini savunmuştur.",
        ),
        reasoning=(
            "[[IK 18]] uyarınca otuz veya daha fazla işçi çalıştıran işyerlerinde en az altı aylık kıdemi olan işçinin belirsiz süreli iş sözleşmesini fesheden işveren, işçinin yeterliliğinden veya davranışlarından ya da işletmenin, işyerinin veya işin gereklerinden kaynaklanan geçerli bir sebebe dayanmak zorundadır. Feshin geçerli nedene dayandığını ispat yükü işverendedir.",
            "İşletmesel kararın tutarlı biçimde uygulanıp uygulanmadığı ve feshin kaçınılmaz olup olmadığı yargısal denetime tabidir. Fesihten sonra aynı unvanla yeni işçi alındığı tespit edildiğine göre işletmesel kararın tutarlı uygulanmadığı kabul edilmeli, [[IK 21]] uyarınca davacının işe iadesine, boşta geçen süre ücreti ile işe başlatmama tazminatının belirlenmesine karar verilmelidir.",
        ),
        queries={
            "fact_narrative": ("Ekonomik kriz denilerek işten çıkarılan işçinin yerine kısa süre sonra yeni işçi alınması feshi geçersiz kılar mı?",),
            "concept": ("işe iade davası, geçerli fesih nedeni ve işverenin ispat yükü",),
            "citation": ("4857 sayılı İş Kanunu 18, 20 ve 21. maddeleri işe iade",),
            "lay_paraphrase": ("Şirket küçülme var diyerek beni çıkardı ama bir ay sonra yerime başkasını aldı. Eski görevime geri dönmem mümkün mü?",),
        },
        key_terms=("işe iade", "geçerli", "fesih", "feshin", "iş güvencesi", "işletmesel", "18."),
    ),
    Issue(
        issue_id="is_fazlamesai",
        domain="is",
        title_en="Overtime pay claims and proof",
        subject="fazla çalışma, hafta tatili ve genel tatil ücreti alacaklarının tahsili",
        chambers=("9. Hukuk Dairesi",),
        first_instance=("{city} {n}. İş Mahkemesi",),
        facts=(
            "Davacı, haftanın altı günü sabah {h1} ile akşam {h2} saatleri arasında çalıştığını, hafta tatili ve ulusal bayram günlerinde de çalıştırıldığını, fazla çalışma ücretlerinin ödenmediğini ileri sürerek fazla mesai, hafta tatili ve genel tatil ücreti alacaklarının tahsilini istemiştir.",
            "Davacı vekili, müvekkilinin {job} olarak vardiyalı sistemde çalıştığını, vardiya değişimlerinde düzenli olarak fazla çalışma yaptığını, bu çalışmaların bordrolara yansıtılmadığını ileri sürmüştür.",
        ),
        defenses=(
            "Davalı, fazla çalışma yapıldığı takdirde karşılığının bordrolara yansıtılarak ödendiğini, davacının ihtirazi kayıt koymadan imzaladığı bordroların bulunduğunu savunmuştur.",
        ),
        reasoning=(
            "Fazla çalışma yapıldığını ispat yükü işçidedir. İşçinin imzasını taşıyan ve fazla çalışma tahakkuku içeren bordrolar yönünden, ihtirazi kayıt bulunmadıkça bordro dışı fazla çalışmanın yazılı delille ispatı gerekir. Tahakkuk bulunmayan dönemler için tanık beyanıyla ispat mümkündür; ancak işverenle husumetli tanıkların beyanları başka delillerle desteklenmelidir.",
            "[[IK 41]] uyarınca haftalık kırk beş saati aşan çalışmalar fazla çalışmadır. Bilirkişi raporunda tanık anlatımlarına göre haftalık çalışma süresi belirlenmiş, ancak tanık beyanına dayalı hesaplamalarda yapılması gereken hakkaniyet indirimi uygulanmamıştır.",
        ),
        queries={
            "fact_narrative": ("Bordrolarda fazla mesai görünmeyen dönemler için işçi tanıkla fazla çalışma yaptığını ispat edebilir mi?",),
            "concept": ("fazla çalışma ücreti alacağının ispatı, tanık beyanı ve imzalı bordro",),
            "citation": ("4857 sayılı İş Kanunu 41. madde fazla çalışma haftalık 45 saat",),
            "lay_paraphrase": ("Her gün akşam dokuza kadar çalıştırıldım, cumartesileri de gittim ama ekstra saatlerin parasını hiç vermediler.",),
        },
        key_terms=("fazla çalışma", "fazla mesai", "bordro", "41", "hafta tatili", "ücret alacağı"),
        co_issues=("is_kidem",),
    ),
    # ---------------------------------------------------------------- TENANCY
    Issue(
        issue_id="kira_temerrut",
        domain="kira",
        title_en="Eviction for non-payment of rent (default)",
        subject="kiracının temerrüdü nedeniyle kiralananın tahliyesi",
        chambers=("3. Hukuk Dairesi", "6. Hukuk Dairesi"),
        first_instance=("{city} {n}. Sulh Hukuk Mahkemesi",),
        facts=(
            "Davacı kiraya veren, davalı kiracının {months} aylık kira bedelini ödemediğini, kendisine noter aracılığıyla otuz günlük süre verilerek temerrüt ihtarı gönderildiğini, verilen süre içinde de ödeme yapılmadığını ileri sürerek kiralananın tahliyesini talep etmiştir.",
            "Davacı, aynı kira yılı içinde iki ayrı ayın kira bedelinin geç ödenmesi nedeniyle davalıya iki haklı ihtar çekildiğini belirterek kira sözleşmesinin sona erdiğinin tespiti ile taşınmazın tahliyesini istemiştir.",
        ),
        defenses=(
            "Davalı kiracı, kira bedellerini elden ödediğini, ihtarnamenin usulüne uygun tebliğ edilmediğini savunmuştur.",
            "Davalı, kira bedelinin bir kısmını süresi içinde banka hesabına yatırdığını, kalan kısmın ise kiralanandaki tadilat masraflarına mahsup edildiğini savunmuştur.",
        ),
        reasoning=(
            "[[TBK 315]] uyarınca kiracı, kiralananın tesliminden sonra muaccel olan kira bedelini ödemezse kiraya veren yazılı olarak bir süre verip bu süre içinde de ödenmezse sözleşmeyi feshedeceğini bildirebilir; bu süre konut ve çatılı işyeri kiralarında en az otuz gündür. Kira bedelinin ödendiğinin ispatı kiracıya aittir ve yazılı belge ile yapılmalıdır.",
            "[[TBK 352/2]] uyarınca kiracı, bir kira yılı içinde kira bedelini ödemediği için kendisine yazılı olarak iki haklı ihtarda bulunulmasına sebep olmuşsa kiraya veren, kira süresinin ve bu sürenin bitiminden itibaren bir ay içinde dava açmak suretiyle kira sözleşmesini sona erdirebilir.",
        ),
        queries={
            "fact_narrative": ("Kiracı ihtarnamede verilen otuz günlük sürede birikmiş kira borcunu ödemedi, tahliye kararı verilebilir mi?",),
            "concept": ("kira bedelinin ödenmemesi, temerrüt nedeniyle tahliye ve iki haklı ihtar",),
            "citation": ("TBK 315 temerrüt ihtarı, TBK 352/2 iki haklı ihtar",),
            "lay_paraphrase": ("Evimde oturan kişi aylardır parasını yatırmıyor, notere mektup da çektim. Onu evden çıkarabilir miyim?",),
        },
        key_terms=("kira", "tahliye", "temerrüt", "ihtar", "315", "352"),
    ),
    Issue(
        issue_id="kira_ihtiyac",
        domain="kira",
        title_en="Eviction for the landlord's own housing need",
        subject="ihtiyaç nedeniyle kiralananın tahliyesi",
        chambers=("3. Hukuk Dairesi", "6. Hukuk Dairesi"),
        first_instance=("{city} {n}. Sulh Hukuk Mahkemesi",),
        facts=(
            "Davacı, kiraya verdiği konuta kendisi ve eşinin emeklilik sonrasında oturmak üzere ihtiyaç duyduğunu, halen kirada oturduğunu ileri sürerek [[TBK 350]] uyarınca kiralananın ihtiyaç nedeniyle tahliyesini istemiştir.",
            "Davacı, oğlunun evlenecek olması nedeniyle {city} ilindeki taşınmaza konut ihtiyacı bulunduğunu belirterek kiralananın tahliyesine karar verilmesini talep etmiştir.",
        ),
        defenses=(
            "Davalı, ihtiyacın gerçek, samimi ve zorunlu olmadığını, davacının aynı ilçede başka konutları bulunduğunu savunmuştur.",
        ),
        reasoning=(
            "İhtiyaç nedeniyle açılan tahliye davalarında ihtiyacın gerçek, samimi ve zorunlu olması gerekir. Kiraya verenin aynı yerde ihtiyacını karşılayabilecek başka boş konutunun bulunması halinde ihtiyacın samimi olmadığı kabul edilir. Mahkemece tanık beyanları ve gerekirse keşif yoluyla ihtiyacın dava tarihinde mevcut olup olmadığı ve devam edip etmediği araştırılmalıdır.",
            "Kiralananı ihtiyaç sebebiyle boşaltan kiraya veren, [[TBK 355]] uyarınca haklı sebep olmaksızın kiralananı üç yıl geçmedikçe eski kiracısından başkasına kiralayamaz; bu düzenleme ihtiyaç iddiasının samimiyetinin değerlendirilmesinde de göz önünde tutulmalıdır.",
        ),
        queries={
            "fact_narrative": ("Ev sahibi emekli olunca kendisi oturmak istediğini söyleyerek tahliye davası açtı ama aynı ilçede boş başka dairesi var",),
            "concept": ("konut ihtiyacı nedeniyle tahliye, ihtiyacın gerçek samimi ve zorunlu olması",),
            "citation": ("TBK 350 ihtiyaç sebebiyle tahliye, TBK 355",),
            "lay_paraphrase": ("Ev sahibim oğlu evlenecek diye evden çıkmamı istiyor ama başka evleri de var, buna zorlanabilir miyim?",),
        },
        key_terms=("tahliye", "ihtiyaç", "kira", "350", "kiraya veren"),
    ),
    Issue(
        issue_id="kira_tespit",
        domain="kira",
        title_en="Judicial determination of rent",
        subject="kira bedelinin tespiti",
        chambers=("3. Hukuk Dairesi",),
        first_instance=("{city} {n}. Sulh Hukuk Mahkemesi",),
        facts=(
            "Davacı kiraya veren, kira sözleşmesinin {years} yılı aşkın süredir devam ettiğini, kira bedelinin emsallerinin çok altında kaldığını ileri sürerek yeni kira döneminde kira bedelinin aylık {amount} TL olarak tespitini istemiştir.",
        ),
        defenses=(
            "Davalı, kira bedelinin her yıl TÜFE oranında artırıldığını, emsal kira bedellerinin abartılı gösterildiğini savunmuştur.",
        ),
        reasoning=(
            "[[TBK 344]] uyarınca beş yıldan uzun süreli veya beş yıldan sonra yenilenen kira sözleşmelerinde yeni kira yılında kira bedeli, hâkim tarafından tüketici fiyat endeksindeki on iki aylık ortalamalara göre değişim oranı, kiralananın durumu ve emsal kira bedelleri göz önüne alınarak hakkaniyete uygun biçimde belirlenir.",
            "Bilirkişi raporunda emsal olarak gösterilen taşınmazların kiralananla konum, yüzölçümü ve nitelik bakımından karşılaştırılabilir olması gerekir. Emsallerin kira sözleşmeleri dosyaya celbedilmeden ve mahallinde keşif yapılmadan rapora dayanılarak hüküm kurulması doğru değildir.",
        ),
        queries={
            "fact_narrative": ("Beş yılı aşan kira ilişkisinde ev sahibi emsal kiralar yüksek diye yeni kira bedelinin mahkemece belirlenmesini istiyor",),
            "concept": ("kira bedelinin tespiti davası, emsal kira bedelleri ve hakkaniyet",),
            "citation": ("TBK 344 kira tespiti beş yıl",),
            "lay_paraphrase": ("Yedi yıldır aynı dairede oturuyorum, ev sahibi aylık ödememi mahkeme kararıyla iki katına çıkarmak istiyor.",),
        },
        key_terms=("kira", "tespit", "emsal", "344", "hakkaniyet"),
    ),
    # ----------------------------------------------------------------- FAMILY
    Issue(
        issue_id="aile_bosanma",
        domain="aile",
        title_en="Divorce for irretrievable breakdown; fault and compensation",
        subject="evlilik birliğinin temelinden sarsılması nedeniyle boşanma ile maddi ve manevi tazminat",
        chambers=("2. Hukuk Dairesi",),
        first_instance=("{city} {n}. Aile Mahkemesi",),
        facts=(
            "Davacı kadın, davalı kocanın kendisine fiziksel ve sözlü şiddet uyguladığını, ailesine hakaret ettiğini, evlilik birliğinin temelinden sarsıldığını ileri sürerek boşanmalarına, maddi ve manevi tazminata hükmedilmesini talep etmiştir.",
            "Davacı koca, davalı kadının ortak konutu terk ederek ailesinin yanına gittiğini, eve dönmesi için yapılan girişimlerin sonuçsuz kaldığını belirterek [[TMK 166/1]] uyarınca boşanmaya karar verilmesini istemiştir.",
        ),
        defenses=(
            "Davalı, boşanmaya neden olan olaylarda davacının da ağır kusurlu olduğunu, eşine güven vermeyen davranışlarının bulunduğunu savunmuş ve karşı dava açmıştır.",
        ),
        reasoning=(
            "Toplanan delillere göre davalı kocanın eşine fiziksel şiddet uyguladığı ve hakaret ettiği, davacı kadının ise eşine güven vermeyen davranışlarda bulunduğu anlaşılmaktadır. Bu durumda boşanmaya neden olan olaylarda davalı kocanın ağır kusurlu, davacı kadının ise az kusurlu olduğunun kabulü gerekir.",
            "[[TMK 174]] uyarınca mevcut veya beklenen menfaatleri boşanma yüzünden zedelenen kusursuz veya daha az kusurlu taraf, kusurlu taraftan uygun bir maddi tazminat isteyebilir; boşanmaya sebep olan olaylar yüzünden kişilik hakkı saldırıya uğrayan taraf manevi tazminat talep edebilir. Tazminat miktarı tarafların kusur durumu karşılaştırılarak hakkaniyete uygun belirlenmelidir.",
        ),
        queries={
            "fact_narrative": ("Eşine şiddet uygulayan koca ağır kusurlu sayılır mı, kadın maddi ve manevi tazminat alabilir mi?",),
            "concept": ("evlilik birliğinin temelinden sarsılması nedeniyle boşanmada kusur belirlemesi",),
            "citation": ("TMK 166/1 boşanma, TMK 174 maddi ve manevi tazminat",),
            "lay_paraphrase": ("Kocam bana el kaldırıyor ve ailemi aşağılıyor. Ayrılmak istiyorum, ayrıca yaşadıklarım için para da isteyebilir miyim?",),
        },
        key_terms=("boşanma", "kusur", "tazminat", "evlilik birliği", "166", "174"),
        co_issues=("aile_nafaka", "aile_velayet"),
    ),
    Issue(
        issue_id="aile_nafaka",
        domain="aile",
        title_en="Post-divorce maintenance (poverty alimony) and its increase",
        subject="yoksulluk nafakası ve nafakanın artırılması",
        chambers=("2. Hukuk Dairesi", "3. Hukuk Dairesi"),
        first_instance=("{city} {n}. Aile Mahkemesi",),
        facts=(
            "Davacı kadın, boşanma ile birlikte yoksulluğa düşeceğini, herhangi bir gelirinin bulunmadığını belirterek aylık {amount} TL yoksulluk nafakasına hükmedilmesini istemiştir.",
            "Davacı, boşanma kararıyla hükmedilen nafakanın aradan geçen {years} yıllık sürede enflasyon karşısında yetersiz kaldığını ileri sürerek nafakanın artırılmasını talep etmiştir.",
        ),
        defenses=(
            "Davalı, davacının düzenli gelir elde ettiğini, sigortalı olarak çalıştığını, nafaka koşullarının oluşmadığını savunmuştur.",
        ),
        reasoning=(
            "[[TMK 175]] uyarınca boşanma yüzünden yoksulluğa düşecek taraf, kusuru daha ağır olmamak koşuluyla geçimi için diğer taraftan mali gücü oranında süresiz olarak nafaka isteyebilir. Nafakanın belirlenmesinde tarafların sosyal ve ekonomik durumları ayrıntılı biçimde araştırılmalıdır.",
            "Nafakanın artırılması davalarında, son nafaka hükmünden sonraki süreçte tarafların mali durumlarındaki değişiklik ve TÜFE oranı dikkate alınarak hakkaniyete uygun bir artış yapılmalıdır.",
        ),
        queries={
            "fact_narrative": ("Boşandıktan sonra hiçbir geliri olmayan kadın eski eşinden süresiz nafaka isteyebilir mi?",),
            "concept": ("yoksulluk nafakasının koşulları ve nafakanın artırılması",),
            "citation": ("TMK 175 yoksulluk nafakası",),
            "lay_paraphrase": ("Eşimden ayrılınca hiç param kalmayacak, çalışmıyorum. Eski eşim bana her ay geçimim için ödeme yapmak zorunda mı?",),
        },
        key_terms=("nafaka", "yoksulluk", "175", "boşanma"),
        co_issues=("aile_bosanma",),
    ),
    Issue(
        issue_id="aile_velayet",
        domain="aile",
        title_en="Change of custody; best interests of the child",
        subject="velayetin değiştirilmesi",
        chambers=("2. Hukuk Dairesi",),
        first_instance=("{city} {n}. Aile Mahkemesi",),
        facts=(
            "Davacı baba, boşanma kararıyla velayeti anneye verilen müşterek çocuğun annesi tarafından ihmal edildiğini, çocuğun okul devamsızlığının arttığını ileri sürerek velayetin kendisine verilmesini talep etmiştir.",
        ),
        defenses=(
            "Davalı anne, çocuğun bakım ve eğitimiyle bizzat ilgilendiğini, davanın kötü niyetle açıldığını savunmuştur.",
        ),
        reasoning=(
            "Velayet düzenlemesinde esas olan çocuğun üstün yararıdır. [[TMK 183]] uyarınca durumun değişmesi halinde hâkim, velayetin değiştirilmesine karar verebilir. Mahkemece uzman pedagog veya sosyal çalışmacı aracılığıyla sosyal inceleme raporu alınmalı, idrak çağındaki çocuğun görüşü dinlenmelidir.",
            "Velayeti kendisine verilmeyen ebeveyn ile çocuk arasında, çocuğun yaşı ve ihtiyaçları gözetilerek kişisel ilişki tesis edilmelidir.",
        ),
        queries={
            "fact_narrative": ("Boşandıktan sonra çocuğu ihmal eden annenin elinden velayet alınıp babaya verilebilir mi?",),
            "concept": ("velayetin değiştirilmesi, çocuğun üstün yararı ve sosyal inceleme raporu",),
            "citation": ("TMK 183 velayetin değiştirilmesi",),
            "lay_paraphrase": ("Ayrıldığım eşim oğlumuzla ilgilenmiyor, okula bile düzgün göndermiyor. Çocuğun benim yanımda kalmasını sağlayabilir miyim?",),
        },
        key_terms=("velayet", "üstün yarar", "183", "kişisel ilişki", "pedagog"),
        co_issues=("aile_bosanma",),
    ),
    # ---------------------------------------------------------------- TRAFFIC
    Issue(
        issue_id="trafik_destek",
        domain="trafik",
        title_en="Loss of support after a fatal traffic accident",
        subject="trafik kazası nedeniyle destekten yoksun kalma tazminatı",
        chambers=("4. Hukuk Dairesi", "17. Hukuk Dairesi"),
        first_instance=("{city} {n}. Asliye Ticaret Mahkemesi", "{city} {n}. Asliye Hukuk Mahkemesi"),
        facts=(
            "Davacılar, murisleri {deceased}'nin {date} tarihinde davalı sigorta şirketine zorunlu mali sorumluluk sigortası ile sigortalı aracın çarpması sonucu vefat ettiğini, murisin eşi ve çocukları olarak destekten yoksun kaldıklarını ileri sürerek destekten yoksun kalma tazminatı talep etmişlerdir.",
            "Davacı anne ve baba, {date} tarihinde meydana gelen kazada {years} yaşındaki çocuklarının hayatını kaybettiğini, ileride kendilerine destek olacağını ileri sürerek destek tazminatı ile manevi tazminat istemişlerdir.",
        ),
        defenses=(
            "Davalı sigorta şirketi, kazada murisin de yaya olarak kusurlu olduğunu, sorumluluğunun poliçe limitiyle sınırlı bulunduğunu savunmuştur.",
        ),
        reasoning=(
            "[[TBK 53]] uyarınca ölüm halinde ölenin desteğinden yoksun kalan kişilerin bu sebeple uğradıkları kayıplar tazmin edilir. Destek tazminatı hesaplanırken murisin gelir durumu, desteklenenlerin yaşları, bakiye ömürleri ve destek payları belirlenmeli; hesaplamada güncel yaşam tablosu ve progresif rant yöntemi esas alınmalıdır.",
            "[[KTK 85]] uyarınca motorlu aracın işletilmesi bir kişinin ölümüne neden olursa işleten ve aracın bağlı olduğu teşebbüs sahibi müteselsilen sorumludur. Kusur oranının belirlenmesinde ceza dosyasındaki rapor hukuk hâkimini bağlamaz; çelişki bulunması halinde Adli Tıp Kurumu Trafik İhtisas Dairesinden rapor alınmalıdır.",
        ),
        queries={
            "fact_narrative": ("Trafik kazasında ölen babanın eşi ve çocukları sigorta şirketinden tazminat isteyebilir mi, yayanın kusuru tazminatı azaltır mı?",),
            "concept": ("destekten yoksun kalma tazminatının hesaplanması ve sigorta şirketinin sorumluluğu",),
            "citation": ("TBK 53 destekten yoksun kalma, KTK 85 işletenin sorumluluğu",),
            "lay_paraphrase": ("Babam karşıdan karşıya geçerken bir arabanın çarpmasıyla öldü. Annem ve biz kardeşler onun bize bakmasından mahrum kaldık; kimden ne isteyebiliriz?",),
        },
        key_terms=("destek", "tazminat", "sigorta", "işleten", "53", "85", "kusur"),
    ),
    Issue(
        issue_id="trafik_bedensel",
        domain="trafik",
        title_en="Permanent disability compensation after a traffic accident",
        subject="trafik kazası nedeniyle sürekli iş göremezlik ve manevi tazminat",
        chambers=("4. Hukuk Dairesi", "17. Hukuk Dairesi"),
        first_instance=("{city} {n}. Asliye Hukuk Mahkemesi",),
        facts=(
            "Davacı, {date} tarihinde davalının sevk ve idaresindeki aracın kırmızı ışıkta geçerek motosikletine çarpması sonucu yaralandığını, %{pct} oranında kalıcı maluliyetinin bulunduğunu ileri sürerek sürekli iş göremezlik tazminatı ile manevi tazminat talep etmiştir.",
            "Davacı vekili, müvekkilinin yaya geçidinde davalıya ait aracın çarpması sonucu ağır yaralandığını, uzun süre tedavi gördüğünü, mesleğini icra edemez hale geldiğini ileri sürmüştür.",
        ),
        defenses=(
            "Davalılar, davacının kask takmadığını, müterafik kusurunun bulunduğunu, maluliyet oranının fazla belirlendiğini savunmuştur.",
        ),
        reasoning=(
            "[[TBK 54]] uyarınca bedensel zararlar; tedavi giderleri, kazanç kaybı, çalışma gücünün azalmasından ya da yitirilmesinden doğan kayıplar ve ekonomik geleceğin sarsılmasından doğan kayıplardır. Maluliyet oranı, kaza tarihinde yürürlükte olan yönetmeliğe göre ve Adli Tıp Kurumundan alınacak raporla belirlenmelidir.",
            "Kask takılmamasının yaralanmanın ağırlaşmasına etkisi varsa [[TBK 52]] uyarınca tazminattan indirim yapılabilir; manevi tazminat miktarı ise olayın oluş şekli, kusur oranları ve tarafların ekonomik durumu gözetilerek belirlenmelidir.",
        ),
        queries={
            "fact_narrative": ("Kırmızı ışıkta geçen aracın çarpması sonucu kalıcı sakat kalan motosikletli kask takmamışsa tazminattan indirim yapılır mı?",),
            "concept": ("sürekli iş göremezlik, maluliyet oranı ve tazminat hesabı",),
            "citation": ("TBK 54 bedensel zarar, TBK 52 müterafik kusur indirimi",),
            "lay_paraphrase": ("Motorla giderken bir araba ışıkta durmadı, bacağım kalıcı olarak hasar gördü ve eskisi gibi çalışamıyorum. Kaskım yoktu diye alacağım para düşer mi?",),
        },
        key_terms=("maluliyet", "iş göremezlik", "tazminat", "kusur", "bedensel", "54", "52"),
        co_issues=("trafik_arac",),
    ),
    Issue(
        issue_id="trafik_arac",
        domain="trafik",
        title_en="Vehicle damage and diminished value",
        subject="trafik kazası nedeniyle araç hasarı ve değer kaybı tazminatı",
        chambers=("17. Hukuk Dairesi", "4. Hukuk Dairesi"),
        first_instance=("{city} {n}. Asliye Ticaret Mahkemesi",),
        facts=(
            "Davacı, aracının {date} tarihinde davalıya ait aracın arkadan çarpması sonucu hasar gördüğünü, onarıma rağmen aracında değer kaybı oluştuğunu, onarım süresince ikame araç kiralamak zorunda kaldığını belirterek araç hasar bedeli, değer kaybı ve kazanç kaybı talep etmiştir.",
        ),
        defenses=(
            "Davalı sigorta şirketi, hasar bedelinin ödendiğini, değer kaybı talebinin poliçe genel şartlarına göre hesaplanması gerektiğini savunmuştur.",
        ),
        reasoning=(
            "Araçta meydana gelen değer kaybı, aracın kaza tarihindeki hasarsız piyasa değeri ile onarıldıktan sonraki piyasa değeri arasındaki fark olarak belirlenmelidir. Daha önce ağır hasar kaydı bulunan araçlarda ayrıca değer kaybı oluşmayacağı kabul edilir.",
            "Onarım süresi makul süre ile sınırlı tutularak ikame araç gideri hesaplanmalı, [[KTK 85]] kapsamında işletenin ve sigortacının sorumluluk sınırları ayrı ayrı belirlenmelidir.",
        ),
        queries={
            "fact_narrative": ("Arkadan çarpılan ve tamir edilen aracın piyasa değerinin düşmesi için tazminat istenebilir mi?",),
            "concept": ("araç değer kaybının hesaplanması, onarım süresi ve ikame araç bedeli",),
            "citation": ("KTK 85 araç hasarı değer kaybı zorunlu mali sorumluluk sigortası",),
            "lay_paraphrase": ("Arabama arkadan çarptılar, tamir ettirdim ama artık satarken çok daha az para ediyor. Bu farkı karşı taraftan alabilir miyim?",),
        },
        key_terms=("değer kaybı", "hasar", "tazminat", "sigorta", "ikame", "onarım"),
    ),
    # --------------------------------------------------------------- CONSUMER
    Issue(
        issue_id="tuketici_ayipli",
        domain="tuketici",
        title_en="Defective goods; consumer's elective rights",
        subject="ayıplı malın ayıpsız misli ile değiştirilmesi veya bedel iadesi",
        chambers=("3. Hukuk Dairesi", "13. Hukuk Dairesi"),
        first_instance=("{city} {n}. Tüketici Mahkemesi",),
        facts=(
            "Davacı tüketici, davalıdan satın aldığı {product_gen} kısa süre içinde arızalandığını, servise birden fazla kez gönderilmesine rağmen arızanın giderilmediğini ileri sürerek malın ayıpsız misli ile değiştirilmesini, bu mümkün olmazsa bedel iadesini talep etmiştir.",
            "Davacı, {date} tarihinde satın aldığı {product_gen} teslimden itibaren üçüncü ayında aynı arızayı tekrar verdiğini, satıcının değişim talebini reddettiğini belirtmiştir.",
        ),
        defenses=(
            "Davalı, arızanın kullanıcı hatasından kaynaklandığını, garanti kapsamı dışında olduğunu savunmuştur.",
        ),
        reasoning=(
            "6502 sayılı Kanun'un 8. maddesi uyarınca sözleşmeye uygun olmayan mal ayıplı maldır. Aynı Kanun'un 11. maddesi gereği malın ayıplı olduğunun anlaşılması durumunda tüketici; sözleşmeden dönme, satış bedelinden indirim, ücretsiz onarım veya malın ayıpsız misli ile değiştirilmesi seçimlik haklarından birini kullanabilir. Satıcı, tüketicinin tercih ettiği bu talebi yerine getirmekle yükümlüdür.",
            "Ayıbın kullanıcı hatasından kaynaklanıp kaynaklanmadığının belirlenmesi için uzman bilirkişiden rapor alınmalıdır; teslim tarihinden itibaren altı ay içinde ortaya çıkan ayıpların teslim tarihinde var olduğu kabul edilir.",
        ),
        queries={
            "fact_narrative": ("Garanti süresinde defalarca arızalanan buzdolabının satıcı tarafından yenisiyle değiştirilmesi talebi",),
            "concept": ("ayıplı mal, tüketicinin seçimlik hakları ve bedel iadesi",),
            "citation": ("6502 sayılı Kanun 8 ve 11. madde ayıplı mal",),
            "lay_paraphrase": ("Aldığım çamaşır makinesi ikinci ayında bozuldu, tamire götürdüm yine aynı sorun çıktı. Parasını geri alabilir miyim?",),
        },
        key_terms=("ayıp", "seçimlik", "tüketici", "6502", "11."),
    ),
    Issue(
        issue_id="tuketici_kredi",
        domain="tuketici",
        title_en="Refund of loan file fees and charges",
        subject="kredi sözleşmesi nedeniyle tahsil edilen masrafların iadesi",
        chambers=("3. Hukuk Dairesi", "13. Hukuk Dairesi"),
        first_instance=("{city} {n}. Tüketici Mahkemesi", "{city} Tüketici Hakem Heyeti kararına itiraz üzerine {city} {n}. Tüketici Mahkemesi"),
        facts=(
            "Davacı, davalı bankadan kullandığı konut kredisi nedeniyle kendisinden {amount} TL dosya masrafı, ekspertiz ücreti ve hayat sigortası primi adı altında kesinti yapıldığını, bu kesintilerin haksız olduğunu ileri sürerek iadesini talep etmiştir.",
        ),
        defenses=(
            "Davalı banka, kesintilerin sözleşmede açıkça yer aldığını ve davacının imzasıyla kabul edildiğini savunmuştur.",
        ),
        reasoning=(
            "Tüketici kredisi ve konut finansmanı sözleşmelerinde tüketiciden alınabilecek ücret, masraf ve komisyonlar ilgili mevzuatla sınırlıdır. Bankanın tahsil ettiği masrafların gerçekten yapıldığını ve hizmet karşılığı olduğunu belgelemesi gerekir.",
            "Önceden hazırlanmış genel işlem koşulu niteliğindeki ve tüketicinin içeriğine etki edemediği sözleşme hükümleri, tüketici aleyhine dengesizlik yaratıyorsa haksız şart niteliğindedir ve tüketici yönünden kesin hükümsüzdür.",
        ),
        queries={
            "fact_narrative": ("Banka konut kredisi verirken dosya masrafı ve ekspertiz ücreti kesti, bu paralar geri istenebilir mi?",),
            "concept": ("kredi dosya masrafının iadesi ve haksız şart",),
            "citation": ("6502 sayılı Kanun haksız şart, tüketici kredisi masrafları",),
            "lay_paraphrase": ("Ev almak için finans kuruluşundan borç aldım, bir sürü kalem adı altında benden ekstra para kestiler. Bunları geri alabilir miyim?",),
        },
        key_terms=("kredi", "masraf", "banka", "haksız şart", "dosya", "komisyon", "ekspertiz"),
    ),
    Issue(
        issue_id="tuketici_cayma",
        domain="tuketici",
        title_en="Right of withdrawal in distance sales",
        subject="mesafeli satış sözleşmesinden cayma nedeniyle bedel iadesi",
        chambers=("3. Hukuk Dairesi", "13. Hukuk Dairesi"),
        first_instance=("{city} {n}. Tüketici Mahkemesi",),
        facts=(
            "Davacı, internet üzerinden satın aldığı {product_acc} teslim aldıktan sonra on dört gün içinde iade etmek istediğini, ancak davalı satıcının ambalajın açıldığı gerekçesiyle iadeyi kabul etmediğini ileri sürerek ödediği bedelin iadesini istemiştir.",
        ),
        defenses=(
            "Davalı, ürünün kullanıldığını ve yeniden satılabilir özelliğini yitirdiğini savunmuştur.",
        ),
        reasoning=(
            "6502 sayılı Kanun'un 48. maddesi ve Mesafeli Sözleşmeler Yönetmeliği uyarınca tüketici, on dört gün içinde herhangi bir gerekçe göstermeksizin ve cezai şart ödemeksizin mesafeli sözleşmeden cayma hakkına sahiptir.",
            "Malın yalnızca ambalajının açılmış olması, mal niteliği itibarıyla iadesi mümkün olmayan mallar kapsamında değilse cayma hakkının kullanılmasına engel değildir; malın olağan kullanımı dışında yıpratılıp yıpratılmadığı ayrıca değerlendirilmelidir.",
        ),
        queries={
            "fact_narrative": ("İnternetten alınan ürün ambalajı açıldı diye on dört gün içinde iade edilemez mi?",),
            "concept": ("mesafeli satışta cayma hakkı ve ambalajın açılması",),
            "citation": ("6502 sayılı Kanun 48. madde mesafeli sözleşmeler cayma hakkı",),
            "lay_paraphrase": ("Online siteden kulaklık aldım, kutusunu açtım ama beğenmedim. Bir hafta sonra geri göndermek istedim, kabul etmiyorlar.",),
        },
        key_terms=("cayma", "mesafeli", "iade", "48", "on dört gün", "tüketici"),
    ),
    # ------------------------------------------------------------ ENFORCEMENT
    Issue(
        issue_id="icra_itirazin_iptali",
        domain="icra",
        title_en="Annulment of debtor's objection; enforcement denial compensation",
        subject="itirazın iptali ve icra inkâr tazminatı",
        chambers=("19. Hukuk Dairesi", "3. Hukuk Dairesi"),
        first_instance=("{city} {n}. Asliye Ticaret Mahkemesi", "{city} {n}. Asliye Hukuk Mahkemesi"),
        facts=(
            "Davacı alacaklı, davalı borçlu hakkında {amount} TL fatura alacağına dayalı olarak ilamsız icra takibi başlattığını, borçlunun borca haksız olarak itiraz etmesi üzerine takibin durduğunu ileri sürerek itirazın iptaline, takibin devamına ve icra inkâr tazminatına hükmedilmesini talep etmiştir.",
        ),
        defenses=(
            "Davalı, faturaya konu malların kendisine teslim edilmediğini, ticari defterlerinde böyle bir borç kaydı bulunmadığını savunmuştur.",
        ),
        reasoning=(
            "[[IIK 67]] uyarınca takibe itiraz edilen alacaklı, itirazın tebliğinden itibaren bir yıl içinde genel hükümlere göre alacağının varlığını ispat ederek itirazın iptalini dava edebilir. İcra inkâr tazminatına hükmedilebilmesi için alacağın likit, yani belirli veya borçlu tarafından belirlenebilir olması gerekir.",
            "Tarafların ticari defterleri üzerinde bilirkişi incelemesi yaptırılarak faturaya konu malların teslim edilip edilmediği belirlenmeli, sevk irsaliyeleri ve teslim belgeleri dosyaya celbedilmelidir.",
        ),
        queries={
            "fact_narrative": ("Fatura alacağı için başlatılan icra takibine borçlu itiraz etti, alacaklı ne yapmalı ve inkâr tazminatı alabilir mi?",),
            "concept": ("itirazın iptali davası, icra inkâr tazminatı ve likit alacak",),
            "citation": ("İİK 67 itirazın iptali icra inkâr tazminatı",),
            "lay_paraphrase": ("Bana borcu olan firma, alacağım için başlattığım yasal süreci 'borcum yok' diyerek durdurdu. Parayı nasıl tahsil ederim?",),
        },
        key_terms=("itiraz", "iptal", "icra", "takip", "inkâr", "67", "likit"),
    ),
    Issue(
        issue_id="icra_menfi_tespit",
        domain="icra",
        title_en="Negative declaratory action (non-indebtedness), signature denial",
        subject="borçlu olmadığının tespiti (menfi tespit)",
        chambers=("19. Hukuk Dairesi", "11. Hukuk Dairesi"),
        first_instance=("{city} {n}. Asliye Ticaret Mahkemesi",),
        facts=(
            "Davacı, davalı tarafından aleyhine bonoya dayalı olarak kambiyo senetlerine mahsus haciz yoluyla takip başlatıldığını, senetteki imzanın kendisine ait olmadığını ve davalıya herhangi bir borcu bulunmadığını ileri sürerek borçlu olmadığının tespitini istemiştir.",
        ),
        defenses=(
            "Davalı, senedin taraflar arasındaki ticari ilişki kapsamında verildiğini, imzanın davacıya ait olduğunu savunmuştur.",
        ),
        reasoning=(
            "[[IIK 72]] uyarınca borçlu, icra takibinden önce veya sonra menfi tespit davası açabilir. İmza inkârı halinde imzanın borçluya ait olduğunu ispat yükü senede dayanan alacaklıdadır ve mahkemece Adli Tıp Kurumu veya uzman bilirkişiden imza incelemesi yaptırılmalıdır.",
            "Davanın kabulü halinde, takibin haksız ve kötü niyetli olduğu anlaşılırsa alacaklı aleyhine yüzde yirmiden aşağı olmamak üzere tazminata hükmedilir.",
        ),
        queries={
            "fact_narrative": ("Üzerindeki imzayı atmadığım senede dayanarak hakkımda icra takibi başlatıldı, borçlu olmadığımı nasıl tespit ettiririm?",),
            "concept": ("menfi tespit davası ve imza inkârında ispat yükü",),
            "citation": ("İİK 72 menfi tespit kambiyo senedi",),
            "lay_paraphrase": ("Benim yazmadığım ve altında benim olmayan bir isim bulunan bir kâğıda dayanarak benden para istiyorlar. Borcum olmadığını mahkemeye nasıl kanıtlatırım?",),
        },
        key_terms=("menfi tespit", "borçlu", "icra", "takip", "senet", "bono", "72", "imza"),
    ),
    Issue(
        issue_id="icra_haczedilmezlik",
        domain="icra",
        title_en="Exemption from seizure (home, salary, pension)",
        subject="haczedilmezlik şikâyeti",
        chambers=("12. Hukuk Dairesi",),
        first_instance=("{city} {n}. İcra Hukuk Mahkemesi",),
        facts=(
            "Şikâyetçi borçlu, alacaklı tarafından başlatılan takip kapsamında emekli maaşına haciz konulduğunu, ayrıca ailesiyle birlikte oturduğu tek evinin haczedildiğini ileri sürerek haczedilmezlik şikâyetinin kabulünü istemiştir.",
        ),
        defenses=(
            "Alacaklı vekili, evin borçlunun haline münasip olanın çok üzerinde değerde olduğunu, borçlunun emekli maaşının haczine kredi sözleşmesinde muvafakat ettiğini savunmuştur.",
        ),
        reasoning=(
            "[[IIK 82]] uyarınca borçlunun haline münasip evi haczedilemez; ancak evin değeri fazla ise borçlu ve ailesinin ihtiyacına yetecek değerde bir evin alınabileceği bedelin dışında kalan kısım için satış yapılabilir. Mahkemece kıymet takdiri ve keşif yoluyla evin haline münasip olup olmadığı belirlenmelidir.",
            "[[IIK 83]] uyarınca maaşlar, borçlu ve ailesinin geçimi için zaruri olan miktar tenzil edildikten sonra haczedilebilir. Emekli maaşının haczi ise ancak borçlunun açık muvafakati ile mümkündür; kredi sözleşmesinin matbu hükümlerine dayanan muvafakat geçerli kabul edilmez.",
        ),
        queries={
            "fact_narrative": ("Borçlunun ailesiyle oturduğu tek evi ve emekli maaşı haczedilebilir mi?",),
            "concept": ("haczedilmezlik şikâyeti, haline münasip ev ve emekli maaşı haczi",),
            "citation": ("İİK 82 haline münasip ev, İİK 83 maaş haczi",),
            "lay_paraphrase": ("Borcum yüzünden evime ve emekli aylığıma el konulmak isteniyor, oturduğum başka yer yok. Bunu durdurabilir miyim?",),
        },
        key_terms=("haciz", "haczedil", "haline münasip", "82", "83", "şikâyet", "maaş"),
    ),
    # --------------------------------------------------------------- CRIMINAL
    Issue(
        issue_id="ceza_hirsizlik",
        domain="ceza",
        title_en="Qualified theft and effective repentance",
        subject="nitelikli hırsızlık",
        chambers=("2. Ceza Dairesi", "13. Ceza Dairesi"),
        first_instance=("{city} {n}. Asliye Ceza Mahkemesi",),
        facts=(
            "Sanığın, {date} günü gece saatlerinde katılana ait işyerinin kapısını zorlayarak içeri girdiği ve kasada bulunan {amount} TL ile cep telefonunu alarak olay yerinden uzaklaştığı iddia olunmuştur.",
            "Sanığın, apartman girişinde bulunan ve kilitli olmayan bisikleti alıp götürdüğü, olay yerindeki güvenlik kamerası kayıtlarından teşhis edildiği anlaşılmıştır.",
        ),
        defenses=(
            "Sanık savunmasında, olay günü başka bir şehirde bulunduğunu, kamera kayıtlarındaki kişinin kendisi olmadığını beyan etmiştir.",
            "Sanık, suçlamayı kabul ederek pişmanlık duyduğunu, katılanın zararını gidermek istediğini belirtmiştir.",
        ),
        reasoning=(
            "[[TCK 141]] basit hırsızlığı, [[TCK 142]] ise nitelikli hırsızlık hallerini düzenlemektedir. Bina veya eklentileri içinde bulunan eşya hakkında işlenen hırsızlık nitelikli hal oluşturur; işyerine geceleyin girilmesi nedeniyle işyeri dokunulmazlığının ihlali suçunun da ayrıca değerlendirilmesi gerekir.",
            "[[TCK 168]] kapsamındaki etkin pişmanlık hükümleri, sanığın katılanın zararını kovuşturma evresinde, hüküm verilmeden önce gidermesi halinde uygulanmalıdır; kısmi iade halinde katılanın rızası aranmalıdır.",
        ),
        queries={
            "fact_narrative": ("Gece işyerinin kapısını zorlayıp kasadaki parayı alan sanığa hangi suçtan ceza verilir, zararı giderirse indirim olur mu?",),
            "concept": ("nitelikli hırsızlık ve zararın giderilmesi nedeniyle etkin pişmanlık",),
            "citation": ("TCK 141 ve 142 hırsızlık, TCK 168 etkin pişmanlık",),
            "lay_paraphrase": ("Dükkânıma gece biri girip çekmecedeki paraları alıp kaçtı. Yakalanan kişi parayı geri öderse cezası hafifler mi?",),
        },
        key_terms=("hırsızlık", "sanık", "etkin pişmanlık", "141", "142", "168", "nitelikli"),
        co_issues=("ceza_tutukluluk",),
        crime="nitelikli hırsızlık",
    ),
    Issue(
        issue_id="ceza_dolandiricilik",
        domain="ceza",
        title_en="Qualified fraud (impersonating bank staff, online sales)",
        subject="nitelikli dolandırıcılık",
        chambers=("15. Ceza Dairesi", "11. Ceza Dairesi"),
        first_instance=("{city} {n}. Ağır Ceza Mahkemesi",),
        facts=(
            "Sanığın, kendisini banka görevlisi olarak tanıtıp katılanı telefonla aradığı, hesabının güvenliği için para transferi yapması gerektiğini söyleyerek katılanın {amount} TL'yi kendi kullanımındaki hesaba göndermesini sağladığı iddia olunmuştur.",
            "Sanığın, internet üzerinden ilan vererek satışa sunduğu aracı göndermeyeceği halde katılandan kapora adı altında {amount} TL aldığı anlaşılmıştır.",
        ),
        defenses=(
            "Sanık, banka hesabını tanımadığı bir kişiye kullandırdığını, paranın kendisi tarafından çekilmediğini savunmuştur.",
        ),
        reasoning=(
            "[[TCK 157]] kapsamındaki dolandırıcılık suçu, hileli davranışlarla bir kimseyi aldatıp onun veya başkasının zararına olarak kendisine veya başkasına yarar sağlanmasıyla oluşur. Hilenin, mağdurun denetim imkânını ortadan kaldıracak yoğunlukta olup olmadığı somut olayda tartışılmalıdır.",
            "Suçun banka veya kredi kurumlarının ya da bilişim sistemlerinin araç olarak kullanılması suretiyle işlenmesi [[TCK 158]] uyarınca nitelikli hal oluşturur. Hesabını başkasına kullandıran sanığın eylemine iştirak iradesinin bulunup bulunmadığı araştırılmalıdır.",
        ),
        queries={
            "fact_narrative": ("Kendini banka görevlisi gibi tanıtıp telefonda para transferi yaptıran kişinin eylemi nitelikli dolandırıcılık mıdır?",),
            "concept": ("bilişim sistemleri kullanılarak nitelikli dolandırıcılık ve hile",),
            "citation": ("TCK 157 ve 158 nitelikli dolandırıcılık",),
            "lay_paraphrase": ("Biri arayıp bankadan aradığını söyledi, hesabım tehlikedeymiş, parayı başka hesaba atmamı istedi. Kandırıldım, bu kişi nasıl bir ceza alır?",),
        },
        key_terms=("dolandırıcılık", "hile", "sanık", "157", "158", "nitelikli"),
        co_issues=("ceza_tutukluluk",),
        crime="nitelikli dolandırıcılık",
    ),
    Issue(
        issue_id="ceza_tutukluluk",
        domain="ceza",
        title_en="Pre-trial detention, release requests and credit for time served",
        subject="tutukluluğun devamı, tahliye ve mahsup",
        chambers=("1. Ceza Dairesi", "3. Ceza Dairesi"),
        first_instance=("{city} {n}. Ağır Ceza Mahkemesi",),
        facts=(
            "Sanığın {date} tarihinde yakalanarak tutuklandığı, yargılama süresince {months} ay tutuklu kaldığı, müdafiin her duruşmada sanığın tahliyesini talep ettiği, mahkemece tahliye talebinin reddine karar verildiği anlaşılmıştır.",
            "Sanık müdafii, sanığın uzun süredir tutuklu bulunduğunu, delillerin toplandığını, kaçma şüphesinin bulunmadığını ileri sürerek adli kontrol hükümleri uygulanarak tahliyesini istemiştir.",
        ),
        defenses=(
            "Sanık müdafii, tutukluluğun ölçüsüz olduğunu ve tutukluluğun devamına ilişkin kararların matbu gerekçelerle verildiğini ileri sürmüştür.",
        ),
        reasoning=(
            "[[CMK 100]] uyarınca tutuklama kararı verilebilmesi için kuvvetli suç şüphesinin varlığını gösteren somut delillerin ve bir tutuklama nedeninin bulunması gerekir; işin önemi, verilmesi beklenen ceza veya güvenlik tedbiri ile ölçülü olmayan tutuklama kararı verilemez. Her duruşmada tutukluluğun devamı gerekip gerekmediği somut gerekçelerle tartışılmalıdır.",
            "[[TCK 63]] uyarınca hükümden önce gerçekleşen ve şahsi hürriyeti sınırlayan bütün haller nedeniyle geçirilen süreler hükmolunan hapis cezasından mahsup edilir. Mahkemece hükümle birlikte sanığın tahliyesine karar verilmiş, ancak tutuklulukta geçen sürenin mahsubu gözetilmemiştir.",
        ),
        queries={
            "fact_narrative": ("Uzun süredir tutuklu yargılanan sanığın tutukluluğunun devamına matbu gerekçeyle karar verilmesi hukuka aykırı mı?",),
            "concept": ("tutukluluğun devamında ölçülülük, tahliye talebi ve mahsup",),
            "citation": ("CMK 100 tutuklama nedenleri, TCK 63 mahsup",),
            "lay_paraphrase": ("Kardeşim bir yıldır cezaevinde mahkemenin sonucunu bekliyor, hâkim her duruşmada aynı cümleyle bırakmıyor. Bu yasal mı?",),
        },
        key_terms=("tutuklu", "tutukluluk", "tahliye", "mahsup", "100", "63", "sanık"),
        crime="yağma",
    ),
    # ------------------------------------------------------------ INHERITANCE
    Issue(
        issue_id="miras_tenkis",
        domain="miras",
        title_en="Abatement action for violation of reserved shares",
        subject="saklı payın ihlali nedeniyle tenkis",
        chambers=("1. Hukuk Dairesi", "3. Hukuk Dairesi"),
        first_instance=("{city} {n}. Asliye Hukuk Mahkemesi",),
        facts=(
            "Davacılar, murisin sağlığında maliki olduğu taşınmazların tamamını davalı oğluna bağışladığını, bu tasarrufla saklı paylarının ihlal edildiğini ileri sürerek tenkis talebinde bulunmuşlardır.",
            "Davacı, murisin düzenlediği vasiyetname ile mirasının tamamını davalıya bıraktığını, saklı payına tecavüz edildiğini belirterek tenkise karar verilmesini istemiştir.",
        ),
        defenses=(
            "Davalı, bağışların murisin bakımını üstlenmesi karşılığında yapıldığını, ayrıca davanın hak düşürücü süre geçtikten sonra açıldığını savunmuştur.",
        ),
        reasoning=(
            "[[TMK 560]] uyarınca mirasbırakan tasarruf yetkisini aşarsa, saklı paylı mirasçılar saklı paylarını elde edemedikleri takdirde, aşılan kısmın tenkisini dava edebilirler. Tenkis hesabında terekenin aktif ve pasifi belirlenmeli, sağlararası kazandırmalar terekeye eklenerek tasarruf nisabı ve saklı paylar hesaplanmalıdır.",
            "Tenkis davası, mirasçıların saklı paylarının zedelendiğini öğrendikleri tarihten itibaren bir yıl ve her halde vasiyetnamelerde vasiyetnamenin açılması, diğer tasarruflarda mirasın açılması tarihinden itibaren on yıl içinde açılmalıdır.",
        ),
        queries={
            "fact_narrative": ("Babam ölmeden önce bütün evlerini ağabeyime bağışladı, diğer kardeşler saklı paylarını isteyebilir mi?",),
            "concept": ("saklı payın ihlali, tenkis davası ve tasarruf nisabı",),
            "citation": ("TMK 560 tenkis saklı pay",),
            "lay_paraphrase": ("Annem vefat etmeden önce her şeyini tek bir kardeşimize bıraktı, bize hiçbir şey kalmadı. Bir kısmını geri alabilir miyiz?",),
        },
        key_terms=("tenkis", "saklı pay", "miras", "tasarruf", "560", "vasiyet"),
    ),
    Issue(
        issue_id="miras_muvazaa",
        domain="miras",
        title_en="Sham sale by the deceased to disinherit heirs (muris muvazaası)",
        subject="muris muvazaası nedeniyle tapu iptali ve tescil",
        chambers=("1. Hukuk Dairesi",),
        first_instance=("{city} {n}. Asliye Hukuk Mahkemesi",),
        facts=(
            "Davacılar, murisin maliki olduğu taşınmazı mirasçılardan mal kaçırmak amacıyla davalıya tapuda satış göstererek devrettiğini, gerçekte bir bedel ödenmediğini, işlemin muvazaalı olduğunu ileri sürerek tapu iptali ve tescil talep etmişlerdir.",
        ),
        defenses=(
            "Davalı, taşınmazı gerçek bedelini ödeyerek satın aldığını, ödemenin elden yapıldığını savunmuştur.",
        ),
        reasoning=(
            "01.04.1974 tarihli ve 1/2 sayılı İçtihadı Birleştirme Kararı uyarınca, mirasbırakanın gerçekte bağışlamak istediği taşınmazını mirasçılarından mal kaçırmak amacıyla tapuda satış gibi göstermesi halinde muvazaa nedeniyle tapu iptali ve tescil istenebilir.",
            "Murisin gerçek iradesinin belirlenmesinde satış bedeli ile taşınmazın gerçek değeri arasındaki fark, alıcının ödeme gücü, murisin satış için makul bir nedeninin bulunup bulunmadığı ve yerel örf ve adetler birlikte değerlendirilmelidir.",
        ),
        queries={
            "fact_narrative": ("Dede ölmeden önce tarlasını torunlarından birine tapuda satış gibi gösterip devretti ama para alınmadı",),
            "concept": ("muris muvazaası, tapu iptali ve tescil, mal kaçırma kastı",),
            "citation": ("01.04.1974 tarihli 1/2 sayılı İçtihadı Birleştirme Kararı muris muvazaası",),
            "lay_paraphrase": ("Babam yaşarken evi damadına satmış gibi yaptı ama hiç para el değiştirmedi, amacı bizi mirastan mahrum bırakmaktı. Evi geri alabilir miyiz?",),
        },
        key_terms=("muvazaa", "tapu", "iptal", "tescil", "mal kaçır", "1974"),
    ),
    Issue(
        issue_id="miras_red",
        domain="miras",
        title_en="Renunciation of an insolvent estate",
        subject="mirasın hükmen reddinin tespiti",
        chambers=("14. Hukuk Dairesi", "7. Hukuk Dairesi"),
        first_instance=("{city} {n}. Sulh Hukuk Mahkemesi", "{city} {n}. Asliye Hukuk Mahkemesi"),
        facts=(
            "Davacılar, murislerinin ölümünden sonra terekenin borca batık olduğunu öğrendiklerini ileri sürerek mirasın hükmen reddinin tespitini talep etmişlerdir.",
            "Davacı, babasının {date} tarihinde vefat ettiğini, geride yalnızca banka borçlarının kaldığını, kendisine karşı mirasçılık sıfatıyla icra takibi başlatıldığını belirtmiştir.",
        ),
        defenses=(
            "Davalı alacaklı banka, davacının terekeye ait aracı kullanmak suretiyle terekeye el attığını, reddin geçersiz olduğunu savunmuştur.",
        ),
        reasoning=(
            "[[TMK 605]] uyarınca yasal ve atanmış mirasçılar mirası reddedebilir; ölüm tarihinde mirasbırakanın ödemeden aczi açıkça belli veya resmen tespit edilmiş ise miras reddedilmiş sayılır. Terekenin borca batık olup olmadığının belirlenmesi için ölüm tarihi itibarıyla aktif ve pasif kalemleri ayrıntılı biçimde araştırılmalıdır.",
            "Mirası ret süresi üç aydır; mirasçının mirasın açılmasından sonra terekeye el atması veya terekeye ilişkin olağan yönetim işleri dışında işlem yapması ret hakkını ortadan kaldırır.",
        ),
        queries={
            "fact_narrative": ("Ölen babanın borçları mal varlığından fazlaysa çocukları bu borçları ödemek zorunda mı?",),
            "concept": ("mirasın hükmen reddi ve terekenin borca batıklığı",),
            "citation": ("TMK 605 mirasın reddi üç aylık süre",),
            "lay_paraphrase": ("Babam vefat etti, geriye sadece borçlar kaldı. Bankalar bizden para istiyor, bu yükü üstlenmemenin bir yolu var mı?",),
        },
        key_terms=("miras", "ret", "red", "tereke", "borca batık", "605"),
    ),
)

ISSUES_BY_ID: dict[str, Issue] = {i.issue_id: i for i in ISSUES}


@dataclass(frozen=True)
class TrapPair:
    """'Same words, different topic': a query about target_issue whose salient words
    also appear (in another sense) in documents of trap_issue.

    injection: paragraphs inserted into some trap_issue documents to make the lexical
    overlap strong; those documents are tagged trap_for_issues=[target_issue].
    """

    target_issue: str
    trap_issue: str
    queries: tuple[str, ...]
    injection: tuple[str, ...]


TRAP_PAIRS: tuple[TrapPair, ...] = (
    TrapPair(
        target_issue="kira_temerrut",
        trap_issue="ceza_tutukluluk",
        queries=(
            "tahliye talebinin reddine dair karar, kiracı süresinde ödeme yaptığını ileri sürüyor",
            "kiralananın tahliyesi talebi reddedildi, süre ve ödeme itirazı",
            "ödeme yapılmadığı için tahliye talebi, mahkemenin tahliyeye karar vermemesi",
        ),
        injection=(
            "Sanık müdafiinin duruşmada sözlü olarak tahliye talebinde bulunduğu, mahkemece tahliye talebinin reddine karar verildiği, bu karara karşı süresi içinde itiraz edildiği anlaşılmıştır.",
            "Sanığın tahliyesine ilişkin talebin reddine dair kararda, tutuklulukta geçen sürenin uzunluğu ve delillerin toplanmış olduğu yönündeki itirazların tartışılmadığı görülmüştür.",
        ),
    ),
    TrapPair(
        target_issue="ceza_tutukluluk",
        trap_issue="kira_temerrut",
        queries=(
            "tahliye talebinin reddi ve tahliye kararına itiraz",
            "tutukluluk sırasında tahliye talebinin reddine itiraz ve süre",
            "tahliye talebinin reddi, tutuklu sanık",
        ),
        injection=(
            "İlk derece mahkemesince tahliye talebinin reddine karar verilmiş, karar davacı tarafından istinaf edilmiş ve davacı vekili tahliye kararına ilişkin itirazlarını tekrarlamıştır.",
        ),
    ),
    TrapPair(
        target_issue="aile_bosanma",
        trap_issue="trafik_destek",
        queries=(
            "tarafların kusur oranının belirlenmesi, tam kusurlu tarafın maddi ve manevi tazminat ödemesi, eşler arasında",
            "ağır kusurlu tarafın ödeyeceği manevi tazminat miktarı, eşin kusuru",
            "kusur durumuna göre maddi ve manevi tazminat takdiri, evlilik",
        ),
        injection=(
            "Kusur bilirkişisi raporunda davalı sürücünün tam kusurlu, murisin ise kusursuz olduğu belirlenmiş, maddi ve manevi tazminat miktarları bu kusur oranına göre hesaplanmıştır.",
        ),
    ),
    TrapPair(
        target_issue="trafik_bedensel",
        trap_issue="aile_bosanma",
        queries=(
            "kusur oranı belirlenirken tam kusurlu tarafın manevi tazminat sorumluluğu, kaza sonrası yaralanma",
            "tam kusurlu taraf manevi tazminat miktarı, yaralanma sonrası ağır etki",
            "kusur oranına göre manevi tazminat takdiri, kaza",
        ),
        injection=(
            "Tarafların kusur oranı belirlenirken davalının tam kusurlu olduğu kabul edilmiş, manevi tazminat miktarı bu kusur durumu ve yaşanan olayların davacı üzerindeki ağır etkisi gözetilerek takdir edilmiştir.",
        ),
    ),
    TrapPair(
        target_issue="aile_nafaka",
        trap_issue="icra_haczedilmezlik",
        queries=(
            "nafaka miktarı belirlenirken borçlunun maaşı ve geliri, nafaka alacağı",
            "nafaka alacağı ve borçlunun maaşının dörtte biri, geçim",
            "maaşına göre nafaka ödemesi, eski eşin geliri",
        ),
        injection=(
            "Borçlunun maaşı üzerine konulan hacizlerde nafaka alacakları için yapılan haczin öncelikli olduğu, nafaka alacağı nedeniyle maaşın dörtte birini aşan kısmının da haczedilebileceği, borçlunun gelirinin nafaka miktarı dikkate alınarak paylaştırılması gerektiği belirtilmiştir.",
        ),
    ),
    TrapPair(
        target_issue="is_kidem",
        trap_issue="kira_temerrut",
        queries=(
            "noterden gönderilen ihtarname ile sözleşmenin haklı nedenle feshi ve ödenmeyen alacaklar",
            "noter ihtarnamesi ile verilen süre içinde ödenmeyen alacaklar nedeniyle sözleşmenin feshi",
            "ödenmeyen alacaklar için ihtarname çekilmesi ve haklı nedenle fesih, işçi",
        ),
        injection=(
            "Kiraya veren tarafından noter aracılığıyla gönderilen ihtarname ile ödenmeyen alacaklar için süre verildiği, aksi halde sözleşmenin haklı nedenle feshedileceğinin bildirildiği anlaşılmıştır.",
        ),
    ),
)


# ============================================================== v2 additions
# v2 keeps every v1 query (same ids, same text, same split assignment) and appends:
#   * one more lay_paraphrase query per issue          (lexical_gap: 25 -> 49)
#   * one more query per v1 trap pair, plus 4 new pairs (lexical_trap: 18 -> 36)
# New pairs add injected paragraphs, so the v2 corpus differs from v1.

V2_LAY_QUERIES: dict[str, str] = {
    "is_kidem": "Şirket beni bir haftalık rapor sonrası işe gelmedin diyerek çıkardı, ayrılırken hiçbir ödeme yapmadılar.",
    "is_iseiade": "Performansın düşük deyip beni kovdular ama hiçbir yazılı uyarı almamıştım, işime dönmek istiyorum.",
    "is_fazlamesai": "Vardiyalarım hep uzadı, bayramlarda da çalıştım ama maaş pusulamda bunların hiçbiri yazmıyor.",
    "kira_temerrut": "Dükkânımı tutan adam yarım yıldır ödeme yapmıyor, yazılı uyarıya da aldırmadı; boşaltmasını nasıl sağlarım?",
    "kira_ihtiyac": "Evimi verdiğim aile çıkmıyor, ben de emekli olunca kendim orada yaşamak istiyorum.",
    "kira_tespit": "Oturduğum dairenin aylık bedeli yıllardır çok düşük kaldı diye ev sahibi mahkemeye gitti, yeni bedeli hâkim mi belirleyecek?",
    "aile_bosanma": "Eşim yıllardır beni aşağılıyor ve evi terk etti; evliliğimizi bitirmek ve uğradığım zarar için para istemek istiyorum.",
    "aile_nafaka": "Mahkemenin bana bağladığı aylık para artık geçinmeye yetmiyor, miktarı artırtabilir miyim?",
    "aile_velayet": "Kızım annesinin yanında kalıyor ama annesinin yeni eşi ona kötü davranıyor, kızımı yanıma almak için ne yapmalıyım?",
    "trafik_destek": "Eşim trafikte bir kamyonun çarpmasıyla hayatını kaybetti, evin geçimini o sağlıyordu; ben ve çocuklar ne talep edebiliriz?",
    "trafik_bedensel": "Yaya geçidinde bana araba çarptı, kolumu artık tam kullanamıyorum ve işimi bırakmak zorunda kaldım.",
    "trafik_arac": "Kırmızıda geçen biri arabama vurdu, araç servisteyken iki hafta kiralık araba kullandım, bu masrafı kime ödetirim?",
    "tuketici_ayipli": "Yeni aldığım telefonun ekranı kendi kendine kararıyor, mağaza değiştirmek yerine sadece tamir teklif ediyor.",
    "tuketici_kredi": "Konut almak için borçlandığımda evrak işlemleri ve değerleme adı altında benden yüklü bir ücret aldılar, bu yasal mı?",
    "tuketici_cayma": "İnternetten aldığım ayakkabıyı denedim, olmadı; beş gün sonra geri yollamak istedim ama satıcı parayı vermiyor.",
    "icra_itirazin_iptali": "Mal sattığım firma faturayı ödemedi, hakkında başlattığım işlemi de 'borcum yok' diyerek durdurdu; ne yapmalıyım?",
    "icra_menfi_tespit": "Hiç tanımadığım biri benden alacaklı olduğunu söyleyip hesabıma el koymaya çalışıyor, ona hiçbir borcum yok.",
    "icra_haczedilmezlik": "Alacaklı firma emekli aylığımın tamamına el koydu, geçinemiyorum, bu mümkün mü?",
    "ceza_hirsizlik": "Apartmanın girişinden bisikletimi biri alıp götürmüş, kameradan kim olduğu belli; nasıl bir ceza alır?",
    "ceza_dolandiricilik": "İnternetteki ilana kapora gönderdim, araba hiç gelmedi, satıcıya da ulaşamıyorum.",
    "ceza_tutukluluk": "Oğlum aylardır cezaevinde yargılanmayı bekliyor, karar çıkarsa içeride geçen süre cezasından düşülür mü?",
    "miras_tenkis": "Dedem ölmeden önce noterde yazdırdığı kâğıtla bütün malını amcama bıraktı, babamın hiç payı yok mu?",
    "miras_muvazaa": "Annem ölmeden önce tarlayı komşuya satmış gibi gösterdi ama hiç para almadı, biz kardeşler bunu geri alabilir miyiz?",
    "miras_red": "Annem öldü, arkasında evden fazla borç bıraktı; bu borçlardan kurtulmak için kaç ay içinde başvurmalıyım?",
}

# One extra query for each v1 trap pair, keyed by (target_issue, trap_issue).
V2_EXTRA_TRAP_QUERIES: dict[tuple[str, str], str] = {
    ("kira_temerrut", "ceza_tutukluluk"): "tahliye talebi reddedilen kiraya verenin itirazı, ödenmeyen bedel",
    ("ceza_tutukluluk", "kira_temerrut"): "tahliye talebinin reddine dair karar ve itiraz, cezaevi",
    ("aile_bosanma", "trafik_destek"): "manevi tazminat ve kusur oranı, şiddet gören eş",
    ("trafik_bedensel", "aile_bosanma"): "kusur ve manevi tazminat takdiri, yaralanan kişi",
    ("aile_nafaka", "icra_haczedilmezlik"): "nafaka miktarı ve maaşın paylaştırılması, boşanma sonrası",
    ("is_kidem", "kira_temerrut"): "ihtarname ile süre verilmesi ve ödenmeyen alacaklar, işveren",
}

TRAP_PAIRS_V2_NEW: tuple[TrapPair, ...] = (
    TrapPair(
        target_issue="tuketici_ayipli",
        trap_issue="kira_ihtiyac",
        queries=(
            "ayıp nedeniyle bedelden indirim ve ayıplı olduğunun tespiti, satın alınan ürün",
            "ayıplı olduğu iddiası, ayıp nedeniyle indirim talebi, satıcı",
            "ayıp ihbarı ve bedel indirimi, garanti",
        ),
        injection=(
            "Davalı kiracı ayrıca kiralananın ayıplı olduğunu, ayıp nedeniyle kira bedelinden indirim yapılması gerektiğini, ayıbın kiraya verene süresinde ihbar edildiğini savunmuştur.",
        ),
    ),
    TrapPair(
        target_issue="kira_tespit",
        trap_issue="icra_menfi_tespit",
        queries=(
            "tespit davasında bedelin belirlenmesi ve emsal, yeni dönem",
            "tespit talebi, bedelin hakkaniyete göre belirlenmesi, kiralanan",
            "bedelin tespiti davası, bilirkişi raporu ve emsal karşılaştırması",
        ),
        injection=(
            "Davanın bir tespit davası niteliğinde olduğu, talep edilen bedelin belirlenmesinde bilirkişi raporu ve emsal kararların dikkate alındığı, tespit talebinin hakkaniyete uygun biçimde değerlendirildiği anlaşılmıştır.",
        ),
    ),
    TrapPair(
        target_issue="tuketici_cayma",
        trap_issue="is_iseiade",
        queries=(
            "iade talebi reddedildi, süresinde yapılan iade başvurusu, bedel",
            "iade başvurusunun süresi ve reddi, internetten alışveriş",
            "süresi içinde iade talep edilmesine rağmen iadenin kabul edilmemesi, satıcı",
        ),
        injection=(
            "Davacının iade talebinin süresi içinde yapıldığı, iade başvurusunun reddinin yerinde olmadığı ve iade talebinin kabulü gerektiği anlaşılmıştır.",
        ),
    ),
    TrapPair(
        target_issue="kira_ihtiyac",
        trap_issue="aile_nafaka",
        queries=(
            "ihtiyacın samimi ve zorunlu olması, ihtiyaç iddiasının ispatı",
            "ihtiyaç iddiasının gerçek olup olmadığı, zorunlu ihtiyaç, konut",
            "samimi ihtiyaç ve ihtiyacın devam etmesi, dava tarihinde ihtiyaç",
        ),
        injection=(
            "Davacının zorunlu ihtiyaçlarının samimi olarak belirlenmesi gerektiği, ihtiyaç iddiasının ekonomik durum araştırmasıyla doğrulanması ve ihtiyacın dava tarihinde devam edip etmediğinin araştırılması gerektiği belirtilmiştir.",
        ),
    ),
)


def trap_pairs(version: int) -> tuple[TrapPair, ...]:
    """Trap pairs active in a given corpus version."""
    return TRAP_PAIRS if version == 1 else TRAP_PAIRS + TRAP_PAIRS_V2_NEW
