# NFL-Big-Data-Bowl-2027
Submission to https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/overview

## Prerequisites

**uv** manages Python and all locked dependencies for this repository. Install it
with one of:

```sh
# macOS / Linux
curl -LsSf https://astral.sh/uv/install.sh | sh
```

```powershell
# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Other install methods (Homebrew, pipx, cargo, standalone installers) are listed at
https://docs.astral.sh/uv/getting-started/installation/. Verify the installation
with `uv --version`, and upgrade later with `uv self update`.

**Python** does not need to be installed separately: `.python-version` pins 3.13.18,
and `uv sync` downloads it automatically on first run (this needs network access once).

**make** is needed for the `make` targets below. It is optional overall, because the
equivalent raw `uv` commands are documented alongside each target.

## Local notebooks

From the repository root, install the locked environment and start the editor:

```sh
uv sync --locked
make notebook
```

Marimo opens its home page for the `notebooks/` directory in your browser,
where you can browse existing notebooks or create new ones.
Use the URL printed in the terminal (including its authentication token).
The server listens only on `127.0.0.1:2718`; stop it with `Ctrl+C`.
Notebook edits are saved as ordinary Python files for version control.

Without Make, run the equivalent command:

```sh
uv run --locked marimo edit notebooks/ --host 127.0.0.1 --port 2718
```

Other commands:

```sh
make notebook PORT=8080                            # Use a different port
make notebook NOTEBOOK_DIR=path/to/dir             # Browse a different directory
make app                                          # Serve without editing controls
make check                                        # Validate notebook structure
```

`NOTEBOOK_DIR` (for `make notebook`) and `NOTEBOOK` (for `make app` and
`make check`) are overridable on each invocation; this does not change the defaults.

Dependencies belong in `pyproject.toml` and `uv.lock`; add analysis libraries with
`uv add <package>` rather than using a separate notebook environment. After pulling
changes from the repository, re-run `uv sync --locked` so your environment matches
the lockfile again. Store raw competition files in `data/` (ignored by Git), and
keep them unchanged.
