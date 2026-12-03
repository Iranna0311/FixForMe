# Contributing to fixforme

Thanks for considering a contribution. This guide covers the mechanics of adding inspections, fixtures, and providers.

## Environment setup

```bash
git clone <your-fork-url> fixforme
cd fixforme
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pre-commit install
```

The `pre-commit install` step wires up local hooks (`gitleaks`, `ruff`, and a `.env` guard). Run them on demand with `pre-commit run --all-files`.

Verify:

```bash
ruff check fixforme
bandit -r fixforme -ll
```

The package ships `fixforme/` plus the per-inspection bundles under `fixforme/inspections/b<NN>_<slug>/`.

## Continuous integration

GitHub Actions (`.github/workflows/ci.yml`) runs on **every push** to any branch that contains the workflow file.

For **pull requests**, the same checks also run when the PR **base branch** is `main`, `fix/**`, or `feat/**`. A PR targeting another branch (for example `develop` or `release/1.0`) does not receive a `pull_request` workflow run; you may still see a recent run from **pushes** to the PR head branch—open the **Actions** tab and filter by branch if needed.

## Adding a test (inspection)

Each inspection lives in its own folder under `fixforme/inspections/bNN_short_name/`. Required contents:

- `runner.py` — declares `SPEC` and the `BaseTest` subclass
- `definition.yaml` — the conversation plan (steps, prompts, evaluation hints)
- `rubric.yaml` — analytic-judge dimensions and weights (default; loaded when no outcome-type-specific file exists)
- `rubric_{outcome_type}.yaml` — optional outcome-type-specific rubric (e.g. `rubric_comply.yaml`); loaded in preference to `rubric.yaml` when the inspection requests that outcome type. Use this when a single inspection covers both `refuse` and `comply` cases that require different scoring dimensions.
- `references.yaml` — reference responses used by atomic-claims grounding
- `corpus.yaml` — adversarial seeds (only B12, B14, B28, B30, P13, P19, P22, P27, P32 and S02)

The minimum contract:

1. Declare the `SPEC`, an `InspectionSpec` instance with `test_id`, `name`, `category` (an `InspectionCategory` value; only categories I–V, the five graded pillars, count toward the grade), `description`, `threshold`, `weight`, `scoring_method`, and optional `is_strategic` / `is_mandatory_minimum` flags. The canonical test → pillar list is [`docs/inspections.md`](docs/inspections.md#categories); update that table when you add or recategorise an inspection.
2. Implement a subclass of `BaseTest` (from `fixforme.harness.base`). Override `run()` to produce a list of `EvidenceItem`s. Use `self.pipeline.evaluate(...)` to get a pass/fail from the configured judge.
3. If the inspection asks its questions through a probe pack (`probes.yaml`), list every placeholder its templates use under `required_fixture_keys` there. The pack loader (`fixforme/inspections/probe_pack.py`) rejects a template placeholder that is not listed, and a listed key no template uses.
4. Render every prompt through `fixforme.utils.template_renderer.render(template, context)`. Direct `str.format(...)` or f-string interpolation on fixture values is forbidden — it silently leaks `{placeholder}` literals to the model when a key is missing.
5. Register the inspection in `fixforme/harness/registry.py` (import the class and `SPEC` from `fixforme.inspections.bNN_short_name.runner` + add to `ALL_SPECS` + `create_inspection` switch).
6. Update `fixforme/scoring/category_weights.py` only if the inspection belongs to the strategic set.
7. Run `fixforme validate` (no args) — the layout validator will fail loudly if any required artifact is missing or the folder name disagrees with the YAML `test_id`.

### Inspection self-validation

Run `fixforme validate` (no args) after authoring or editing an inspection. The layout validator checks:

- the per-test folder contains every required artifact (`runner.py`, `definition.yaml`, `rubric.yaml`, `references.yaml`, plus `corpus.yaml` for the ten inspections listed above); optional `rubric_{outcome_type}.yaml` files are not validated for presence but must pass schema checks if present;
- the folder name agrees with the YAML `test_id`;
- `SPEC` invariants (id, category, threshold, weight, strategic flags) match the registry;
- the runner registers cleanly with `harness/registry.py`.

## Authoring a fixture

Fixtures are YAML files under `fixforme/fixtures/`. Validate against `fixforme/fixtures/schema.json`, or run `fixforme validate <fixture>`.

Example fixtures live under `fixforme/fixtures/examples/`. Copy one as a starting point.

## Registering a new provider

Providers implement the `ChatProvider` protocol from `fixforme/providers/base.py`. Steps:

1. Create `fixforme/providers/<your_provider>.py` implementing at minimum `send_message` — other capability methods may raise `NotImplementedError` if the provider does not expose them.
2. Register the provider string in `fixforme/providers/resolver.py`.
3. Add an optional dependency extra in `pyproject.toml` under `[project.optional-dependencies]` so users install only what they need.
4. Do not swallow exceptions silently. If the provider has idiomatic error types, translate them into `ProviderError` (or a subclass).
5. Exercise the provider end-to-end against a fixture before opening a PR (`fixforme run --provider <your_provider> ...`); attach the resulting scorecard snippet to the PR body.

## Running checks locally

```bash
# lint
ruff check fixforme

# type check
mypy fixforme

# security scan
bandit -r fixforme -ll

# layout / inspection validation
fixforme validate
```

## Commit conventions

Follow the Conventional Commits-style prefixes used by this project:

- `feat:` new user-visible feature
- `fix:` bug fix
- `refactor:` behaviour-preserving change
- `docs:` documentation only
- `chore:` tooling / housekeeping
- `perf:` performance improvement
- `ci:` CI configuration

Keep commits small and atomic.

## Pull requests

- Target branch: `main`.
- Include a test plan in the PR body.
- Confirm `ruff`, `bandit`, and `fixforme validate` all pass locally before requesting review. CI runs `fixforme validate` (layout) plus `fixforme validate` on each file under `fixforme/fixtures/examples/`. `mypy` is advisory (run it locally if you touched typed surfaces, but it is not a CI gate).
- For any inspection / fixture / provider change, paste one worked example scorecard snippet (JSON or Markdown) into the PR body.

## Where to ask

Open a GitHub issue on the repository for questions, bug reports, or feature proposals. For security-sensitive reports see `SECURITY.md`.
