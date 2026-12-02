PYTHON ?= $(if $(wildcard .venv/bin/python),.venv/bin/python,python3)
export MPLCONFIGDIR := $(CURDIR)/.cache/matplotlib
OWN_CODE := scripts tests collection/extract_google.py collection/reference_extracts.py collection/movielens.py collection/reelviews.py collection/letterboxd.py collection/google_evidence.py collection/movielens_tastes.py
.PHONY: refresh-letterboxd refresh-reelviews restore analysis manuscript paper lint test check ci-docker
restore:
	python3 -m venv .venv
	.venv/bin/python -m pip install -r requirements.txt
refresh-letterboxd:
	$(PYTHON) collection/letterboxd.py $(if $(LETTERBOXD_FILE),"$(LETTERBOXD_FILE)")
	$(MAKE) paper
refresh-reelviews:
	$(PYTHON) collection/reelviews.py $(if $(REELVIEWS_ARCHIVE),"$(REELVIEWS_ARCHIVE)")
	$(MAKE) paper
analysis:
	$(PYTHON) scripts/01_prepare_data.py
	$(PYTHON) scripts/02_estimate.py
	$(PYTHON) scripts/audience_scores.py
	$(PYTHON) scripts/rating_agreement.py
	$(PYTHON) scripts/03_figures.py
	$(PYTHON) scripts/04_report.py
manuscript:
	cd ms && latexmk -xelatex -halt-on-error -interaction=nonstopmode main.tex
paper: analysis
	$(MAKE) manuscript
lint:
	$(PYTHON) -m black --check $(OWN_CODE)
	$(PYTHON) -m isort --profile black --check-only $(OWN_CODE)
	$(PYTHON) -m flake8 --max-line-length=88 --extend-ignore=E203 $(OWN_CODE)
test:
	$(PYTHON) -m unittest discover -s tests
check: paper lint test
ci-docker:
	docker run --rm -v "$(CURDIR):/inputs:ro" python:3.13-slim sh -ec 'mkdir /work && cd /inputs && tar --exclude=.git --exclude=.venv --exclude=.cache -cf - . | tar -xf - -C /work && cd /work && pip -q install -r requirements.txt && python scripts/01_prepare_data.py && python scripts/02_estimate.py && python scripts/audience_scores.py && python scripts/rating_agreement.py && python scripts/03_figures.py && python scripts/04_report.py && python -m unittest discover -s tests && python -m black --check $(OWN_CODE) && python -m isort --profile black --check-only $(OWN_CODE) && python -m flake8 --max-line-length=88 --extend-ignore=E203 $(OWN_CODE)'
