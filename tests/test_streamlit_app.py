import threading
import time
import runpy
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from ui import demo
from ui.runtime import MODES, RunController, RunRequest

APP = Path(__file__).resolve().parents[1] / "streamlit_app.py"


def app():
    at = AppTest.from_file(str(APP), default_timeout=15)
    # Prevent AppTest from consulting any real Streamlit secrets store.
    at.secrets["test_placeholder"] = "offline-only"
    return at


def test_ui_opens_connected_workspace_without_loading_configuration(monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError("The default UI must not read configuration")
    monkeypatch.setattr("dotenv.dotenv_values", forbidden)
    at = app().run()
    assert not at.exception
    assert at.title[0].value == "Turn meeting notes into follow-ups"
    assert at.selectbox(key="runtime_mode").value == MODES[2]
    assert not at.checkbox(key="allow_local_config").value


@pytest.mark.parametrize("page", ["Run history", "Approved Trello cards", "Evaluation", "Connections"])
def test_read_only_pages_render_without_credentials(page):
    at = app()
    at.session_state["workspace_nav"] = page
    at.run()
    assert not at.exception


def test_review_ui_can_reject_each_offline_action_and_render_results(tmp_path):
    controller = RunController(RunRequest("UI test", demo.TRANSCRIPT, demo.MEETING_DATE, demo.ROSTER, MODES[0]),
                               runs_dir=tmp_path)
    controller.start()
    at = app()
    at.session_state["run_controller"] = controller
    at.session_state["workspace_nav"] = "Current run"
    try:
        for _ in range(3):
            deadline = time.monotonic() + 5
            while controller.snapshot()["pending"] is None and time.monotonic() < deadline:
                threading.Event().wait(0.01)
            at.run()
            assert not at.exception
            reject = next(button for button in at.button if button.label == "Reject action")
            reject.click().run()
        controller._thread.join(timeout=5)
        at.run()
        assert not at.exception
        assert controller.snapshot()["status"] == "complete"
        assert len(controller.snapshot()["report"]["rejected"]) == 3
        assert controller.snapshot()["report"]["tool_calls_used"] == 0
    finally:
        controller.cancel()
        controller._thread.join(timeout=3)


def test_setup_starts_one_worker_and_review_preserves_an_edit(monkeypatch, tmp_path):
    controllers = []

    def create(request, config):
        controller = RunController(request, config, runs_dir=tmp_path)
        controllers.append(controller)
        return controller

    monkeypatch.setattr("ui.runtime.RunController", create)
    at = app().run()
    at.selectbox(key="runtime_mode").set_value(MODES[0]).run()
    next(button for button in at.button if button.label == "Find follow-ups").click().run()
    controller = controllers[0]
    try:
        for index in range(3):
            deadline = time.monotonic() + 5
            while controller.snapshot()["pending"] is None and time.monotonic() < deadline:
                threading.Event().wait(0.01)
            at.run()
            assert not at.exception
            if index == 0:
                next(field for field in at.text_input if field.label == "Subject / task title").set_value("Reviewed deployment checklist")
                label = "Approve action"
            else:
                label = "Reject action"
            next(button for button in at.button if button.label == label).click().run()
        controller._thread.join(timeout=5)
        at.run()
        assert not at.exception
        assert len(controllers) == 1
        report = controller.snapshot()["report"]
        assert report["verified"][0]["created_object"]["title"] == "Reviewed deployment checklist"
        assert len(report["rejected"]) == 2
    finally:
        controller.cancel()
        controller._thread.join(timeout=3)


def test_api_mode_requires_consent_before_reading_configuration(monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError("Configuration must not be read without consent")

    monkeypatch.setattr("dotenv.dotenv_values", forbidden)
    at = app().run()
    at.selectbox(key="runtime_mode").set_value(MODES[1]).run()
    next(button for button in at.button if button.label == "Find follow-ups").click().run()
    assert not at.exception
    assert any("Allow this app" in message.value for message in at.error)
    assert "run_controller" not in at.session_state


def test_launcher_applies_localhost_and_no_secret_store_before_starting(monkeypatch):
    from streamlit.web import bootstrap
    calls = []
    monkeypatch.setattr(bootstrap, "load_config_options", lambda options: calls.append(("configure", options)))
    monkeypatch.setattr(bootstrap, "run", lambda path, hello, args, options: calls.append(("start", options)))
    runpy.run_path(str(APP.parent / "run_ui.py"), run_name="__main__")
    assert [call[0] for call in calls] == ["configure", "start"]
    options = calls[0][1]
    assert options["server.address"] == "127.0.0.1"
    assert options["secrets.files"] == []
    assert options["browser.gatherUsageStats"] is False

def test_approved_cards_page_combines_saved_meetings(monkeypatch, tmp_path):
    import json
    from ui.runtime import load_history

    for index, mode in enumerate([MODES[2], MODES[0]]):
        folder = tmp_path / f"ui-{index}"
        folder.mkdir()
        card = {"id": "a", "task": "Checklist", "tool": "trello_task", "approval_decision": "approved",
                "created_object": {"url": "https://trello.com/c/example1"}, "state": "verified"}
        state = {"id": folder.name, "title": f"Meeting {index}", "mode": mode,
                 "actions": [card, dict(card, id="b", approval_decision="rejected", task="Rejected"),
                             dict(card, id="c", tool="email_draft", task="Email")]}
        if index:
            state["actions"][0].update(state="escalated", escalation_reason="Check assignee")
        (folder / "state.json").write_text(json.dumps(state))
    monkeypatch.setattr("ui.runtime.load_history", lambda: load_history(tmp_path))
    at = app()
    at.session_state["workspace_nav"] = "Approved Trello cards"
    at.run()
    assert not at.exception
    assert [item.value for item in at.subheader] == ["Checklist", "Checklist"]
    assert len(at.get("link_button")) == 1
    assert any("Needs follow-up" in item.value for item in at.markdown)
    assert any("Verified" in item.value for item in at.markdown)


def test_repair_reopens_form_with_new_values_and_blocks_stale_approval(tmp_path):
    from agent.router import idempotency_key
    from agent.tools.mock_backend import MockCalendar, MockGmailDrafts, MockTrello

    tools = {"trello": MockTrello(), "gmail": MockGmailDrafts(), "calendar": MockCalendar()}
    controller = RunController(RunRequest("Retry test", demo.TRANSCRIPT, demo.MEETING_DATE, demo.ROSTER, MODES[0]),
                               runs_dir=tmp_path, tools=tools)
    action_id = controller.id + "-1"
    tools["trello"].set_fault_plan(idempotency_key(controller.id, action_id), ["invalid_argument"])
    at = app()
    at.session_state["run_controller"] = controller
    at.session_state["workspace_nav"] = "Current run"

    def wait_for_review(number):
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            if (controller.snapshot()["pending"] or {}).get("review_number") == number:
                return
            threading.Event().wait(0.01)
        pytest.fail("Expected review did not open")

    controller.start()
    try:
        wait_for_review(1)
        at.run()
        next(field for field in at.text_input if field.label == "Subject / task title").set_value("Custom title")
        next(button for button in at.button if button.label == "Approve action").click().run()
        wait_for_review(2)
        assert not controller.submit(action_id, True, review_number=1)
        at.run()
        assert not at.exception
        assert any("task" in warning.value for warning in at.warning)
        assert next(field.value for field in at.text_input if field.label == "Subject / task title") == demo.TASKS[0]["task"]
        next(button for button in at.button if button.label == "Reject action").click().run()
        wait_for_review(3)
        assert not tools["trello"].all_objects()
        assert controller.snapshot()["actions"][0]["state"] == "rejected"
    finally:
        controller.cancel()
        controller._thread.join(timeout=3)


def test_evaluation_opens_with_both_poster_datasets():
    at = app()
    at.session_state["workspace_nav"] = "Evaluation"
    at.run()
    assert not at.exception
    rows = at.dataframe[0].value.to_dict("records")
    assert [(row["Meetings"], row["Keyword rules"], row["Single model call"], row["Full agent"])
            for row in rows] == [(8, "11/23 (47.8%)", "18/23 (78.3%)", "9/23 (39.1%)"),
                                 (7, "8/22 (36.4%)", "15/22 (68.2%)", "4/22 (18.2%)")]
