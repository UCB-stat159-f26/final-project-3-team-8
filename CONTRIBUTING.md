# Contributing to Project 3

This file sets out who owns what and how we work. All three team members follow it for every commit, branch, and pull request (PR):

- Ju Ho Kim, [@jurinho17-sv](https://github.com/jurinho17-sv), team lead
- Gwan Ho Kong, [@GwanHoKong](https://github.com/GwanHoKong)
- Andrew Kim, [@adhkim05](https://github.com/adhkim05)

Our goal is in issue #1, the Definition of Done. Each piece of work is a GitHub issue (#2 to #11) that names its owner, reviewer, files, and acceptance checks. To change a rule in this file, open a PR that edits it. The change takes effect once both other members approve it.

## 1. Who owns what

| | @jurinho17-sv | @GwanHoKong | @adhkim05 |
|---|---|---|---|
| Questions | Q1, Q2 (#4) | Q3, Q4 (#5) | Q5, Q6 (#6) |
| Notebook | `01-calls.ipynb` | `02-stops-collisions.ipynb` | `03-arrests-campus.ipynb` |
| Functions and tests | `bpd/data.py`, `bpd/calls.py`<br>`tests/test_data.py`, `tests/test_calls.py` | `bpd/traffic.py`<br>`tests/test_traffic.py` | `bpd/campus.py`<br>`tests/test_campus.py` |
| Figures and tables | `figures/q1-*`, `figures/q2-*`<br>`outputs/q1-*`, `outputs/q2-*` | `figures/q3-*`, `figures/q4-*`<br>`outputs/q3-*`, `outputs/q4-*` | `figures/q5-*`, `figures/q6-*`<br>`outputs/q5-*`, `outputs/q6-*` |
| Shared work | repo skeleton (#2), data (#3), release check (#11) | website and Binder (#7), README (#10) | main narrative (#8), contributions and AI documentation (#9) |
| Shared files they maintain | `.gitignore`, `LICENSE`, `environment.yml`, `Makefile`, `data/` (except `data/uc_calendar.csv`), this file | `myst.yml`, `.github/`, `README.md` | `main.ipynb`, `contributions.ipynb`, `ai-documentation.txt`, `data/uc_calendar.csv` |

Rules for files more than one person needs:

- `environment.yml`: anyone may add a package their own work needs. Do it in its own small commit, in the same PR that first uses the package. Do not remove or pin someone else's package without asking.
- `Makefile`: you do not need to edit it to add a notebook. `make all` runs every `NN-*.ipynb` file and then `main.ipynb` and `contributions.ipynb`.
- `README.md`: @GwanHoKong writes it. In #7 @GwanHoKong adds only the Binder badge line, and in #10 writes the rest.
- `contributions.ipynb` and `ai-documentation.txt`: each person writes only their own section, in their own commit.
- Anything not listed: ask the owner in their issue before you change it.

## 2. Branches and pull requests

`main` is protected. No one can push to it directly, and that includes admins. Every change after #2 goes through a PR.

1. Before each work session, update `main` and branch from it:

   ```bash
   git switch main && git pull
   git switch -c <branch-name-from-your-issue>   # first time
   git merge main                                # later sessions, on your branch
   ```

2. Commit in small steps (see section 4), then push: `git push -u origin <branch>`.
3. Open a PR. In the description, write `Closes #<issue number>` and request the reviewer named in the issue.
4. Review rotation: @jurinho17-sv's PRs are reviewed by @GwanHoKong, @GwanHoKong's by @adhkim05, and @adhkim05's by @jurinho17-sv. The PR for #9 (contributions) needs approval from both other members, because all three of us must agree to its wording.
5. **The reviewer has to verify the work before approving.** Post a PR comment with all of the following. An approval without this comment does not count.
   - `make test`: passed
   - The notebook ran top to bottom after Restart & Run All, if the PR has one
   - `Reproduced: <number> = <number>`: one headline number recomputed with your own code
6. If the reviewer asks for changes, the author pushes fixes to the same branch, and the same reviewer reviews again.
7. **The reviewer merges** with "Create a merge commit". Authors never merge their own PRs. The branch is deleted automatically after merge.

## 3. Notebooks, functions, and tests

- Notebooks live at the repo root, so `from bpd import ...` works everywhere (Jupyter, Binder, `make all`, the website) without path setup.
- Commit notebooks **with their outputs**. The website shows the saved outputs and does not rerun the notebooks.
- Read data only with `bpd.data.load(name)`. It converts the UTC timestamps in calls and cases to Berkeley local time.
- Save every figure the narrative uses to `figures/q<N>-<short-name>.png`, and every table to `outputs/q<N>-<short-name>.csv`.
- End each analysis notebook with a `## Key findings` markdown cell: 3 to 5 bullets, each containing a number. `main.ipynb` is built from these.
- Scope cap per question: 1 to 2 figures, 1 table, and at most 1 simple statistical test. Once a question meets this cap, it is done.
- Any step with randomness sets a seed of 159, for example `np.random.default_rng(159)`.
- Put each function in your own `bpd/<module>.py` file with a numpy-style docstring:

  ```python
  def flag_arrests(dispositions):
      """Flag calls whose disposition includes an arrest.

      Parameters
      ----------
      dispositions : pandas.Series of str
          The `Dispositions` column of the calls data.

      Returns
      -------
      pandas.Series of bool
          True where the call ended in an arrest.
      """
  ```

- Test each function in `tests/test_<module>.py` with a few hand-made rows, not the real data, so `make test` stays fast and deterministic.

## 4. Commit rules

- One commit is one coherent step. Do not mix unrelated files (for example data, functions, and narrative text) in one commit.
- Commit regenerated figures and tables in the same commit as the code change that produced them.
- The first line of the message is 50 to 72 characters, in the imperative mood ("Add", "Fix", "Remove"), and says what changed.
- Never use vague messages such as `update`, `fix`, `changes`, or `final`.
- Commit steadily. Do not push all your work in one or two commits at the end.

## 5. Authorship and AI tools

- Commit only under your own GitHub account. Check `git config user.name` and `git config user.email` before your first commit in this repo.
- No AI tool (Claude, ChatGPT, Copilot, or any other) may appear as an author, co-author, committer, or contributor. That means no `Co-authored-by:` trailer for an AI tool, no "Generated with ..." line in a commit or PR, and no AI account added as a collaborator. If a tool adds one, remove it before you push.
- Disclose AI use only in `ai-documentation.txt` (#9): the tool, the model and version, what you used it for, sample prompts, and how you checked the output. Keep notes as you work so #9 is quick.

## 6. Lead rules

- Only @jurinho17-sv changes repository settings (branch protection, merge options, Pages, collaborators). All three of us are admins, so this is a rule we agree to follow, not something GitHub enforces.
- If an issue blocks the next step and its owner has not responded, @jurinho17-sv asks once in that issue. If there is still no reply, @jurinho17-sv reassigns the issue, and `contributions.ipynb` records who actually did the work.
