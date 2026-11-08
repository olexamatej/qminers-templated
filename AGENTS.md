# Round 4 workspace

- Keep this repository minimal. Do not add experiment archives, generated results, research notes, or helper tooling unless they are needed for the current task.
- Read `README.md` for simulator usage and competition rules.
- Round 4 data is committed as `data/round4_public.csv.gz`; decompress it to `data/round4_public.csv` (git-ignored) before running the simulator. Do not invent data or create train/validation/test copies.
- **The entire Round 4 public dataset is TRAIN.** Use every row for analysis, fitting, tuning and evaluation. There is no validation set, test set, holdout, walk-forward plan or time cutoff. This explicit user decision supersedes historical Round 2/3 split rules and train-only defaults from `main`; do not use `sprint/r4/bootstrap.sh` or the old experiment runner to partition Round 4.
- The dashboard is a React app (`dashboard/web`: Vite, Tailwind, shadcn) that charts the Round 4 market from `dashboard/market/round4_1s.csv`; rebuild that grid with `uv run python -m dashboard.build_market` (needs the decompressed CSV). It loads measured full-TRAIN runs from `results/*.json` and their matching `*.curve.json` files. Do not invent runs, metrics, positions or leaderboard entries.

## Development

- Use Python 3.13 and `uv sync` for setup.
- Strategies are single-file `BaseStrategy` implementations. Keep the starter strategies readable and free of fitted parameters from earlier rounds.
- Use the native Python simulator in `simulator/` and the backtest explorer in `explorer/`.
- Run the dashboard with `uv run research-dashboard` or `uv run python -m dashboard`. The Python side is stdlib-only and serves the committed build in `dashboard/static/`; after editing `dashboard/web`, run `pnpm build` there and commit the output.
- Verify behavior with focused checks. Avoid broad generated fixtures and unrelated regression suites.

## Git and submissions

- Use Conventional Commits and preserve other people's uncommitted work.
- Do not commit decompressed market data, simulator logs, virtual environments, credentials, or API tokens.
- Local research and commits do not authorize a competition submission. Submit only when explicitly asked.
