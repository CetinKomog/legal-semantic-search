Blinded judging run – created 2026-11-22T22:09:47

SEND TO THE LAWYER (folder for_lawyer/):
  degerlendirme_formu.xlsx  (or degerlendirme_formu.docx, if Word is preferred – fill only one of them)
  belgeler.docx             (full texts, looked up by Belge Kodu)

DO NOT SEND: key/key.json – it says which system found which document and would unblind the judging.

After the sheet comes back, save it next to this file and run:
  .\.venv\Scripts\python.exe scripts\score_judgments.py --run data\judging\expert_queries__v2 --sheet <filled .xlsx or .docx>


REINSTATED on 2026-11-22: this is the active package again (A3 and the top-5 run were withdrawn before any grades).
