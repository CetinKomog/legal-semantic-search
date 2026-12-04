"""Boilerplate and surface noise that make synthetic decisions look like real ones.

Real Yargıtay texts are dominated by procedural boilerplate that is nearly identical
across unrelated cases; this is exactly what makes naive lexical and dense retrieval
harder, so it is reproduced here on purpose.
"""

from __future__ import annotations

import numpy as np

CIVIL_INTRO = (
    "Taraflar arasındaki davanın yapılan yargılaması sonunda ilk derece mahkemesince verilen karara karşı süresi içinde istinaf yoluna başvurulmuş, Bölge Adliye Mahkemesince başvurunun esastan reddine karar verilmiş, bu karar taraf vekilleri tarafından temyiz edilmekle, dosya incelendi, gereği düşünüldü:",
    "Yukarıda tarih ve numarası yazılı hükmün Yargıtayca incelenmesi taraf vekillerince istenilmekle, temyiz dilekçesinin süresinde verildiği anlaşıldıktan sonra dosya içerisindeki bütün belgeler okunup incelendi, gereği konuşulup düşünüldü:",
    "Mahalli mahkemece verilen hükmün süresi içinde temyiz edilmesi üzerine, Tetkik Hâkiminin raporu dinlendi, dosyadaki belgeler okundu, gereği düşünüldü:",
)

CRIMINAL_INTRO = (
    "Yerel mahkemece verilen hükmün süresi içinde sanık müdafii ve katılan vekili tarafından temyiz edilmesi üzerine dosya incelendi, gereği düşünüldü:",
    "Bölge Adliye Mahkemesi Ceza Dairesince verilen karar sanık ve müdafii tarafından temyiz edilmekle, temyiz isteminin süresinde olduğu anlaşılarak dosya görüşüldü:",
)

CIVIL_BOILERPLATE = (
    "Mahkemece, tarafların gösterdiği deliller toplanmış, tanıklar dinlenmiş, bilirkişi raporu alınmıştır.",
    "Davalıya dava dilekçesinin Tebligat Kanunu'nun 21. maddesi uyarınca tebliğ edildiği, tebligat parçasında muhtara bildirim yapıldığına ilişkin şerhin bulunduğu görülmüştür.",
    "Davacı vekili, duruşmaya mazeret dilekçesi göndermiş, mazeretin kabulüne karar verilerek duruşma ertelenmiştir.",
    "Dosyanın UYAP sisteminde yapılan incelemesinde, aynı taraflar arasında görülen {city} {n}. Asliye Hukuk Mahkemesinin {esas} esas sayılı dosyasının derdest olduğu anlaşılmış, ancak birleştirme talebi reddedilmiştir.",
    "Bilirkişi ücretine ilişkin itiraz, ücretin bilirkişilik tarifesine uygun belirlendiği gerekçesiyle reddedilmiştir.",
    "Davalı vekilinin zamanaşımı def'i yönünden yapılan incelemede, dava tarihi itibarıyla zamanaşımı süresinin dolmadığı anlaşılmıştır.",
    "Hükmün açıklanması sırasında taraf vekillerinin hazır bulunduğu, kararın yüze karşı verildiği tutanaktan anlaşılmaktadır.",
    "[[HMK 297]] uyarınca hükmün sonuç kısmında taraflara yüklenen borç ve tanınan hakların sıra numarası altında açık, şüphe ve tereddüt doğurmayacak şekilde gösterilmesi gerekir.",
    "Dosya kapsamında mevcut bulunan bilirkişi ek raporunun taraflara tebliğ edildiği, taraf vekillerinin ek rapora karşı beyanda bulunmadığı görülmüştür.",
    "Davacı vekilinin ıslah dilekçesi ile talep miktarını artırdığı, ıslah harcının yatırıldığı anlaşılmaktadır.",
    "Davalı vekilinin cevap süresinin uzatılması talebi kabul edilmiş, cevap dilekçesi süresi içinde sunulmuştur.",
    "Mahkemece ön inceleme duruşmasında tarafların uyuşmazlık noktaları tespit edilmiş, sulh olanakları değerlendirilmiş ancak taraflar sulh olmadıklarını beyan etmişlerdir.",
)

CRIMINAL_BOILERPLATE = (
    "Sanık hakkında kurulan hükümde, [[CMK 231]] uyarınca hükmün açıklanmasının geri bırakılmasına yer olmadığına dair gerekçenin yasal ve yeterli olduğu anlaşılmıştır.",
    "Sanığın adli sicil kaydında kesinleşmiş başka mahkûmiyetinin bulunduğu, tekerrüre esas alınabilecek nitelikte olup olmadığının ayrıca değerlendirilmesi gerektiği görülmüştür.",
    "Duruşmada hazır bulunan tanıkların yeminli beyanları alınmış, sanık ve müdafii tanık beyanlarına karşı diyecekleri olmadığını bildirmişlerdir.",
    "Katılan vekilinin vekâlet ücretine ilişkin temyiz itirazı, Avukatlık Asgari Ücret Tarifesinin ilgili hükümleri dikkate alınarak değerlendirilmiştir.",
    "Sanığa yüklenen suçun yasal unsurları ile ilgili olarak iddianame ve esas hakkındaki mütalaada yapılan nitelendirmenin hükümde benimsendiği görülmüştür.",
    "[[TCK 62]] uyarınca sanığın geçmişi, sosyal ilişkileri, fiilden sonraki ve yargılama sürecindeki davranışları gözetilerek takdiri indirim uygulanmasına karar verilmiştir.",
    "Olay yeri inceleme raporu, kamera kayıtlarına ilişkin tespit tutanağı ve teşhis tutanağı dosya arasında mevcuttur.",
)

CIVIL_CLOSING = (
    "Dosyadaki yazılara, kararın dayandığı delillerle gerektirici sebeplere ve özellikle delillerin takdirinde bir isabetsizlik bulunmamasına göre yerinde görülmeyen diğer temyiz itirazlarının reddi gerekir.",
    "Peşin alınan harcın onanan hükme göre alınması gereken harçtan mahsubu ile eksik kalan {small} TL harcın temyiz edenden alınmasına,",
    "Davacı kendisini vekil ile temsil ettirdiğinden, karar tarihinde yürürlükte olan Avukatlık Asgari Ücret Tarifesi uyarınca hesaplanan vekâlet ücretinin davalıdan alınarak davacıya verilmesine,",
    "Dosyanın ilk derece mahkemesine, kararın bir örneğinin Bölge Adliye Mahkemesine gönderilmesine,",
)

CRIMINAL_CLOSING = (
    "Sair temyiz itirazlarının reddine,",
    "Dosyanın mahalline gönderilmek üzere Yargıtay Cumhuriyet Başsavcılığına tevdiine,",
    "Yargıtay Cumhuriyet Başsavcılığının tebliğnamesine uygun olarak,",
)

CIVIL_OUTCOMES = {
    "onama": "Yukarıda açıklanan nedenlerle temyiz olunan kararın ONANMASINA, {date} tarihinde oy birliğiyle karar verildi.",
    "bozma": "Yukarıda açıklanan nedenlerle temyiz olunan kararın BOZULMASINA, peşin alınan harcın istek halinde iadesine, {date} tarihinde oy birliğiyle karar verildi.",
    "kismen_bozma": "Açıklanan nedenlerle hükmün yukarıda belirtilen yönden BOZULMASINA, diğer yönlerden ONANMASINA, {date} tarihinde oy çokluğuyla karar verildi.",
}

CRIMINAL_OUTCOMES = {
    "onama": "Hükmün tebliğnameye uygun olarak ONANMASINA, {date} tarihinde oy birliğiyle karar verildi.",
    "bozma": "Hükmün açıklanan nedenlerle BOZULMASINA, {date} tarihinde oy birliğiyle karar verildi.",
    "duzelterek_onama": "Hükmün düzeltilerek ONANMASINA, {date} tarihinde oy birliğiyle karar verildi.",
}

FIRST_INSTANCE_RULINGS_CIVIL = (
    "İlk derece mahkemesince, toplanan deliller ve bilirkişi raporuna dayanılarak davanın kabulüne karar verilmiştir.",
    "İlk derece mahkemesince, iddianın ispatlanamadığı gerekçesiyle davanın reddine karar verilmiştir.",
    "Mahkemece davanın kısmen kabulü ile fazlaya ilişkin talebin reddine karar verilmiştir.",
)

FIRST_INSTANCE_RULINGS_CRIMINAL = (
    "Yerel mahkemece sanığın atılı suçtan mahkûmiyetine karar verilmiştir.",
    "Mahkemece sanığın mahkûmiyetine, hükmolunan cezanın ertelenmesine yer olmadığına karar verilmiş, hüküm sanık müdafii tarafından temyiz edilmiştir.",
)

# Extra numbers-heavy paragraphs (expert report excerpts) used in long documents.
CIVIL_LONG_FILLER = (
    "Bilirkişi raporunda, dava dilekçesinde talep edilen kalemler ayrı ayrı incelenmiş; birinci kalem yönünden {amount} TL, ikinci kalem yönünden {small} TL hesaplandığı, faiz başlangıcı olarak dava tarihinin esas alındığı, hesaplamanın {date} tarihli verilere göre yapıldığı belirtilmiştir. Ek raporda ise itirazlar doğrultusunda yeniden hesaplama yapılmış ve önceki rapordaki maddi hataların düzeltildiği bildirilmiştir.",
    "Taraf vekillerinin bilirkişi raporuna itirazları üzerine mahkemece yeni bir bilirkişi heyetinden rapor alınmış, heyet raporunda önceki raporla çelişen hususların gerekçeleriyle açıklandığı, ancak bazı kalemler yönünden tarafların sunduğu belgelerin yetersiz olduğu tespit edilmiştir.",
    "Mahkemece ilgili kurumlara müzekkere yazılmış, gelen cevabi yazılar dosya arasına alınmış, {city} ilinde bulunan kayıtların da celbine karar verilmiş, ancak bir kısım kayıtların arşivde bulunamadığı bildirilmiştir.",
)

CRIMINAL_LONG_FILLER = (
    "Dosya kapsamında mevcut tanık beyanları, kolluk tutanakları ve bilirkişi raporları birlikte değerlendirildiğinde, sanığın aşamalardaki savunmalarının birbiriyle çeliştiği, ilk ifadesinde olay yerinde bulunmadığını beyan eden sanığın kovuşturma aşamasında olay yerinde bulunduğunu kabul ettiği görülmüştür.",
    "Sanık hakkında düzenlenen sosyal inceleme raporu, nüfus kayıt örneği ve adli sicil kaydı dosyaya celbedilmiş; sanığın {city} ilinde ikamet ettiği, düzenli bir işinin bulunmadığı anlaşılmıştır.",
)

CIVIL_ACTORS = ("davacı vekili", "davalı vekili", "taraf vekilleri", "davacı asil", "davalı asil")
CIVIL_ACTIONS = (
    "delil listesini sunduğunu bildirmiş", "tanıklarının dinlenmesini talep etmiş",
    "bilirkişi raporuna karşı beyan dilekçesi vermiş", "mahallinde keşif yapılmasını istemiş",
    "beyanda bulunmak üzere ek süre talep etmiş", "dosyanın yeniden bilirkişiye tevdiini istemiş",
    "önceki beyanlarını tekrarlamış", "duruşmaya katılmamış ve mazeret bildirmiş",
    "ilgili kurumlara müzekkere yazılmasını talep etmiş", "sulh görüşmelerinin sonuçsuz kaldığını bildirmiş",
    "ıslah dilekçesi sunacağını beyan etmiş", "karşı tarafın delillerine itiraz etmiş",
)
CRIMINAL_ACTORS = ("sanık müdafii", "katılan vekili", "Cumhuriyet savcısı", "sanık", "katılan")
CRIMINAL_ACTIONS = (
    "esas hakkındaki mütalaasını açıklamış", "savunma için ek süre istemiş",
    "tanıkların yeniden dinlenmesini talep etmiş", "kamera kayıtlarının incelenmesini istemiş",
    "önceki beyanlarını tekrar etmiş", "sanığın sosyal ve ekonomik durumunun araştırılmasını istemiş",
    "davaya katılma talebinde bulunmuş", "bilirkişi raporuna itiraz etmiş",
    "olay yerinde keşif yapılmasını talep etmiş", "hükmün açıklanmasının geri bırakılmasını istemiş",
)
CIVIL_WITNESS_ROLES = ("Davacı tanığı", "Davalı tanığı", "Dinlenen tanık")
CIVIL_WITNESS_FRAGMENTS = (
    "tarafları {years} yıldır tanıdığını", "olayların bir kısmını bizzat gördüğünü",
    "bir kısım hususları davacıdan duyduğunu", "taraflar arasında daha önce de anlaşmazlık yaşandığını",
    "kesin tarih veremediğini", "davalının iddialarını doğrulamadığını",
    "olay tarihinde {city} ilinde bulunduğunu", "taraflardan biriyle akrabalık ilişkisinin bulunduğunu",
    "davalının beyanlarının gerçeği yansıtmadığını düşündüğünü", "başka bir bilgisinin olmadığını",
)
CRIMINAL_WITNESS_ROLES = ("Tanık", "Katılan", "Görgü tanığı", "Kolluk görevlisi tanık")
CRIMINAL_WITNESS_FRAGMENTS = (
    "olay saatinde bölgede bulunduğunu", "sanığı daha önce tanımadığını",
    "teşhis işleminde tereddüt yaşadığını", "olaydan sonra kolluğa haber verdiğini",
    "olayı uzaktan gördüğünü", "kollukta verdiği ifadenin doğru olduğunu",
    "olay yerinde {city} plakalı bir araç gördüğünü", "sanığın olaydan sonra bölgeden uzaklaştığını",
    "başka bir bilgisinin olmadığını",
)
CIVIL_RESTATE_PREFIXES = (
    "İlk derece mahkemesinin gerekçesinde özetle; ", "Davalı vekili istinaf dilekçesinde; ",
    "Davacı vekili temyiz dilekçesinde; ", "Bölge Adliye Mahkemesince verilen kararda özetle; ",
    "Cevaba cevap dilekçesinde; ",
)
CRIMINAL_RESTATE_PREFIXES = (
    "Yerel mahkemenin gerekçesinde özetle; ", "Sanık müdafii temyiz dilekçesinde; ",
    "Bölge Adliye Mahkemesi Ceza Dairesince verilen kararda özetle; ", "Tebliğnamede; ",
)

REPEAT_PREFIXES = (
    "Bölge Adliye Mahkemesince yapılan istinaf incelemesinde özetle; ",
    "İstinaf başvurusunda da aynı hususlar tekrar edilerek; ",
    "Temyiz dilekçesinde, ",
)

_TR_ASCII = str.maketrans("çğıöşüâîûÇĞİÖŞÜÂÎÛ", "cgiosuaiuCGIOSUAIU")


def strip_diacritics(text: str) -> str:
    """Remove Turkish diacritics, as in old database exports and some PDFs."""
    return text.translate(_TR_ASCII)


def tr_lower(text: str) -> str:
    """Lowercase with Turkish dotted/dotless i rules."""
    return text.replace("I", "ı").replace("İ", "i").lower()


def tr_upper(text: str) -> str:
    """Uppercase with Turkish dotted/dotless i rules."""
    return text.replace("i", "İ").replace("ı", "I").upper()


def lower_first(text: str) -> str:
    """Lowercase only the first character (Turkish-aware)."""
    return tr_lower(text[:1]) + text[1:]


def hyphenate_randomly(text: str, rng: np.random.Generator, rate: float = 0.01) -> str:
    """Insert PDF-style line-break hyphenation into a small fraction of long words."""
    words = text.split(" ")
    for i, w in enumerate(words):
        if len(w) > 8 and w.isalpha() and rng.random() < rate:
            cut = int(rng.integers(3, len(w) - 3))
            words[i] = w[:cut] + "-\n" + w[cut:]
    return " ".join(words)


def pick(rng: np.random.Generator, options: tuple[str, ...] | list[str]) -> str:
    """Choose one element uniformly at random."""
    return options[int(rng.integers(len(options)))]
