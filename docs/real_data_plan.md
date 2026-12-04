# Real data plan (Phase 2) – research only

> **Status: research note, nothing downloaded.** No court decision was downloaded, scraped or
> processed. Only the public landing pages and the legislation texts listed below were read
> (2026-11-03). **This is not legal advice.** The terms and legal points below must be confirmed
> in writing (university, data source, a lawyer) before any real data is used.
>
> Labels: **[verified]** = read on the official page or the official legislation text, with URL;
> **[unverified]** = from secondary sources or my own knowledge, not confirmed.

## 1. Candidate sources

| Source | Content | Terms of use found on the site | Status |
|---|---|---|---|
| Yargıtay Karar Arama – https://karararama.yargitay.gov.tr/ | Court of Cassation decisions, free web search | Landing page shows only "2022 © Yargıtay Bilgi İşlem Müdürlüğü". No terms of use, reuse, automated-access or KVKK text was visible. A help panel exists; its content could not be read. | **[verified]** that nothing is stated on the landing page; actual terms **[unverified]** |
| UYAP Emsal Karar Arama – https://emsal.uyap.gov.tr/ | Precedents incl. regional appeal courts (BAM); links to Yargıtay and Danıştay search | Only "2022 © Adalet Bakanlığı Bilgi İşlem Genel Müdürlüğü"; help is an image. No terms found. | same as above |
| Danıştay Karar Arama – https://karararama.danistay.gov.tr/ | Council of State decisions (page shows "424021 ADET DOKÜMAN") | No terms, copyright or privacy text in the page content. | same as above |
| Anayasa Mahkemesi Kararlar Bilgi Bankası – https://kararlarbilgibankasi.anayasa.gov.tr/ | Constitutional Court individual-application decisions | Page did not render without JavaScript; no terms could be read. | **[unverified]** |
| Yargıtay İçtihat Merkezi – https://www.yargitayictihatmerkezi.gov.tr/kararArama | Linked from the Yargıtay page | Could not be fetched (TLS certificate error). | **[unverified]** |
| Mevzuat Bilgi Sistemi – https://www.mevzuat.gov.tr/ (legislation) | Consolidated laws, regulations | Footer: "Tüm Hakları Saklıdır. Gizlilik, Kullanım ve Telif Hakları bildiriminde belirtilen kurallar çerçevesinde hizmet sunulmaktadır." The referenced notice itself was not linked/visible. "Hakkımızda" says the system is run under the Presidency's Hukuk ve Mevzuat Genel Müdürlüğü and is free without subscription. | **[verified]** footer text; the notice's content **[unverified]** |
| Resmî Gazete – https://www.resmigazete.gov.tr/ | Official gazette (authoritative legislation) | Not checked. | **[unverified]** |
| ECHR HUDOC (judgments vs Türkiye, some Turkish translations) – https://www.echr.coe.int/copyright-and-disclaimer | | "may be reproduced provided the source is acknowledged (© ECHR-CEDH)"; free of charge, for private use or information/education; "in particular for commercial use, must request prior written permission". | **[verified]** |
| Existing research datasets, e.g. `Turkish-NLI/legal_nli_TR_V1` (Hugging Face, listed as Apache-2.0, built by scraping ~33k commercial-court rulings, summaries only), `incidelen/TLNER` (NER, Yargıtay/Danıştay), HukukBERT corpus (arXiv 2604.04790, 19 GB, source licence not stated on the abstract page) | | A dataset's licence field covers the dataset author's contribution; it does not prove the original texts may be redistributed or used commercially. | **[unverified]** (seen via search results only) |

Not checked yet: robots.txt and any rate limits of the search sites; commercial databases
(Lexpera, Kazancı, etc.), which are subscription products with their own contracts and are not
candidates for a free academic sample.

## 2. Legal framework (read from the official texts)

**Copyright – FSEK (Law 5846) Art. 31 [verified]** (https://www.mevzuat.gov.tr/MevzuatMetin/1.3.5846.pdf):
> "Resmen yayımlanan veya ilan olunan kanun, Cumhurbaşkanlığı kararnamesi, yönetmelik, tebliğ, genelge
> ve kazai kararların çoğaltılması, yayılması, işlenmesi veya her hangi bir suretle bunlardan
> faydalanma serbesttir."

So the decision *texts* are free to reproduce and process. **[unverified]** whether this also covers the
*database* (selection, arrangement, headnotes, metadata) of a portal, whether a sui-generis database
right or a site's own terms restrict bulk/automated collection, and whether "resmen yayımlanan"
covers every decision on the portals. These are exactly the questions to put in writing.

**Personal data – KVKK (Law 6698) [verified]** (https://www.mevzuat.gov.tr/MevzuatMetin/1.5.6698.pdf):
- Art. 3(1)(d): personal data = "Kimliği belirli veya belirlenebilir gerçek kişiye ilişkin her türlü
  bilgi". Art. 3(1)(b): anonymization = data that cannot be linked to an identified or identifiable
  person "başka verilerle eşleştirilerek dahi".
- Art. 6(1): special categories include health, sexual life, religion, union membership,
  **"ceza mahkûmiyeti ve güvenlik tedbirleriyle ilgili veriler"**, biometric and genetic data;
  Art. 6(3): processing them is prohibited except under listed conditions. Criminal, family
  (health, sexual life) and labour (union) decisions are therefore the most sensitive.
- Art. 28(1)(b): the Law does not apply to processing "resmi istatistik ile anonim hâle getirilmek
  suretiyle araştırma, planlama ve istatistik gibi amaçlarla".
  Art. 28(1)(c): nor to processing for "bilimsel amaçlarla", provided it does not violate privacy or
  personality rights or constitute a crime. Art. 28(1)(d): processing by judicial authorities in
  proceedings (this covers the courts, not us).
- Regulation on deletion/destruction/anonymization, Art. 10 [verified]
  (https://www.kvkk.gov.tr/Icerik/5441/KISISEL-VERILERIN-SILINMESI-YOK-EDILMESI-VEYA-ANONIM-HALE-GETIRILMESI-HAKKINDA-YONETMELIK):
  anonymization must hold even against reversal or record-matching techniques; the controller
  must take all technical and administrative measures. No specific technique is prescribed.

**[unverified]** Secondary sources state that Yargıtay publishes decisions after removing personal
data, and an icra/iflas publication regulation describes an anonymization office and the Tasnif
Kurulu. A secondary source also argues that reducing names to initials is not always sufficient.
I could not read an official anonymization directive for the search portals.

## 3. Academic vs commercial use

| Question | Academic prototype (thesis / presentation) | Commercial product (company) |
|---|---|---|
| Copyright on decision texts | FSEK 31 suggests free use [verified text]; still cite the source | Same text applies, but database/terms questions matter much more: get written confirmation or a data agreement **[unverified]** |
| Automated collection | Avoid; use manual, small, documented selection or an official channel | Needs explicit permission or an official data-access route (e.g. contacting the Yargıtay / Ministry IT departments) **[unverified that such a route exists]** |
| KVKK basis | Likely Art. 28(1)(b)/(c) (anonymized research / scientific purpose) **[interpretation, unverified]**; university ethics board approval advisable | Art. 28 research exceptions likely do not apply; a normal legal basis (Art. 5/6), VERBİS registration and a privacy notice may be needed **[unverified]** |
| Re-anonymization | Our own pass on top of the published text (names, TC numbers, addresses, plates, phone, IBAN), plus manual check | Same, plus a documented, audited procedure and data retention policy |
| Third-party datasets | Check each licence; prefer citing over redistributing | Licence must explicitly allow commercial use, and the original-text question remains |
| Models / embeddings | Local only (no external API) – already the project's design | Same; also consider whether embeddings of personal data are personal data **[unverified]** |

Recommended written questions before Phase 2: (1) university supervisor / ethics board on the KVKK
basis; (2) the source institution on bulk use and reuse terms; (3) a data-protection lawyer for the
commercial path.

## 4. Recommended minimal real sample (only after Çetin's approval)

- **Size:** 300–500 decisions. Small enough for manual handling and lawyer review; similar to the
  synthetic corpus (336), so the same protocol applies.
- **Source:** one source only first – Yargıtay Karar Arama, collected **manually** through the public
  interface (no scraping), every decision logged with its esas/karar number, date and URL.
- **Selection:** civil domains that match the synthetic catalogue and carry less special-category
  data: labour (severance, reinstatement, overtime), lease (eviction for non-payment / need, rent
  determination), contracts/commercial. **Exclude criminal and family law** in the first sample
  (Art. 6: criminal convictions, health, sexual life). Spread over several years and chambers; include
  both BOZMA and ONAMA decisions and short procedural ones (to keep the length variation).
- **Anonymization:** automatic pass (regex/NER for names, TC kimlik numbers, addresses, plates,
  phone numbers, IBAN, company names of individuals) → manual review of every document → record
  what was removed. Store only in `data/raw/` (git-ignored), on Çetin's machine, never in git or any
  external service. Delete raw copies after anonymization if the plan says so.
- **Queries:** 20–30 queries written by a lawyer (the expert evaluator) **before seeing the sample**, from
  anonymous practice-like scenarios (`docs/query_writing_guide.md`), in the existing format
  (`docs/query_format.md`). Fix a dev/test split (e.g. 6–9 dev, the rest test) before running anything.
- **Relevance judgments (no labels exist on real data):** pool the top 10 of BM25, dense (e5-small)
  and the headline hybrid per query (≈ 15–25 unique documents per query), shuffle, hide the system
  names, and have the lawyer grade each 0 / 1 / 2 (not / partly / highly relevant). ≈ 20 × 20 = 400
  judgments; split across sessions. A second grader on a subset would allow an agreement estimate.
- **Metrics:** same as synthetic (nDCG@10, MRR, Recall@k on the judged pool) with bootstrap CIs; report
  separately from synthetic results, and state the pooling bias (unjudged documents are treated as
  non-relevant).
- **What it answers:** whether the lay-language gain of the hybrid survives on real text and
  independently written queries; whether BM25's near-ceiling on standard queries was a synthetic
  artifact.

## 5. Sources used

- https://karararama.yargitay.gov.tr/ (landing page, read 2026-11-03)
- https://emsal.uyap.gov.tr/
- https://karararama.danistay.gov.tr/
- https://kararlarbilgibankasi.anayasa.gov.tr/ (did not render)
- https://www.yargitayictihatmerkezi.gov.tr/kararArama (TLS error, not read)
- https://www.mevzuat.gov.tr/ and https://www.mevzuat.gov.tr/hakkimizda
- https://www.mevzuat.gov.tr/MevzuatMetin/1.3.5846.pdf (FSEK, Art. 31)
- https://www.mevzuat.gov.tr/MevzuatMetin/1.5.6698.pdf (KVKK, Arts. 3, 6, 28)
- https://www.kvkk.gov.tr/Icerik/5441/KISISEL-VERILERIN-SILINMESI-YOK-EDILMESI-VEYA-ANONIM-HALE-GETIRILMESI-HAKKINDA-YONETMELIK
- https://www.echr.coe.int/copyright-and-disclaimer
- Secondary, unverified: https://huggingface.co/datasets/Turkish-NLI/legal_nli_TR_V1 ,
  https://huggingface.co/datasets/incidelen/TLNER , https://arxiv.org/abs/2604.04790 ,
  https://hukukcularevi.com/bosanma-kararim-internette-gorunuyor-kararlarin-anonimlestirilmesi-kvkk-11-28-hmk-28-5651-9a-unutulma-hakki/ ,
  https://www.lexpera.com.tr/mevzuat/yonetmelikler/yargitaydan-verilen-icra-ve-iflas-islerine-ait-kararlarin-yayimlanmasina-dair-yonetmelik ,
  https://kadimhukuk.com.tr/makale/yargitay-karar-arama/
