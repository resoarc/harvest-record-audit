# Harvest record audit

An existing declarative typed-record comparison module from ResoArc Harvest. Compares baseline and candidate JSON records by ID, detects missing, added and changed fields, and highlights protected records. No executable expressions are accepted in the specification.

Python 3.10+, standard library only.

    python -m unittest -v
    python declarative_record_audit.py spec.json baseline.json candidate.json protected.json

See the synthetic unit tests for schema examples. Exit codes: 0 no review required, 1 review required, 2 invalid input or usage. A clean comparison does not establish completeness, provenance, correctness, or publication approval. This is not the full Harvest system. Use only authorized local data; outputs may contain record IDs.

Research report (unreviewed preprint): https://github.com/resoarc/harvest-research/blob/main/HARVEST_JA.md

AI-assisted development. No open-source license is assigned to this preview yet.

https://resoarc.com/
