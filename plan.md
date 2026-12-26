# Research plan

## Objective
Find a movement trait that Combine tracking reveals better than traditional testing, demonstrate its NFL relevance, and deliver an actionable scouting insight.

## Candidate research questions
| Direction | Question | Candidate NFL outcomes | Main risk |
| --- | --- | --- | --- |
| Receiver change of direction | Do braking and reacceleration explain separation beyond traditional Combine measurements? | Context-adjusted separation; corresponding in-game cut mechanics | Route and coverage differences |
| Defensive-line movement | Does drill burst translate to NFL get-off and pressure creation? | Get-off, pressure rate, time to pressure | Assignments, technique, and opposing blockers |
| Offensive-line recovery | Does lateral movement and recovery predict pass protection? | Pressure allowed, time to pressure allowed | Assignment and matchup measurement |

These are hypotheses, not assumed relationships. Confirm drill availability and outcome definitions before selecting a direction.

## Approach
1. **Verify requirements and audit coverage.** Check official rules and judging criteria; map joins, units, sampling, missingness, drill attempts, eligible players, and game-tracking scope.
2. **Run a research tournament.** Visualize each viable lane, extract a small feature set, and test incremental signal over traditional measurements. Rank lanes by novelty, sample size, reliability, football relevance, and actionable outcomes. Select one main thesis and one backup.
3. **Test the translation chain.** First ask whether Combine movement predicts corresponding NFL movement; then whether that movement relates to football outcomes. Distinguish association from causation.
4. **Escalate models deliberately.** Compare context-only and traditional-measurement baselines with tracking-only and combined models on identical cohorts. Start with regularized regression, then test boosted trees. Consider hierarchical models for repeated observations and sequence models only if data coverage supports them.
5. **Stress-test the finding.** Split by player; hold out draft classes where feasible. Check repeatability, segmentation sensitivity, outliers, uncertainty, opportunity, and football context. Match outcome windows across cohorts and preserve a final evaluation set.
6. **Build the scouting story.** Explain what the metric measures, what traditional testing misses, where it translates, which players it distinguishes, and when it should not be trusted. Support claims with movement visualizations and counterexamples.

## Experiment record
For each experiment: hypothesis, cohort/exclusions, features, outcome, baseline, validation, result/uncertainty, and keep/revise/stop decision.

## Immediate next step
Verify judging requirements and complete a read-only data coverage audit; use the evidence to rank research directions before committing.
