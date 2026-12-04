# Circularity check – lay-language queries (v1, SYNTHETIC)

The lay-language (`lexical_gap`) queries were written by the same generator/author as the documents. The generator only forbids the issue's hand-picked legal `key_terms`; this check measures how much other distinctive document vocabulary still appears in the queries.

Leaked cue = query stem present in ≥ 50% of the query's relevant documents and in ≤ 5% of all other documents (5-character stems, stopwords removed).

| group | queries | content stems / query | share of stems found in a relevant doc | queries with ≥ 1 leaked cue | leaked cues / query |
|---|---|---|---|---|---|
| none | 73 | 8.4 | 0.88 | 0.97 | 2.95 |
| lexical_gap | 25 | 13.2 | 0.30 | 0.72 | 1.00 |
| lexical_trap | 18 | 7.8 | 0.82 | 0.72 | 1.06 |

Most frequent leaked cues in lexical_gap queries: `cikar` (1), `aksam` (1), `saatl` (1), `noter` (1), `evlen` (1), `iki` (1), `gecim` (1), `cocug` (1), `isikt` (1), `kalic` (1), `arkad` (1), `ayind` (1), `adi` (1), `finan` (1), `durdu` (1).

Examples (lexical_gap queries with the most leaked cues):

- `syn-q-0074` – Borcum yüzünden evime ve emekli aylığıma el konulmak isteniyor, oturduğum başka yer yok. Bunu durdurabilir miyim? → cues: emekl, konul, oturd
- `syn-q-0014` – Her gün akşam dokuza kadar çalıştırıldım, cumartesileri de gittim ama ekstra saatlerin parasını hiç vermediler. → cues: aksam, saatl
- `syn-q-0046` – Motorla giderken bir araba ışıkta durmadı, bacağım kalıcı olarak hasar gördü ve eskisi gibi çalışamıyorum. Kaskım yoktu diye alacağım para düşer mi? → cues: isikt, kalic
- `syn-q-0058` – Ev almak için finans kuruluşundan borç aldım, bir sürü kalem adı altında benden ekstra para kestiler. Bunları geri alabilir miyim? → cues: adi, finan
- `syn-q-0078` – Dükkânıma gece biri girip çekmecedeki paraları alıp kaçtı. Yakalanan kişi parayı geri öderse cezası hafifler mi? → cues: alip, gece
- `syn-q-0082` – Biri arayıp bankadan aradığını söyledi, hesabım tehlikedeymiş, parayı başka hesaba atmamı istedi. Kandırıldım, bu kişi nasıl bir ceza alır? → cues: aradi, soyle

Interpretation and limits: see `reports/discussion.md` (Limits → circularity). A stem count cannot detect the deeper form of circularity: the same author chose which facts a lay query mentions and which facts the documents contain.
