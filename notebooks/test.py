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

    return players, tracking_with_players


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


@app.cell
def split_by_drill_name(attempt_summary, mo, pd):
    drill_dfs = {
        drill_name: group.reset_index(drop=True)
        for drill_name, group in attempt_summary.groupby("drill_name", sort=True)
    }

    _drill_overview = pd.DataFrame({
        "drill_name": list(drill_dfs.keys()),
        "n_rows": [len(d) for d in drill_dfs.values()],
    }).sort_values("n_rows", ascending=False)

    mo.vstack([
        mo.md(f"**Created {len(drill_dfs)} DataFrames** in `drill_dfs`"),
        mo.ui.table(_drill_overview),
    ])

    return (drill_dfs,)


@app.cell
def prepare_forty_data(combine_tracking, drill_dfs, mo, pd, project_root):
    combine_results = pd.read_csv(
        project_root / "data" / "combine_results.csv",
        usecols=["nfl_id", "combine_position", "forty", "ten_yd_split", "combine_weight", "ngs_athleticism_score"],
    )

    forty_attempts = drill_dfs["FORTY_YARD_DASH"].merge(
        combine_results,
        on="nfl_id",
        how="left",
        validate="many_to_one",
    )
    forty_attempts["peak_speed_mph"] = forty_attempts["peak_speed_yds"] * (3600 / 1760)

    forty_frames = combine_tracking.loc[
        (combine_tracking["drill_name"] == "FORTY_YARD_DASH")
        & (combine_tracking["entity_type"] == "PLAYER")
    ].merge(
        combine_results[["nfl_id", "combine_position", "forty"]],
        on="nfl_id",
        how="left",
        validate="many_to_one",
    )

    forty_frames = forty_frames.sort_values(["event_id", "time"]).copy()
    forty_frames["yards_from_start"] = forty_frames["x"] - forty_frames.groupby("event_id")["x"].transform("first")
    forty_frames["seconds_elapsed"] = (
        forty_frames["time"] - forty_frames.groupby("event_id")["time"].transform("min")
    ).dt.total_seconds()
    forty_frames["speed_mph"] = forty_frames["s"] * (3600 / 1760)

    mo.md(
        f"**Forty data ready:** {len(forty_attempts):,} attempts "
        f"({forty_attempts['nfl_id'].nunique()} players), {len(forty_frames):,} player frames."
    )
    return forty_attempts, forty_frames


@app.cell
def plot_forty_vs_peak_speed(alt, forty_attempts):
    _position_legend = alt.selection_point(fields=["combine_position"], bind="legend")

    alt.Chart(forty_attempts).mark_circle(size=70).encode(
        x=alt.X("forty:Q", title="Official 40-yard dash time (s, lower = faster)", scale=alt.Scale(zero=False)),
        y=alt.Y("peak_speed_mph:Q", title="Peak tracking speed (mph)", scale=alt.Scale(zero=False)),
        color=alt.Color("combine_position:N", title="Position group"),
        opacity=alt.condition(_position_legend, alt.value(0.85), alt.value(0.1)),
        tooltip=[
            alt.Tooltip("display_name:N", title="Player"),
            alt.Tooltip("nfl_position:N", title="Roster pos"),
            alt.Tooltip("combine_position:N", title="Group"),
            alt.Tooltip("attempt:Q", title="Attempt"),
            alt.Tooltip("forty:Q", title="Official 40 (s)", format=".2f"),
            alt.Tooltip("ten_yd_split:Q", title="10-yd split (s)", format=".2f"),
            alt.Tooltip("peak_speed_mph:Q", title="Peak speed (mph)", format=".1f"),
        ],
    ).add_params(_position_legend).properties(
        width="container",
        height=380,
        title="Official 40 time vs. peak tracking speed (click legend to isolate position groups)",
    )


@app.cell
def plot_forty_speed_curves(alt, forty_frames):
    _ff_curve = forty_frames.loc[forty_frames["yards_from_start"].between(0, 40)].copy()
    _ff_curve["yard_bin"] = (_ff_curve["yards_from_start"] // 1).astype(int)

    forty_speed_curves = (
        _ff_curve.groupby(["combine_position", "yard_bin"], as_index=False)
        .agg(mean_speed_mph=("speed_mph", "mean"))
    )

    _speed_legend = alt.selection_point(fields=["combine_position"], bind="legend")

    alt.Chart(forty_speed_curves).mark_line(point=True, strokeWidth=2.5).encode(
        x=alt.X("yard_bin:Q", title="Yards from start (0–40 yd)", scale=alt.Scale(domain=[0, 40])),
        y=alt.Y("mean_speed_mph:Q", title="Mean speed (mph)", scale=alt.Scale(zero=False)),
        color=alt.Color("combine_position:N", title="Position group"),
        opacity=alt.condition(_speed_legend, alt.value(1.0), alt.value(0.15)),
        tooltip=[
            alt.Tooltip("combine_position:N", title="Group"),
            alt.Tooltip("yard_bin:Q", title="Yard bin"),
            alt.Tooltip("mean_speed_mph:Q", title="Mean speed (mph)", format=".1f"),
        ],
    ).add_params(_speed_legend).properties(
        width="container",
        height=380,
        title="Average speed curve across the 40 yards by position group",
    )


@app.cell
def plot_forty_attempt_consistency(alt, forty_attempts, pd):
    _att_piv = (
        forty_attempts.loc[forty_attempts["attempt"].isin([1, 2])]
        .pivot(index=["nfl_id", "display_name"], columns="attempt", values="peak_speed_mph")
        .dropna()
        .rename(columns={1: "attempt_1_mph", 2: "attempt_2_mph"})
        .reset_index()
    )
    _axis_min = float(min(_att_piv["attempt_1_mph"].min(), _att_piv["attempt_2_mph"].min()) - 0.5)
    _axis_max = float(max(_att_piv["attempt_1_mph"].max(), _att_piv["attempt_2_mph"].max()) + 0.5)

    _points = alt.Chart(_att_piv).mark_circle(size=60, opacity=0.65).encode(
        x=alt.X("attempt_1_mph:Q", title="Attempt 1 peak speed (mph)", scale=alt.Scale(domain=[_axis_min, _axis_max])),
        y=alt.Y("attempt_2_mph:Q", title="Attempt 2 peak speed (mph)", scale=alt.Scale(domain=[_axis_min, _axis_max])),
        tooltip=[
            alt.Tooltip("display_name:N", title="Player"),
            alt.Tooltip("attempt_1_mph:Q", title="Attempt 1 (mph)", format=".2f"),
            alt.Tooltip("attempt_2_mph:Q", title="Attempt 2 (mph)", format=".2f"),
        ],
    ).properties(
        width="container",
        height=400,
        title="Attempt 1 vs. Attempt 2 peak speed (dashed line = identical runs)",
    )

    _diagonal = (
        alt.Chart(pd.DataFrame({"x": [_axis_min, _axis_max], "y": [_axis_min, _axis_max]}))
        .mark_line(strokeDash=[5, 5], color="gray")
        .encode(x="x:Q", y="y:Q")
    )

    _points + _diagonal


@app.cell
def prepare_pass_pro_data(combine_tracking, mo, pd, players, project_root):
    pass_pro_results = pd.read_csv(
        project_root / "data" / "combine_results.csv",
        usecols=["nfl_id", "short_shuttle", "three_cone", "ten_yd_split", "forty", "combine_weight"],
    ).merge(
        players[["nfl_id", "display_name", "nfl_position"]],
        on="nfl_id",
        how="inner",
        validate="one_to_one",
    )
    pass_pro_results = pass_pro_results.loc[pass_pro_results["nfl_position"].isin(["T", "G", "C"])]

    pass_pro_frames = (
        combine_tracking.loc[
            combine_tracking["drill_name"].isin(["PASS_PRO_MIRROR_DRILL", "PASS_PRO-MIRROR_DRILL"])
            & (combine_tracking["entity_type"] == "PLAYER")
        ]
        .merge(
            pass_pro_results[["nfl_id", "display_name", "nfl_position"]],
            on="nfl_id",
            how="left",
            validate="many_to_one",
        )
        .sort_values(["event_id", "time"])
        .copy()
    )

    pass_pro_frames["seconds_elapsed"] = (
        pass_pro_frames["time"] - pass_pro_frames.groupby("event_id")["time"].transform("min")
    ).dt.total_seconds()
    pass_pro_frames["lat_offset_y"] = pass_pro_frames["y"] - pass_pro_frames.groupby("event_id")["y"].transform("first")
    pass_pro_frames["downfield_offset_x"] = pass_pro_frames["x"] - pass_pro_frames.groupby("event_id")["x"].transform("first")
    pass_pro_frames["speed_mph"] = pass_pro_frames["s"] * (3600 / 1760)

    _summary_rows = []
    for _eid, _g in pass_pro_frames.groupby("event_id"):
        _w = _g.loc[_g["seconds_elapsed"] <= 6.0]
        _summary_rows.append({
            "event_id": _eid,
            "nfl_id": _g["nfl_id"].iloc[0],
            "display_name": _g["display_name"].iloc[0],
            "nfl_position": _g["nfl_position"].iloc[0],
            "draft_year": _g["draft_year"].iloc[0],
            "dur_s": _g["seconds_elapsed"].max(),
            "lat_travel_6s": _w["y"].diff().abs().sum(),
            "lat_range_6s": _w["y"].max() - _w["y"].min(),
            "backward_drop_6s": _w["x"].iloc[0] - _w["x"].min(),
            "mean_speed_6s": _w["s"].mean(),
        })

    pass_pro_summary = pd.DataFrame(_summary_rows).merge(
        pass_pro_results[["nfl_id", "short_shuttle", "three_cone", "ten_yd_split", "forty"]],
        on="nfl_id",
        how="left",
        validate="one_to_one",
    )

    mo.vstack([
        mo.md(
            f"**Pass-pro mirror data:** {len(pass_pro_summary)} OL ({pass_pro_summary['nfl_position'].value_counts().to_dict()}), "
            f"{len(pass_pro_frames):,} frames. Both name spellings included. Metrics `*_6s` use the fixed 0–6s window."
        ),
        mo.ui.table(pass_pro_summary.head(20)),
    ])
    return pass_pro_frames, pass_pro_summary


@app.cell
def pass_pro_player_dropdown(mo, pass_pro_summary):
    _dropdown_options = {
        f"{_r.display_name} ({_r.nfl_position}, {_r.draft_year})": _r.nfl_id
        for _r in pass_pro_summary.sort_values(["nfl_position", "display_name"]).itertuples()
    }

    pass_pro_player_dropdown = mo.ui.dropdown(
        options=_dropdown_options,
        value=next(iter(_dropdown_options)),
        label="Select an OL player",
    )
    pass_pro_player_dropdown
    return (pass_pro_player_dropdown,)


@app.cell
def plot_pass_pro_lateral_time(
    alt,
    pass_pro_frames,
    pass_pro_player_dropdown,
    pd,
):
    _pp_sel_id = pass_pro_player_dropdown.value
    _pp_sel = pass_pro_frames.loc[pass_pro_frames["nfl_id"] == _pp_sel_id]
    _pp_name = _pp_sel["display_name"].iloc[0]

    _pp_line = alt.Chart(_pp_sel).mark_line(strokeWidth=2.5, color="#4C78A8").encode(
        x=alt.X("seconds_elapsed:Q", title="Seconds from start of tracking sequence"),
        y=alt.Y("lat_offset_y:Q", title="Lateral offset from start (yards)", scale=alt.Scale(zero=False)),
    )
    _pp_pts = alt.Chart(_pp_sel).mark_circle(size=30).encode(
        x="seconds_elapsed:Q",
        y="lat_offset_y:Q",
        color=alt.Color("seconds_elapsed:Q", title="Time (s)", scale=alt.Scale(scheme="viridis")),
        tooltip=[
            alt.Tooltip("seconds_elapsed:Q", title="Time (s)", format=".1f"),
            alt.Tooltip("lat_offset_y:Q", title="Lateral offset (yds)", format=".2f"),
            alt.Tooltip("speed_mph:Q", title="Speed (mph)", format=".1f"),
            alt.Tooltip("dir:Q", title="Motion direction (deg)", format=".0f"),
        ],
    )
    _pp_rule = alt.Chart(pd.DataFrame({"x": [6.0]})).mark_rule(strokeDash=[5, 5], color="gray").encode(x="x:Q")

    (_pp_line + _pp_pts + _pp_rule).properties(
        width="container",
        height=340,
        title=f"{_pp_name}: lateral mirror swings over time (dashed line = 6s)",
    )


@app.cell
def plot_pass_pro_footprint(alt, pass_pro_frames, pass_pro_player_dropdown):
    _pp_sel_id = pass_pro_player_dropdown.value
    _pp_sel = pass_pro_frames.loc[pass_pro_frames["nfl_id"] == _pp_sel_id]
    _pp_name = _pp_sel["display_name"].iloc[0]

    _pp_foot_line = alt.Chart(_pp_sel).mark_line(color="gray", opacity=0.35).encode(
        x="x:Q", y="y:Q",
    )
    _pp_foot_pts = alt.Chart(_pp_sel).mark_circle(size=40).encode(
        x=alt.X("x:Q", title="Downfield position x (yards)", scale=alt.Scale(domain=[42, 52])),
        y=alt.Y("y:Q", title="Lateral position y (yards)", scale=alt.Scale(domain=[22, 32])),
        color=alt.Color("seconds_elapsed:Q", title="Time (s)", scale=alt.Scale(scheme="viridis")),
        tooltip=[
            alt.Tooltip("seconds_elapsed:Q", title="Time (s)", format=".1f"),
            alt.Tooltip("x:Q", title="x (yds)", format=".2f"),
            alt.Tooltip("y:Q", title="y (yds)", format=".2f"),
            alt.Tooltip("speed_mph:Q", title="Speed (mph)", format=".1f"),
        ],
    )

    (_pp_foot_line + _pp_foot_pts).properties(
        width=480,
        height=420,
        title=f"{_pp_name}: top-down footprint (color shows sequence: purple → yellow)",
    )


@app.cell
def plot_pass_pro_vs_shuttle(alt, pass_pro_summary):
    _pp_ss = pass_pro_summary.dropna(subset=["short_shuttle"])
    _pp_r = _pp_ss["lat_travel_6s"].corr(_pp_ss["short_shuttle"])

    _pp_legend = alt.selection_point(fields=["nfl_position"], bind="legend")

    alt.Chart(_pp_ss).mark_circle(size=75).encode(
        x=alt.X("short_shuttle:Q", title="Official 5-10-5 short shuttle (s, lower = faster)", scale=alt.Scale(zero=False)),
        y=alt.Y("lat_travel_6s:Q", title="Lateral distance shuffled in first 6s (yards)", scale=alt.Scale(zero=False)),
        color=alt.Color("nfl_position:N", title="OL position"),
        opacity=alt.condition(_pp_legend, alt.value(0.85), alt.value(0.12)),
        tooltip=[
            alt.Tooltip("display_name:N", title="Player"),
            alt.Tooltip("nfl_position:N", title="Position"),
            alt.Tooltip("draft_year:N", title="Draft year"),
            alt.Tooltip("short_shuttle:Q", title="Short shuttle (s)", format=".2f"),
            alt.Tooltip("three_cone:Q", title="3-cone (s)", format=".2f"),
            alt.Tooltip("lat_travel_6s:Q", title="Lateral travel 6s (yds)", format=".2f"),
            alt.Tooltip("backward_drop_6s:Q", title="Backward drop 6s (yds)", format=".2f"),
        ],
    ).add_params(_pp_legend).properties(
        width="container",
        height=380,
        title=f"Lateral travel vs. short shuttle (n={len(_pp_ss)} opt-in players, r={_pp_r:.2f} — weak)",
    )


if __name__ == "__main__":
    app.run()
