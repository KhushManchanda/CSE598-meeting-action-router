# Poster-session evidence

## One completed meeting

The [actual input](../../data/demo/arjun_trello/transcript_full_run.txt) says “Arjun Ranjan will prepare the capstone demo checklist by November 7, 2026.” The resolver selected Trello, linked Arjun to his roster member ID and proposed the deadline. Arjun approved the action. The live run reported one verified card and zero escalations.

The table transcribes selected fields from the saved rerun report for `arjun-trello-full-01`. The rerun used the same meeting ID and ledger. Private account identifiers are omitted.

| Report field | Recorded value |
| --- | --- |
| Verified card title | Prepare the capstone demo checklist |
| Verified due date | 2026-11-07 |
| Previously completed action | arjun-trello-full-01-1 |
| Previous state | verified |
| Rerun tool calls | 0 |

The live Calendar, Gmail and earlier Trello date-correction cases are documented in the [integration evidence](../../README.md#current-local-verification--november-3-2026). The [stakeholder screenshots](screenshots/README.md) show the offline review workflow. The latest combined three-app browser rehearsal stopped at AI extraction when OpenAI reported insufficient quota.

## Reading the submitted poster chart

Pooled recall is matched reference actions divided by reference actions across each dataset. The [archived scores](milestone2_results.csv) and [chart source](build_poster.py) give the numerators and denominators below.

| Dataset | Keyword rules (B0) | Single model call (B1) | Full agent (A) |
| --- | --- | --- | --- |
| 8 synthetic meetings, 23 reference actions | 11/23 (47.8%) | 18/23 (78.3%) | 9/23 (39.1%) |
| 7 AMI excerpts, 22 reference actions | 8/22 (36.4%) | 15/22 (68.2%) | 4/22 (18.2%) |

One additional six-action reference meeting brings the total to 16 transcripts and 51 distinct reference actions. Its three repeats measure variation on the same input. The November benchmark used mock tools, automated approval for Agent A, and gpt-4o-mini at temperature zero for model-based systems. Agent A's owner labels were correct on its 13 matches in the chart. Verified-output scoring can count escalations as misses. A missed match alone cannot identify whether extraction, validation, or execution was responsible. The reference labels still need an independent second human review. See the [evaluation and failure analysis](../../MILESTONE2_REPORT.md) for per-transcript averages, ablations, and case analysis.
