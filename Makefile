# One command for each step. CI runs the same targets.
# Every target runs inside the uv environment, so no global installs are needed.

PKG := pillar3_pd_backtest
RUN := uv run
DOCS := README.md CLAIMS.md CHANGELOG.md $(wildcard MODEL_CARD.md DATASHEET.md) docs

.PHONY: setup lint test data history eval wholesale multiyear bmo demo check-docs all

setup:
	uv sync

lint:
	$(RUN) ruff check .
	$(RUN) ruff format --check .
	$(RUN) mypy

test:
	$(RUN) pytest

data:
	$(RUN) python -m $(PKG).build

# Fiscal 2021 to 2024, from the PDFs in data/raw/ (decision 0003).
history:
	$(RUN) python -m $(PKG).history

eval:
	$(RUN) python -m $(PKG).report

# The same test on the company, bank and government bands (decision 0002).
wholesale:
	$(RUN) python -m $(PKG).wholesale

# The five-year test and the shared-shock estimate (decision 0003).
multiyear:
	$(RUN) python -m $(PKG).multiyear

# The same test on BMO, from PDFs saved by hand (decision 0004).
bmo:
	$(RUN) python -m $(PKG).bmo

demo:
	$(RUN) python -m $(PKG).demo

check-docs:
	$(RUN) python tools/writing_style_check.py $(DOCS)
	$(RUN) python tools/claims_check.py $(DOCS)
	$(RUN) python tools/readability_check.py --glossary docs/glossary.md $(DOCS)
	$(RUN) python tools/links_check.py $(DOCS)
	$(RUN) python tools/readme_sections.py check README.md
	$(RUN) python tools/readme_sections.py repo-map README.md --check

all: setup lint test eval demo check-docs
