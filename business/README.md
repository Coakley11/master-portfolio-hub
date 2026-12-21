# Business demonstrations

Builds the fictional datasets, runs the real engines on them and writes the results the website shows. Everything here is synthetic.

1. `make_tables.py`, `make_documents.py` create the samples and the answer keys (`answer_keys/`). They were committed before any engine was run on them.
2. `run_tables.py`, `run_documents.py` run the engines and score them against the keys. Results go to `Portfolio Website/data/demos/`, downloads to `Portfolio Website/assets/demos/`.
3. `build_pages.py` writes the service, demo and industry pages.

The engines are private and are not copied into this repository. Point the scripts at an export of them:

- `CHECKER_SRC`: export of the Data Quality Checker (`git archive cd77949`), the folder that contains `src/`.
- `RDEA_SRC`: export of the document extraction engine's `src/` folder (`git archive 90e6258`). Only its generic, configurable extractor is used.
