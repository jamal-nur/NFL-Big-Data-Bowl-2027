import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    from pathlib import Path

    return Path, mo


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # NFL Big Data Bowl 2027

    Start here for exploratory analysis. See `docs/challenge.md` for the challenge,
    `docs/data_definition.md` for the data dictionary, and `plan.md` for research direction.

    **Research log**

    - **Question / hypothesis:** To be defined.
    - **Cohort and exclusions:** To be defined before analysis.
    - **Features and target:** To be defined.
    - **Validation:** Keep players separated across splits; assess draft-class generalization.
    - **Results, limitations, and next decision:** Record after each experiment.

    Keep raw data unchanged. Start with an interpretable baseline.
    """)


@app.cell
def _(Path):
    project_root = Path(__file__).resolve().parents[1]
    data_dir = project_root / "data"


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
