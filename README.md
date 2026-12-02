# Meeting Action-Item Router

Group 30 · CSE 598 Agentic AI · Arizona State University · Fall 2026

A teammate asks Arjun to prepare a checklist. Who owns it, when is it due, and who puts it on the board? The Meeting Action-Item Router turns speaker-labeled meeting notes into proposed follow-ups. A person reviews the supporting quote and approves, edits or rejects each proposal. The agent creates approved Trello cards, Google Calendar events and Gmail drafts, reads them back, and reports which actions succeeded or need attention.

**Final implementation:** branch `master`, tested code revision [fc3e55b](https://github.com/KhushManchanda/CSE598-meeting-action-router/commit/fc3e55b). **Verification:** 337 automated tests passed and all three actions in the December 1 connected-account UI walkthrough verified. [Live run and evaluation evidence](docs/poster/session_evidence.md)

## Stakeholder and delivered workflow

Neha Kashyap identified the central success criterion: recover the actual commitment and assign detailed work to the right person. She also asked for an easy way to see approved cards. The review screen places source evidence beside the proposed action; **Approved Trello cards** brings reviewed cards together across saved meetings. [Stakeholder feedback and Milestone 2 report](MILESTONE2_REPORT.md)

1. **Find commitments.** The user pastes or uploads meeting notes and supplies a meeting date and participant roster. The extractor proposes tasks with source quotes and speaker-turn identifiers.
2. **Resolve and validate.** The resolver consults names, aliases, date rules and nearby turns. The validator checks required fields, identities and source support. A failed check gives the resolver bounded repair attempts before escalation.
3. **Review.** The user sees the proposed owner, destination and content. Rejection ends the item. Edits go through validation, and an execution repair that changes reviewed details requires renewed approval.
4. **Execute and verify.** Composio connects to the authorized apps. The verifier retrieves each new object and compares its fields with the approved request. The ledger records outcomes for reruns. The UI shows the results, saved history and a downloadable report. [Architecture and component map](docs/architecture.md)

## One meeting on real accounts

On December 1, Khush asked Arjun to prepare a grader question list. Arjun accepted, scheduled a solo practice and requested a draft with three reminders. The UI identified Arjun as the task owner even though Khush spoke the original request. Arjun approved three proposals. The saved report recorded **3 verified, 0 escalated**.

| Destination | Verified result |
| --- | --- |
| Trello | **Prepare grader question list**, assigned to Arjun in To Do, due December 3 |
| Google Calendar | **Grader Q&A practice**, December 3, 10:00–10:30 AM Phoenix time |
| Gmail | **Grader Q&A notes**, an unsent draft addressed to Arjun with the three requested reminders |

[Review screen with original quote](docs/poster/screenshots/live_dec1_approval.png) · [Final results screen](docs/poster/screenshots/live_dec1_summary.png) · [Selected report fields](docs/poster/live_dec1_excerpt.json)

## Run the project

From a terminal with Python 3.11 available:

```bash
git clone https://github.com/KhushManchanda/CSE598-meeting-action-router.git
cd CSE598-meeting-action-router
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
mkdir -p runs
python run_ui.py
```

Open [the local workspace](http://127.0.0.1:8501). For a first run, select **Guided example** in the sidebar, select **Find follow-ups**, review the proposals, and inspect the final report. This path uses a bundled meeting, scripted responses and simulated apps and requires no credentials. **Preview with AI** uses billed OpenAI requests and simulated destinations. **Connected apps** uses real OpenAI and Composio accounts.

For a connected run, configure the following values in a local `.env` using the [placeholder configuration](.env.example). Connect Google Calendar, Trello and Gmail under the same Composio user. Enter participant email addresses and the target board members’ Trello IDs in the roster. Use an account and board you control.

| Setting | Purpose |
| --- | --- |
| `OPENAI_API_KEY`, `LLM_MODEL` | Authenticate model requests and select the model |
| `COMPOSIO_API_KEY`, `COMPOSIO_USER_ID` | Select the Composio project and the user with the active app connections |
| `TRELLO_LIST_ID` | Select the list that receives approved cards |

Select **Connected apps**, paste the meeting, review the date and roster, enable connected follow-ups, then choose **Find follow-ups**. Live writes require approval. Gmail creates drafts. The execution ledger and reports are local. With the virtual environment active, run the automated suite with `python -m pytest -q`.

## Evaluation across two datasets

The November 4 Milestone 2 experiment compared keyword rules (B0), a single model call (B1), and the full agent (A) on the same transcripts and reference labels. The poster reports **pooled action recall**, the number of matched reference actions divided by all reference actions in each dataset. Model systems used gpt-4o-mini at temperature zero. Tools were simulated, and the full agent used automatic approval.

| Dataset | B0 · keyword rules | B1 · single model call | A · full agent |
| --- | ---: | ---: | ---: |
| 8 synthetic meetings, 23 reference actions | 11/23 (47.8%) | 18/23 (78.3%) | 9/23 (39.1%) |
| 7 AMI meeting excerpts, 22 reference actions | 8/22 (36.4%) | 15/22 (68.2%) | 4/22 (18.2%) |

B1 recovered the most commitments on both datasets. The full agent identified the correct owner on all 13 actions it matched. Escalation can reduce verified-output recall when the owner is ambiguous. Even on the 11 AMI actions labeled resolvable, the full agent recovered 4 and B1 recovered 10. This matters to the stakeholder: accurate assignment helps on surfaced actions, while missed commitments still require manual follow-up. The reference labels had one review process; the study did not establish independent human agreement. The December live run demonstrates the connected workflow on one meeting.

Open **Evaluation** in the UI to inspect the saved comparison. The archive also contains an additional six-action reference meeting repeated three times, for 16 distinct inputs and 51 distinct reference actions overall. To run the experiment on the checked-out code with configured model access, use the command below. It incurs model charges, uses mock destinations, and generates a new set of results. The archived November scores remain available for comparison. [Archived data](docs/poster/milestone2_results.csv) · [Metrics and matching](eval/score.py) · [Evaluation and ablations](MILESTONE2_REPORT.md)

```bash
python -m eval.run_eval --split all --systems b0,b1,a,a_noval,a_norec --repeat 3 --repeat-subset test1
```

## Failure analysis and operating scope

**A card appeared one day early.** A November 6 deadline was stored as midnight UTC and displayed as November 5 in Phoenix. The live adapter represents date-only Trello deadlines at 5 PM local time. A read-back of the corrected card confirmed November 6. Calendar uses a fixed 10:00–10:30 AM slot on the resolved date. The December rehearsal requested that exact slot. [Date handling and integration evidence](https://github.com/KhushManchanda/CSE598-meeting-action-router/blob/bd44b01/README.md#current-local-verification--november-3-2026)

**Verification can fail after creation.** An earlier Calendar run created an event but escalated because the response envelope was parsed incorrectly. After the parser fix, a separate read-only check confirmed the event ID, title, times and attendee. The verifier preserves the object identity when available so a reviewer can inspect an existing write. In a separate Trello rerun with the same meeting ID and ledger, the agent skipped the completed action with zero execution calls. New meeting IDs, changes in candidate order and ambiguous remote responses limit duplicate prevention. [Recorded rerun](docs/poster/session_evidence.md) · [Verifier](agent/verifier.py)

## Individual contributions

| Student | GitHub username | Specific contributions | Supporting evidence |
| --- | --- | --- | --- |
| Arjun Ranjan | [aranja15](https://github.com/aranja15) | Fixed live integrations and grounded draft content, built the meeting review UI, and added cross-meeting Trello cards and renewed approval for changed repairs. | [Live integration fixes](https://github.com/KhushManchanda/CSE598-meeting-action-router/commit/0565c96), [initial UI](https://github.com/KhushManchanda/CSE598-meeting-action-router/commit/b326fda), [cards and approval](https://github.com/KhushManchanda/CSE598-meeting-action-router/commit/67f0ce6), [connected workspace](https://github.com/KhushManchanda/CSE598-meeting-action-router/commit/bf2c5ed) |
| Khush Manchanda | [KhushManchanda](https://github.com/KhushManchanda) | Added synthetic and AMI evaluation data, implemented the evaluation runner and ablation comparisons, reviewed reference labels, and fixed a date-resolution gap. | [Data and label tooling](https://github.com/KhushManchanda/CSE598-meeting-action-router/commit/e831799), [evaluation runner](https://github.com/KhushManchanda/CSE598-meeting-action-router/commit/f07a67c), [label review and date fix](https://github.com/KhushManchanda/CSE598-meeting-action-router/commit/bc05777), [architecture and milestone documentation](https://github.com/KhushManchanda/CSE598-meeting-action-router/commit/51e80f7) |

## Implementation and external components

| Area | Repository entry point |
| --- | --- |
| UI and run control | [Streamlit workspace](streamlit_app.py), [UI runtime](ui/runtime.py), [CLI](run_agent.py) |
| Agent decisions and execution | [Orchestrator](agent/orchestrator.py), [prompts](prompts/), [tool adapters](agent/tools/), [SQLite ledger](agent/ledger.py) |
| Experiment | [Datasets and annotation guide](data/ANNOTATION_GUIDE.md), [baselines](baselines/), [evaluation runner](eval/run_eval.py) |
| Reproducibility | [Dependencies](requirements.txt), [tests](tests/), [evidence and results](docs/poster/session_evidence.md) |

The project uses Streamlit for the local interface, OpenAI for language-model calls, Composio for connected accounts, and the Trello, Google Calendar and Gmail services for external objects. The rule-based baseline incorporates the stakeholder’s implementation. AMI provides the real-meeting excerpts. [Baseline source](baselines/b0_rules/) · [AMI data](data/ami/)
