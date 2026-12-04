# Circularity check – lay-language queries (v2, SYNTHETIC)

The lay-language (`lexical_gap`) queries were written by the same generator/author as the documents. The generator only forbids the issue's hand-picked legal `key_terms`; this check measures how much other distinctive document vocabulary still appears in the queries.

Leaked cue = query stem present in ≥ 50% of the query's relevant documents and in ≤ 5% of all other documents (5-character stems, stopwords removed).

| group | queries | content stems / query | share of stems found in a relevant doc | queries with ≥ 1 leaked cue | leaked cues / query |
|---|---|---|---|---|---|
| none | 73 | 8.4 | 0.88 | 0.99 | 2.89 |
| lexical_gap | 49 | 12.4 | 0.34 | 0.71 | 1.14 |
| lexical_trap | 36 | 7.2 | 0.84 | 0.72 | 0.83 |

Most frequent leaked cues in lexical_gap queries: `emekl` (3), `cikar` (2), `adi` (2), `isted` (2), `durdu` (2), `borcu` (2), `alip` (2), `inter` (2), `aksam` (1), `saatl` (1), `noter` (1), `evlen` (1), `iki` (1), `gecim` (1), `cocug` (1).

Examples (lexical_gap queries with the most leaked cues):

- `syn-q-0135` – Apartmanın girişinden bisikletimi biri alıp götürmüş, kameradan kim olduğu belli; nasıl bir ceza alır? → cues: alip, apart, bisik, giris, gotur
- `syn-q-0131` – İnternetten aldığım ayakkabıyı denedim, olmadı; beş gün sonra geri yollamak istedim ama satıcı parayı vermiyor. → cues: gun, inter, isted, satic
- `syn-q-0074` – Borcum yüzünden evime ve emekli aylığıma el konulmak isteniyor, oturduğum başka yer yok. Bunu durdurabilir miyim? → cues: emekl, konul, oturd
- `syn-q-0126` – Eşim trafikte bir kamyonun çarpmasıyla hayatını kaybetti, evin geçimini o sağlıyordu; ben ve çocuklar ne talep edebiliriz? → cues: cocuk, hayat, kaybe
- `syn-q-0014` – Her gün akşam dokuza kadar çalıştırıldım, cumartesileri de gittim ama ekstra saatlerin parasını hiç vermediler. → cues: aksam, saatl
- `syn-q-0046` – Motorla giderken bir araba ışıkta durmadı, bacağım kalıcı olarak hasar gördü ve eskisi gibi çalışamıyorum. Kaskım yoktu diye alacağım para düşer mi? → cues: isikt, kalic

Interpretation and limits: see `reports/discussion.md` (Limits → circularity). A stem count cannot detect the deeper form of circularity: the same author chose which facts a lay query mentions and which facts the documents contain.
