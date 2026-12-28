import marimo

__generated_with = "0.26.1"
app = marimo.App()


@app.cell
def _():
    return


@app.cell
def _():
    import marimo as mo

    return (mo,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    """)


@app.cell
def load_combine_tracking(mo):
    from pathlib import Path
    import pandas as pd

    project_root = Path(__file__).resolve().parents[1]
    combine_tracking_path = project_root / "data" / "combine_tracking.csv"

    combine_tracking = pd.read_csv(combine_tracking_path, parse_dates=["time"])

    mo.vstack([
        mo.md(f"**Shape:** {combine_tracking.shape[0]:,} rows × {combine_tracking.shape[1]} columns"),
        mo.ui.table(combine_tracking.head(20)),
    ])

    return combine_tracking, pd, project_root


@app.cell
def merge_players_tracking(combine_tracking, mo, pd, project_root):
    players = pd.read_csv(project_root / "data" / "players.csv")

    # draft_year exists in both tables (verified 100% match); keep tracking's to avoid _x/_y suffixes.
    tracking_with_players = combine_tracking.merge(
        players.drop(columns="draft_year"),
        on="nfl_id",
        how="left",
        validate="many_to_one",
    )

    mo.vstack([
        mo.md(f"**Shape:** {tracking_with_players.shape[0]:,} rows × {tracking_with_players.shape[1]} columns"),
        mo.ui.table(tracking_with_players.head(20)),
    ])

    return (tracking_with_players,)


@app.cell
def summarize_attempts(mo, tracking_with_players):
    _player_rows = tracking_with_players.loc[tracking_with_players["entity_type"] == "PLAYER"]

    attempt_summary = (
        _player_rows.groupby(["nfl_id", "drill_name", "attempt"], sort=False)
        .agg(
            event_count=("event_id", "nunique"),
            drill_type=("drill_type", "first"),
            display_name=("display_name", "first"),
            nfl_position=("nfl_position", "first"),
            n_frames=("time", "size"),
            duration_s=("time", lambda s: (s.max() - s.min()).total_seconds()),
            peak_speed_yds=("s", "max"),
            mean_speed_yds=("s", "mean"),
            peak_accel_yds2=("a", "max"),
            total_distance_yds=("dis", "sum"),
        )
        .reset_index()
    )

    mo.vstack([
        mo.md(
            f"**Groups:** {len(attempt_summary):,}  |  "
            f"**Groups spanning >1 event_id:** {(attempt_summary['event_count'] > 1).sum()}"
        ),
        mo.ui.table(attempt_summary.head(20)),
    ])

    return (attempt_summary,)


@app.cell
def _(alt, attempt_summary):
    # replace _df with your data source
    _chart = (
        alt.Chart(attempt_summary)
        .mark_point()
        .encode(
            x=alt.X(field='display_name', type='nominal'),
            y=alt.Y(field='peak_accel_yds2', type='quantitative', aggregate='mean'),
            tooltip=[
                alt.Tooltip(field='display_name'),
                alt.Tooltip(field='peak_accel_yds2', aggregate='mean', format=',.2f')
            ]
        )
        .properties(
            height=290,
            width='container',
            config={
                'axis': {
                    'grid': True
                }
            }
        )
    )
    _chart


@app.cell
def _():
    import altair as alt

    return (alt,)


if __name__ == "__main__":
    app.run()
