---
name: conventional-coding
description: Python coding and documentation standards - PEP 8, PEP 257, NumPy-style docstrings, type hints, documented tensor shapes, assumptions and limitations, comments that explain why, and Ruff + MyPy checks. Use whenever you write, edit, refactor, document or review Python code.
---

# Conventional Coding (Python)

Sources: [PEP 8](https://peps.python.org/pep-0008/), [PEP 257](https://peps.python.org/pep-0257/),
[numpydoc format](https://numpydoc.readthedocs.io/en/latest/format.html),
[Ruff](https://docs.astral.sh/ruff/), [MyPy](https://mypy.readthedocs.io/).

A project's own rules win: follow its Ruff/MyPy config, `CONTRIBUTING.md` and existing style, and say
so when they differ from this file. Apply the standards to the code you write or change. Do not
reformat or re-document untouched code unless the user asks.

## 1. Formatting (PEP 8)
- 4 spaces, no tabs. Code lines at most 79 characters, comments and docstrings at most 72.
  A project may set a longer limit (PEP 8 allows a team up to 99).
- Imports at the top, in three groups (standard library, third party, local). No wildcard imports.
- `snake_case` functions and variables, `CapWords` classes, `UPPER_CASE` constants. Single capital
  letters that follow the paper's notation (`X`, `W`) are fine if the docstring defines them.
- `is None`, `isinstance()`, and specific exceptions. Never a bare `except:`.

## 2. Docstrings (PEP 257, NumPy style)
- Every public module, class, function and method has one, in `"""triple double quotes"""`.
- First line: a one-line imperative summary ending in a period ("Return the mean.", not "Returns").
  Then a blank line, then the details.
- Use only the sections that apply, in this order: Parameters, Returns, Yields, Receives,
  Other Parameters, Raises, Warns, Warnings, See Also, Notes, References, Examples.
- Write `name : type` with a space before the colon. Put parameter names in single backticks.
- A private or obvious helper needs one line, not a full template.

## 3. Type hints
- Annotate every parameter and return value, including `-> None`.
- Accept general types (`Sequence`, `Mapping`) and return specific ones. Write `X | None` for an
  optional value (use `Optional[X]` if the project supports Python below 3.10).
- Avoid `Any`. When it, or a `# type: ignore[code]`, is unavoidable, say why.
- Array hints such as `torch.Tensor` do not carry the shape, so document it (section 5).

## 4. Mathematics and algorithms (docstring `Notes`)
- State the formula, define every symbol, and link symbols to parameter names.
- State the assumptions the result depends on: independence, distribution, bounds, valid parameter
  range, adjacency for differential privacy, log base, and units. Validate the ones that are cheap to check.
- Name the algorithm and cite its source in `References`. State the complexity when it matters.
- Never invent a citation, theorem number or guarantee. If unsure, tell the user.

## 5. Tensor shapes
- Give shape, meaning of each axis, and dtype when it matters:
  `logits : torch.Tensor of shape (batch, seq_len, vocab)`.
- Inside a function, add a trailing shape comment only where the shape changes in a way that is not
  obvious (`reshape`, `einsum`, broadcasting, `gather`): `# (batch, heads, seq, seq)`.
- Use the same axis names throughout a module.

## 6. Comments
- Explain **why**: the reason, constraint, trade-off or bug being avoided. The code shows what.
  - Bad: `# add 1 to rank`
  - Good: `# Ranks are 1-based so that log2(rank) is 0 for the top guess.`
- When code changes, update or delete its comments and docstring in the same edit.
- Delete commented-out code. Git keeps the history.

## 7. Limitations and approximations
- Record them where a caller will look: `Notes` for approximations, `Warnings` for misuse that gives
  wrong results. Cover sampling error, truncation, epsilon constants, float precision, overflow,
  unsupported inputs and non-determinism.
- Give the size or direction of the error if known ("biased low for large spaces"). Do not guess it.

## 8. Checks
```bash
python3 ~/.claude/skills/conventional-coding/scripts/check_python.py FILE_OR_DIR... [--python ENV/bin/python]
```
It runs `ruff check`, `ruff format --check` and `mypy`, and changes no files. It uses the project's
config if there is one, otherwise `config/` in this skill. `--python` points MyPy at the project's
conda env so that it can see installed packages; without it, missing imports are treated as `Any`.
The tools live in the conda env `code_quality`.

The standalone `pydocstyle` is deprecated and its authors recommend Ruff, so docstrings are checked
by Ruff's `D` (pydocstyle) rules with `convention = "numpy"`.

## Procedure
1. Read the surrounding code and the project's config.
2. Write or edit the code following sections 1 to 7. `examples/private_mean.py` is a full example.
3. Run the checker on the files you changed. Fix what you introduced, and report older problems
   instead of fixing them. Do not silence a rule just to pass.
4. Review by hand what no tool can check: assumptions, shapes, limitations, whether comments say why,
   and whether the docstring matches the code.
5. Run the project's tests. Documentation edits must not change behaviour.
6. Report what was checked, what failed, and what was skipped.
