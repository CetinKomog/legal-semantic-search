# Web UI search latency (SYNTHETIC corpus)

- 110 v2 test queries, 3 repeats each, sequential HTTP requests from one client after a warm-up pass; endpoint `/api/search?mode=hybrid&k=10` on 127.0.0.1.
- Includes HTTP, query encoding (e5-small), BM25, dense search, RRF, filtering and snippet highlighting; excludes one-time model and index loading.
- CPU: Intel64 Family 6 Model 165 Stepping 2, GenuineIntel; Python 3.13.7. Produced by `scripts/bench_webui.py`.

| condition | requests | median ms | p90 ms | mean ms | max ms |
|---|---|---|---|---|---|
| no_filter | 330 | 45.4 | 53.8 | 46.4 | 73.8 |
| filter_chamber_type_Hukuk | 330 | 44.4 | 52.7 | 45.7 | 162.2 |
