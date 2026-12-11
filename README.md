[![Binder](https://mybinder.org/badge_logo.svg)](https://mybinder.org/v2/gh/UCB-stat159-f26/final-project-3-team-8/HEAD)

# Policing Berkeley in Time and Space

STAT 159/259 Final Project, Fall 2026, Team 8: Ju Ho Kim, Gwan Ho Kong, Andrew Kim

**Website:** https://ucb-stat159-f26.github.io/final-project-3-team-8/

## Motivation

The Berkeley Police Department (BPD) publishes several datasets on its [Transparency Hub](https://bpd-transparency-initiative-berkeleypd.hub.arcgis.com/search): calls for service, crime incidents, stops, and traffic collisions. BPD's own annual report mostly counts each dataset on its own. We ask questions that need the datasets together, or that look at patterns in time and place: when and where people call the police, what happened after the city started sending a mental health team, whether traffic enforcement goes where crashes happen, and how the university calendar relates to calls and crime near campus.

## Questions and answers

| | Question | Answer in one line | Notebook |
|---|---|---|---|
| Q1 | How do call volume and priority mix vary by hour of day, day of week, and ZIP code? | Calls follow the working day: the 4 pm hour averages 10.5 calls a day, 4.9 times the 5 am hour, and ZIP code 94704 (downtown and near campus) has 25.7% of calls in the nine main ZIP codes. | `01-calls.ipynb` |
| Q2 | Did police calls for mental health crises change after the Specialized Care Unit launched on 2023-09-05? | No clear drop while the SCU ran: 273 mental-health calls a month (Oct 2023 to May 2025) vs 281 in the same months two years earlier (3.0% lower, p = 0.43), about the same as the fall in all calls. | `01-calls.ipynb` |
| Q3 | Do the places where traffic stops are concentrated line up with collision hotspots? | Mostly yes: across 142 grid cells, stops and collisions have a Spearman correlation of 0.82, though both likely follow traffic volume. | `02-stops-collisions.ipynb` |
| Q4 | In collisions involving pedestrians or cyclists, which factors are associated with a serious or fatal injury? | Night collisions were more often severe (23.8% vs 16.1% in the day, p = 0.049, a borderline result); 17.5% of 713 such collisions since 2023 were severe. | `02-stops-collisions.ipynb` |
| Q5 | How does the share of calls with an "Arrest only (no Case)" disposition differ by call type and area? | Only 1.19% of eligible calls (4,165 of 349,108) have this flag, a lower bound on real arrests; theft is highest among common call types (2.15%), and across ZIP codes with at least 1,000 eligible calls the share ranges from 0.26% (94707) to 1.42% (94703). | `03-arrests-campus.ipynb` |
| Q6 | Is the UC Berkeley academic calendar associated with call and crime volume near campus? | Yes, more strongly near campus: compared with instruction, daily calls during academic breaks fall 26.6% in ZIP 94704 versus 11.2% in the rest of Berkeley, and recorded cases fall 17.4% versus 4.2%. | `03-arrests-campus.ipynb` |

`main.ipynb` brings the results together and discusses the assumptions behind them.

## Data

All four datasets are snapshots from the BPD Transparency Hub, **downloaded on 2026-12-01** and stored gzipped in `data/`. The Hub keeps updating, so a fresh download may not match ours. `data/README.md` is the codebook: sources, columns, coverage, and known pitfalls.

| File | Hub dataset | Coverage in snapshot |
|---|---|---|
| `data/calls.csv.gz` | Calls for Service | 2021-01-01 to 2026-09-25 |
| `data/cases.csv.gz` | Berkeley PD Cases (crime incidents) | 2016-01-01 to 2026-07-24 |
| `data/stops.csv.gz` | Stop Data (2024 onward) | 2024-01-01 to 2026-05-26 |
| `data/collisions.csv.gz` | Collision Data | mostly 2011 to 2026-11-01 |

`data/uc_calendar.csv` lists UC Berkeley instruction, finals, break, and Big Game dates from January 2021 to May 2026, taken from the [Registrar's academic calendars](https://www.registrar.berkeley.edu/calendars/academic-calendar/). Each row records its source PDF. It is used in Q6.

To re-download a snapshot, delete the file and run `make data`.

## Repository structure

```
.
├── README.md                 this file
├── main.ipynb                main narrative: summarizes results, no heavy computation
├── 01-calls.ipynb            Q1, Q2
├── 02-stops-collisions.ipynb Q3, Q4
├── 03-arrests-campus.ipynb   Q5, Q6
├── contributions.ipynb       author contributions and reflections
├── bpd/                      shared Python functions (imported by the notebooks)
│   ├── data.py               load() reads a snapshot and converts UTC to Berkeley time
│   ├── calls.py              helpers for Q1, Q2
│   ├── traffic.py            helpers for Q3, Q4
│   └── campus.py             helpers for Q5, Q6
├── tests/                    pytest tests for every function in bpd/
├── data/                     raw data snapshots and codebook (data/README.md)
├── figures/                  figures saved by the analysis notebooks
├── outputs/                  tables saved by the analysis notebooks
├── environment.yml           conda environment (proj03)
├── Makefile                  env, test, all, data targets
├── myst.yml                  MyST website configuration
├── .github/workflows/        GitHub Pages deploy
├── ai-documentation.txt      how we used AI tools
└── LICENSE
```

## How to run

You need [conda](https://docs.conda.io/) (Miniforge or Anaconda) and `make`.

```bash
git clone https://github.com/UCB-stat159-f26/final-project-3-team-8.git
cd final-project-3-team-8

make env                  # create the proj03 environment, or update it if it exists
conda activate proj03     # turn it on
make test                 # run the tests in tests/
make all                  # run every notebook top to bottom, in order
```

- `make all` runs `01-` to `03-` first, then `main.ipynb`, which shows the figures the analysis notebooks save, and `contributions.ipynb`.
- If `conda activate` says "Run 'conda init' before 'conda activate'" (for example on DataHub), run `eval "$(conda shell.bash hook)"` first, then `conda activate proj03`.
- To run the notebooks in Jupyter with the same environment, register it once: `python -m ipykernel install --user --name proj03`, then pick that kernel.
- The analysis has no random steps, so every run gives the same results.

**No install:** click the Binder badge at the top to open the repository in Jupyter in your browser.

## Website

The website is built with [MyST](https://mystmd.org/) from `myst.yml` and deployed to GitHub Pages by `.github/workflows/deploy.yml` on every push to `main`:
https://ucb-stat159-f26.github.io/final-project-3-team-8/

To build it locally: `myst build --html`, then open `_build/html/index.html`.

## License

We follow the Reproducible Research Standard (Stodden, 2009): code is under the BSD 3-Clause License, and text, figures, and derived tables are under CC BY 4.0. The raw data in `data/` comes from the Berkeley Police Department Transparency Hub and is not covered by our license. See `LICENSE`.

## Authors

- Ju Ho Kim ([@jurinho17-sv](https://github.com/jurinho17-sv)): Q1, Q2, data and repository setup
- Gwan Ho Kong ([@GwanHoKong](https://github.com/GwanHoKong)): Q3, Q4, website and Binder, README
- Andrew Kim ([@adhkim05](https://github.com/adhkim05)): Q5, Q6, main narrative, contributions and AI documentation

See `contributions.ipynb` for details, and `ai-documentation.txt` for how we used AI tools.
