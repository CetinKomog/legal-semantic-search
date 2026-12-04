Blinded judging run – created 2026-11-22T22:37:13

SEND TO THE LAWYER (folder for_lawyer/):
  degerlendirme_formu.xlsx  (or degerlendirme_formu.docx, if Word is preferred – fill only one of them)
  belgeler.docx             (full texts, looked up by Belge Kodu)

DO NOT SEND: key/key.json – it says which system found which document and would unblind the judging.

After the sheet comes back, save it next to this file and run:
  .\.venv\Scripts\python.exe scripts\score_judgments.py --run data\judging\expert_queries_top5__v2 --sheet <filled .xlsx or .docx>

WITHDRAWN on 2026-11-22: amendment A3 removed; the active package is data/judging/expert_queries__v2. Never sent, no grades.
