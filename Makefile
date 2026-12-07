.PHONY: env all test

ENV = proj03

# Analysis notebooks (01-, 02-, ...) run first; main and contributions read their outputs.
NOTEBOOKS = $(sort $(wildcard [0-9][0-9]-*.ipynb)) $(wildcard main.ipynb contributions.ipynb)

# Create the environment, or update it (and drop removed packages) if it already exists.
env:
	@if conda env list | grep -qE '^$(ENV) '; then \
		conda env update -n $(ENV) -f environment.yml --prune; \
	else \
		conda env create -f environment.yml; \
	fi

# Execute every notebook in place, stopping at the first error.
all:
	@for nb in $(NOTEBOOKS); do \
		echo "Running $$nb"; \
		jupyter nbconvert --to notebook --execute --inplace "$$nb" || exit 1; \
	done

test:
	pytest

# Raw data: committed snapshots from the BPD Transparency Hub. Delete a file to re-download it.
HUB = https://hub.arcgis.com/api/download/v1/items
DATA = data/calls.csv.gz data/cases.csv.gz data/stops.csv.gz data/collisions.csv.gz

.PHONY: data
data: $(DATA)

data/calls.csv.gz:
	curl -sSfL -o $@.tmp "$(HUB)/3be134af40954e19a3d308779a65f175/csv?layers=0" && gzip -nc $@.tmp > $@ && rm $@.tmp
data/cases.csv.gz:
	curl -sSfL -o $@.tmp "$(HUB)/4f77ec668f354c24aeabc101cfc23e35/csv?layers=0" && gzip -nc $@.tmp > $@ && rm $@.tmp
data/collisions.csv.gz:
	curl -sSfL -o $@.tmp "$(HUB)/fcb1720b81844fed9d2212ffe2f35c74/csv?layers=0" && gzip -nc $@.tmp > $@ && rm $@.tmp
data/stops.csv.gz:
	curl -sSfL -o $@.tmp "https://www.arcgis.com/sharing/rest/content/items/078f7d987228453ca30cf7a99311d8de/data" && gzip -nc $@.tmp > $@ && rm $@.tmp
