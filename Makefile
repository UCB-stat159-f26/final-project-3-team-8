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
