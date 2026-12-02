# Poster-session evidence

## December 1 connected workspace run

Arjun pasted a two-speaker transcript and roster into the local UI. Khush asked Arjun to prepare the grader question list. Arjun accepted, scheduled a solo practice, and requested an agenda draft. Arjun reviewed and approved each proposal. The report for `ui-fbebc84b6c6e` records three verified actions, three execution calls and zero escalations.

| App | Observed output |
| --- | --- |
| Trello | “Prepare grader question list” in To Do, assigned to Arjun, due December 3 |
| Google Calendar | “Grader Q&A practice”, December 3 from 10 to 10:30 AM Phoenix time |
| Gmail | Unsent “Grader Q&A notes” draft to Arjun with all three requested reminders |

[Approval and meeting quote](screenshots/live_dec1_approval.png) · [Verified results screen](screenshots/live_dec1_summary.png) · [Selected fields from the saved report](live_dec1_excerpt.json). The excerpt omits account identifiers, addresses, destination links and message bodies. This run demonstrates one reviewed workflow. Its three approvals did not exercise rejection or a repeat run.

## Earlier Trello rerun

The [actual input](../../data/demo/arjun_trello/transcript_full_run.txt) says “Arjun Ranjan will prepare the capstone demo checklist by November 7, 2026.” The resolver selected Trello, linked Arjun to his roster member ID and proposed the deadline. Arjun approved the action. The live run reported one verified card and zero escalations.

The table transcribes selected fields from the saved rerun report for `arjun-trello-full-01`. The rerun used the same meeting ID and ledger. Private account identifiers are omitted.

| Report field | Recorded value |
| --- | --- |
| Verified card title | Prepare the capstone demo checklist |
| Verified due date | 2026-11-07 |
| Previously completed action | arjun-trello-full-01-1 |
| Previous state | verified |
| Rerun tool calls | 0 |

The live Calendar, Gmail and earlier Trello date-correction cases are documented in the [integration evidence](../../README.md#current-local-verification--november-3-2026). The [stakeholder screenshots](screenshots/README.md) show the offline review workflow. An earlier rehearsal stopped at extraction when the model account ran out of quota. The December 1 run above completed after access was restored.

## Reading the submitted poster chart

Pooled recall is matched reference actions divided by reference actions across each dataset. The [archived scores](milestone2_results.csv) and [chart source](build_poster.py) give the numerators and denominators below.

| Dataset | Keyword rules (B0) | Single model call (B1) | Full agent (A) |
| --- | --- | --- | --- |
| 8 synthetic meetings, 23 reference actions | 11/23 (47.8%) | 18/23 (78.3%) | 9/23 (39.1%) |
| 7 AMI excerpts, 22 reference actions | 8/22 (36.4%) | 15/22 (68.2%) | 4/22 (18.2%) |

One additional six-action reference meeting brings the total to 16 transcripts and 51 distinct reference actions. Its three repeats measure variation on the same input. The November benchmark used mock tools, automated approval for Agent A, and gpt-4o-mini at temperature zero for model-based systems. Agent A's owner labels were correct on its 13 matches in the chart. Verified-output scoring can count escalations as misses. A missed match alone cannot identify whether extraction, validation, or execution was responsible. The reference labels still need an independent second human review. See the [evaluation and failure analysis](../../MILESTONE2_REPORT.md) for per-transcript averages, ablations, and case analysis.
