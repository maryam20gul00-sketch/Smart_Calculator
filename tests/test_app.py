"""End-to-end tests for the Streamlit app using Streamlit's AppTest harness.

These tests drive the real ``app.py`` (widgets, callbacks, session state, and
rendered HTML) without opening a browser.
"""

from __future__ import annotations

import html as html_lib
import logging
import re
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from app import UNEXPECTED_ERROR_MESSAGE
from calculator import Calculation, CalculationRequest, Calculator, OperationType
from utils import session_state as state
from utils.formatting import format_number, format_operand

PROJECT_ROOT = Path(__file__).resolve().parents[1]
APP_PATH = PROJECT_ROOT / "app.py"

ESCAPED_SUBTITLE = html_lib.escape("Simple, Fast & Intelligent Calculations.")
DIVISION_BY_ZERO_MESSAGE = (
    "Division by zero isn't allowed. Enter a non-zero second number."
)
FIRST_REQUIRED_MESSAGE = "First number is required."
SECOND_REQUIRED_MESSAGE = "Second number is required."


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def start_app() -> AppTest:
    """Start a fresh app session and return the tested app."""
    at = AppTest.from_file(str(APP_PATH), default_timeout=30)
    at.run()
    assert not at.exception
    return at


def rendered_html(at: AppTest) -> str:
    """Return every rendered ``st.html`` payload of the current run.

    The stylesheet is injected through ``st.html`` as a style-only payload, so
    it is excluded here; use :func:`stylesheet_html` to inspect the CSS.
    """
    return "\n".join(
        element.value
        for element in at.html
        if not element.value.lstrip().startswith("<style")
    )


def stylesheet_html(at: AppTest) -> str:
    """Return the CSS payload injected by the app."""
    return "\n".join(
        element.value
        for element in at.html
        if element.value.lstrip().startswith("<style")
    )


def select_operation(at: AppTest, operation: OperationType) -> AppTest:
    """Click one of the four operation buttons."""
    at.button(key=f"op_{operation.value}").click().run()
    assert not at.exception
    return at


def enter_numbers(at: AppTest, left: float | None, right: float | None) -> AppTest:
    """Type a value into each number input (``None`` leaves it empty)."""
    at.number_input(key=state.LEFT_INPUT_KEY).set_value(left).run()
    at.number_input(key=state.RIGHT_INPUT_KEY).set_value(right).run()
    assert not at.exception
    return at


def submit(
    at: AppTest,
    left: float | None,
    right: float | None,
    operation: OperationType | None = None,
) -> AppTest:
    """Select an operation (optional), enter both numbers, and press Calculate."""
    if operation is not None:
        select_operation(at, operation)
    enter_numbers(at, left, right)
    at.button(key="calculate").click().run()
    assert not at.exception
    return at


def result_expression_html(left: float, right: float, operation: OperationType) -> str:
    """Build the exact HTML of the expression line in the result card."""
    return (
        f"{format_operand(left)} "
        f'<span class="expr-op">{operation.symbol}</span> '
        f"{format_operand(right)} "
        '<span class="expr-eq">=</span>'
    )


def history_expression_html(
    left: float,
    right: float,
    operation: OperationType,
    result_text: str,
) -> str:
    """Build the exact HTML of the expression inside a history row."""
    return (
        f"{format_operand(left)} "
        f'<span class="history-op">{operation.symbol}</span> '
        f"{format_operand(right)} "
        '<span class="history-eq">=</span> '
        f'<strong class="history-result">{result_text}</strong>'
    )


# ---------------------------------------------------------------------------
# Initial render
# ---------------------------------------------------------------------------
class TestInitialRender:
    def test_app_renders_without_exceptions_or_default_alerts(self) -> None:
        at = start_app()
        assert len(at.exception) == 0
        assert len(at.error) == 0
        assert len(at.success) == 0

    def test_header_shows_name_subtitle_and_calculator_icon(self) -> None:
        at = start_app()
        page = rendered_html(at)
        assert 'class="hero"' in page
        assert 'class="hero-icon"' in page
        assert "Smart" in page
        assert "Calculator" in page
        assert ESCAPED_SUBTITLE in page

    def test_stylesheet_is_loaded(self) -> None:
        at = start_app()
        css = stylesheet_html(at)
        assert "--font-display" in css
        assert ".st-key-calculator_card" in css

    def test_two_empty_number_inputs_are_shown(self) -> None:
        at = start_app()
        first = at.number_input(key=state.LEFT_INPUT_KEY)
        second = at.number_input(key=state.RIGHT_INPUT_KEY)
        assert first.label == "First number"
        assert second.label == "Second number"
        assert first.value is None
        assert second.value is None

    def test_four_operation_buttons_exist_and_add_is_selected(self) -> None:
        at = start_app()
        assert at.session_state[state.OPERATION_KEY] is OperationType.ADD
        assert at.button(key="op_add").proto.type == "primary"
        for operation in OperationType:
            button = at.button(key=f"op_{operation.value}")
            expected_type = "primary" if operation is OperationType.ADD else "secondary"
            assert button.proto.type == expected_type
            assert operation.symbol in button.label
            assert operation.label in button.label

    def test_action_buttons_are_shown(self) -> None:
        at = start_app()
        assert at.button(key="calculate").label == "Calculate"
        assert at.button(key="clear_inputs").label == "Clear Inputs"

    def test_result_panel_and_history_start_empty(self) -> None:
        at = start_app()
        page = rendered_html(at)
        assert "result-empty" in page
        assert "Your result will appear here" in page
        assert 'class="result-value' not in page
        assert 'class="result-body"' not in page

        assert "No calculations yet" in page
        assert "0 calculations" in page
        assert at.session_state[state.HISTORY_KEY] == []

    def test_clear_history_is_disabled_when_empty(self) -> None:
        at = start_app()
        assert at.button(key="clear_history").proto.disabled is True
        assert "confirm-text" not in rendered_html(at)


# ---------------------------------------------------------------------------
# Required calculation examples
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    ("operation", "left", "right", "result_text"),
    [
        (OperationType.ADD, 10.0, 5.0, "15"),
        (OperationType.SUBTRACT, 10.0, 5.0, "5"),
        (OperationType.MULTIPLY, 10.0, 5.0, "50"),
        (OperationType.DIVIDE, 10.0, 5.0, "2"),
        (OperationType.ADD, 2.5, 1.5, "4"),
    ],
    ids=["10+5=15", "10-5=5", "10x5=50", "10/5=2", "2.5+1.5=4"],
)
def test_required_examples_show_result_and_save_history(
    operation: OperationType,
    left: float,
    right: float,
    result_text: str,
) -> None:
    at = start_app()
    submit(at, left, right, operation)
    page = rendered_html(at)

    # Success message instead of an error.
    assert len(at.error) == 0
    assert [alert.value for alert in at.success] == ["Calculated successfully"]

    # Result card: selected operation, both numbers, final result.
    assert 'class="result-body"' in page
    assert f'<span class="op-chip" data-op="{operation.value}">' in page
    assert result_expression_html(left, right, operation) in page
    assert "Final result" in page
    assert f'<p class="result-value">{result_text}</p>' in page
    assert "<dt>First number</dt>" in page
    assert "<dt>Second number</dt>" in page
    assert "<dt>Operation</dt>" in page
    assert f"<dd>{format_operand(left)}</dd>" in page
    assert f"<dd>{format_operand(right)}</dd>" in page
    assert f"<dd>{operation.label}</dd>" in page
    assert re.search(r"\d{1,2} [A-Z][a-z]{2} \d{4}, \d{2}:\d{2}", page)

    # Placeholder and error states are gone.
    assert "result-empty" not in page
    assert "result-hint" not in page

    # The button for the selected operation is highlighted.
    assert at.button(key=f"op_{operation.value}").proto.type == "primary"

    # History saved the calculation and the row is rendered.
    history = at.session_state[state.HISTORY_KEY]
    assert len(history) == 1
    assert history[0].request == CalculationRequest(operation, left, right)
    assert history[0].result == pytest.approx(float(result_text))
    assert 'class="history-row"' in page
    assert history_expression_html(left, right, operation, result_text) in page
    assert "1 calculation" in page


def test_decimal_operands_keep_their_exact_values_in_the_result_card() -> None:
    at = start_app()
    submit(at, 2.5, 1.5, OperationType.ADD)

    page = rendered_html(at)
    assert "<dd>2.5</dd>" in page
    assert "<dd>1.5</dd>" in page
    assert "<dd>Add</dd>" in page
    calculation = at.session_state[state.LAST_RESULT_KEY]
    assert calculation.request.left == 2.5
    assert calculation.request.right == 1.5
    assert calculation.result == 4.0


def test_negative_and_decimal_multiplication() -> None:
    at = start_app()
    submit(at, -4.0, 2.5, OperationType.MULTIPLY)
    assert '<p class="result-value">-10</p>' in rendered_html(at)
    assert at.session_state[state.LAST_RESULT_KEY].result == -10.0


def test_long_decimal_result_gets_compact_size_class() -> None:
    at = start_app()
    submit(at, 12.5, 4.5, OperationType.DIVIDE)
    page = rendered_html(at)
    assert '<p class="result-value is-long">2.77777777778</p>' in page
    assert (
        history_expression_html(12.5, 4.5, OperationType.DIVIDE, "2.77777777778")
        in page
    )


def test_very_long_result_gets_extra_compact_size_class() -> None:
    at = start_app()
    submit(at, 123456789.0, 987654321.0, OperationType.MULTIPLY)
    expected = format_number(1.21932631113e17)
    assert len(expected) > 15
    assert f'<p class="result-value is-xlong">{expected}</p>' in rendered_html(at)


# ---------------------------------------------------------------------------
# Errors and validation
# ---------------------------------------------------------------------------
def test_dividing_by_zero_shows_friendly_error_and_skips_history() -> None:
    at = start_app()
    submit(at, 10.0, 0.0, OperationType.DIVIDE)
    page = rendered_html(at)

    assert [alert.value for alert in at.error] == [DIVISION_BY_ZERO_MESSAGE]
    assert len(at.success) == 0
    assert at.session_state[state.LAST_ERROR_KEY] == DIVISION_BY_ZERO_MESSAGE
    assert at.session_state[state.LAST_RESULT_KEY] is None
    assert at.session_state[state.HISTORY_KEY] == []

    # Error state instead of a result.
    assert "result-hint" in page
    assert 'class="result-body"' not in page
    assert 'class="result-value' not in page
    assert "result-empty" not in page

    # The failed attempt is not counted as a saved calculation.
    assert "No calculations yet" in page
    assert 'class="history-row"' not in page
    assert at.button(key="clear_history").proto.disabled is True
    # The chosen operation and typed numbers stay put so the user can fix them.
    assert at.session_state[state.OPERATION_KEY] is OperationType.DIVIDE
    assert at.number_input(key=state.LEFT_INPUT_KEY).value == 10.0
    assert at.number_input(key=state.RIGHT_INPUT_KEY).value == 0.0


def test_successful_calculation_replaces_error_and_clears_it() -> None:
    at = start_app()
    submit(at, 10.0, 0.0, OperationType.DIVIDE)
    assert len(at.error) == 1

    enter_numbers(at, 10.0, 2.0)
    at.button(key="calculate").click().run()

    assert not at.exception
    assert len(at.error) == 0
    assert [alert.value for alert in at.success] == ["Calculated successfully"]
    assert at.session_state[state.LAST_ERROR_KEY] is None
    assert '<p class="result-value">5</p>' in rendered_html(at)
    assert len(at.session_state[state.HISTORY_KEY]) == 1


def test_missing_first_number_shows_friendly_error() -> None:
    at = start_app()
    at.button(key="calculate").click().run()

    assert not at.exception
    assert [alert.value for alert in at.error] == [FIRST_REQUIRED_MESSAGE]
    assert len(at.success) == 0
    assert at.session_state[state.HISTORY_KEY] == []
    assert "result-empty" not in rendered_html(at)


def test_missing_second_number_shows_friendly_error() -> None:
    at = start_app()
    submit(at, 7.0, None)

    assert [alert.value for alert in at.error] == [SECOND_REQUIRED_MESSAGE]
    assert at.session_state[state.HISTORY_KEY] == []


def test_failed_calculation_keeps_previous_result_in_history_but_not_in_card() -> None:
    at = start_app()
    submit(at, 10.0, 5.0, OperationType.ADD)

    select_operation(at, OperationType.DIVIDE)
    enter_numbers(at, 10.0, 0.0)
    at.button(key="calculate").click().run()

    page = rendered_html(at)
    # Result card shows the error instead of the old result.
    assert 'class="result-body"' not in page
    assert 'class="result-value' not in page
    assert [alert.value for alert in at.error] == [DIVISION_BY_ZERO_MESSAGE]
    # History still holds the earlier successful calculation.
    history = at.session_state[state.HISTORY_KEY]
    assert len(history) == 1
    assert history[0].result == 15.0
    assert history_expression_html(10.0, 5.0, OperationType.ADD, "15") in page

    # The next success replaces the error again.
    enter_numbers(at, 10.0, 2.0)
    at.button(key="calculate").click().run()
    page = rendered_html(at)
    assert not at.exception
    assert len(at.error) == 0
    assert '<p class="result-value">5</p>' in page
    history = at.session_state[state.HISTORY_KEY]
    assert [entry.result for entry in history] == [5.0, 15.0]
    assert history_expression_html(10.0, 2.0, OperationType.DIVIDE, "5") in page
    # Newest row comes first in the markup.
    assert page.index(
        history_expression_html(10.0, 2.0, OperationType.DIVIDE, "5")
    ) < page.index(history_expression_html(10.0, 5.0, OperationType.ADD, "15"))


def test_unexpected_exception_is_logged_and_shown_as_friendly_message(
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    at = start_app()

    def boom(self: Calculator, request: CalculationRequest) -> Calculation:
        raise RuntimeError("simulated failure")

    monkeypatch.setattr(Calculator, "calculate", boom)
    with caplog.at_level(logging.ERROR):
        submit(at, 10.0, 5.0, OperationType.ADD)

    page = rendered_html(at)
    assert len(at.exception) == 0
    assert [alert.value for alert in at.error] == [UNEXPECTED_ERROR_MESSAGE]
    assert len(at.success) == 0
    assert "result-hint" in page
    assert at.session_state[state.HISTORY_KEY] == []
    assert at.session_state[state.LAST_RESULT_KEY] is None
    assert at.session_state[state.LAST_ERROR_KEY] == UNEXPECTED_ERROR_MESSAGE

    logged = [
        record
        for record in caplog.records
        if record.levelno >= logging.ERROR and record.exc_info
    ]
    assert logged, "expected the unexpected exception to be logged"
    assert "simulated failure" in str(logged[0].exc_info[1])
    assert "Unexpected error while calculating" in logged[0].getMessage()


# ---------------------------------------------------------------------------
# Operation selection and Clear Inputs
# ---------------------------------------------------------------------------
def test_operation_buttons_switch_selection_without_clearing_inputs() -> None:
    at = start_app()
    enter_numbers(at, 10.0, 5.0)

    for operation in OperationType:
        select_operation(at, operation)
        assert at.session_state[state.OPERATION_KEY] is operation
        assert at.button(key=f"op_{operation.value}").proto.type == "primary"
        for other in OperationType:
            if other is not operation:
                assert at.button(key=f"op_{other.value}").proto.type == "secondary"
        # Typed operands survive switching operations.
        assert at.number_input(key=state.LEFT_INPUT_KEY).value == 10.0
        assert at.number_input(key=state.RIGHT_INPUT_KEY).value == 5.0
        assert at.session_state[state.HISTORY_KEY] == []


def test_clear_inputs_resets_display_but_keeps_history_and_operation() -> None:
    at = start_app()
    submit(at, 10.0, 2.0, OperationType.DIVIDE)

    at.button(key="clear_inputs").click().run()

    page = rendered_html(at)
    assert not at.exception
    assert at.number_input(key=state.LEFT_INPUT_KEY).value is None
    assert at.number_input(key=state.RIGHT_INPUT_KEY).value is None
    assert at.session_state[state.LAST_RESULT_KEY] is None
    assert at.session_state[state.LAST_ERROR_KEY] is None
    assert "result-empty" in page
    assert "Your result will appear here" in page
    # History and the selected operation are intentionally kept.
    assert len(at.session_state[state.HISTORY_KEY]) == 1
    assert history_expression_html(10.0, 2.0, OperationType.DIVIDE, "5") in page
    assert at.session_state[state.OPERATION_KEY] is OperationType.DIVIDE
    assert at.button(key="op_divide").proto.type == "primary"


def test_clear_inputs_also_dismisses_an_error() -> None:
    at = start_app()
    at.button(key="calculate").click().run()
    assert len(at.error) == 1

    at.button(key="clear_inputs").click().run()

    assert len(at.error) == 0
    assert "result-empty" in rendered_html(at)


# ---------------------------------------------------------------------------
# History
# ---------------------------------------------------------------------------
def test_history_shows_newest_first_and_persists_across_reruns() -> None:
    at = start_app()
    submit(at, 10.0, 5.0, OperationType.ADD)
    select_operation(at, OperationType.SUBTRACT)
    at.button(key="calculate").click().run()
    select_operation(at, OperationType.MULTIPLY)
    at.button(key="calculate").click().run()

    history = at.session_state[state.HISTORY_KEY]
    assert [entry.result for entry in history] == [50.0, 5.0, 15.0]
    # Newest first: timestamps never go backwards.
    assert history[0].created_at >= history[1].created_at >= history[2].created_at

    page = rendered_html(at)
    positions = [
        page.index(history_expression_html(10.0, 5.0, operation, result))
        for operation, result in [
            (OperationType.MULTIPLY, "50"),
            (OperationType.SUBTRACT, "5"),
            (OperationType.ADD, "15"),
        ]
    ]
    assert positions == sorted(positions)
    assert "3 calculations" in page
    assert at.button(key="clear_history").proto.disabled is False

    # A plain rerun (no interaction) keeps the history, result, and inputs.
    at.run()
    assert not at.exception
    assert [entry.result for entry in at.session_state[state.HISTORY_KEY]] == [
        50.0,
        5.0,
        15.0,
    ]
    assert '<p class="result-value">50</p>' in rendered_html(at)
    assert at.number_input(key=state.LEFT_INPUT_KEY).value == 10.0
    assert at.number_input(key=state.RIGHT_INPUT_KEY).value == 5.0


def test_history_is_capped_at_fifty_entries() -> None:
    at = start_app()
    calculator = Calculator()
    seeded = [
        calculator.calculate(CalculationRequest(OperationType.ADD, float(index), 1.0))
        for index in range(state.MAX_HISTORY)
    ]
    assert len(seeded) == 50
    # Hand the app its own list: history is updated in place, so ``seeded``
    # must stay untouched as the reference snapshot for the assertions below.
    at.session_state[state.HISTORY_KEY] = list(seeded)
    at.run()
    assert len(at.session_state[state.HISTORY_KEY]) == 50

    # One more successful calculation pushes out the oldest entry
    # (the last item of the seeded list sits at the bottom of history).
    submit(at, 1000.0, 1.0, OperationType.MULTIPLY)

    page = rendered_html(at)
    history = at.session_state[state.HISTORY_KEY]
    assert len(history) == state.MAX_HISTORY
    assert history[0].result == 1000.0
    assert history[0].request.operation is OperationType.MULTIPLY
    assert history[1:] == seeded[:-1]
    assert seeded[-1] not in history
    assert history_expression_html(1000.0, 1.0, OperationType.MULTIPLY, "1000") in page
    assert "50 calculations" in page
    assert "latest 50 kept" in page


def test_clear_history_opens_inline_confirmation_and_cancel_keeps_history() -> None:
    at = start_app()
    submit(at, 10.0, 5.0, OperationType.ADD)
    select_operation(at, OperationType.SUBTRACT)
    at.button(key="calculate").click().run()

    at.button(key="clear_history").click().run()

    page = rendered_html(at)
    assert not at.exception
    assert "confirm-text" in page
    assert "Clear all 2 saved calculations? This can't be undone." in page
    assert at.button(key="confirm_clear_yes").label == "Yes, clear"
    assert at.button(key="confirm_clear_no").label == "Cancel"
    # While confirming, the Clear History button is disabled and nothing is lost.
    assert at.button(key="clear_history").proto.disabled is True
    assert len(at.session_state[state.HISTORY_KEY]) == 2
    assert at.session_state[state.CONFIRM_CLEAR_KEY] is True

    at.button(key="confirm_clear_no").click().run()

    page = rendered_html(at)
    assert not at.exception
    assert "confirm-text" not in page
    assert at.session_state[state.CONFIRM_CLEAR_KEY] is False
    assert len(at.session_state[state.HISTORY_KEY]) == 2
    assert history_expression_html(10.0, 5.0, OperationType.SUBTRACT, "5") in page
    assert at.button(key="clear_history").proto.disabled is False


def test_confirming_clear_history_empties_history_keeps_result_and_toasts() -> None:
    at = start_app()
    submit(at, 10.0, 5.0, OperationType.ADD)
    select_operation(at, OperationType.MULTIPLY)
    at.button(key="calculate").click().run()

    at.button(key="clear_history").click().run()
    at.button(key="confirm_clear_yes").click().run()

    page = rendered_html(at)
    assert not at.exception
    assert at.session_state[state.HISTORY_KEY] == []
    assert at.session_state[state.CONFIRM_CLEAR_KEY] is False
    assert "No calculations yet" in page
    assert "0 calculations" in page
    assert "confirm-text" not in page
    assert 'class="history-row"' not in page
    assert at.button(key="clear_history").proto.disabled is True

    # The current result card stays on screen.
    assert at.session_state[state.LAST_RESULT_KEY] is not None
    assert '<p class="result-value">50</p>' in page
    assert [alert.value for alert in at.success] == ["Calculated successfully"]

    # Feedback toast is emitted.
    assert [toast.value for toast in at.toast] == ["History cleared"]


def test_successful_calculation_closes_an_open_clear_confirmation() -> None:
    at = start_app()
    submit(at, 10.0, 5.0, OperationType.ADD)
    at.button(key="clear_history").click().run()
    assert at.session_state[state.CONFIRM_CLEAR_KEY] is True

    select_operation(at, OperationType.ADD)
    enter_numbers(at, 2.0, 3.0)
    at.button(key="calculate").click().run()

    page = rendered_html(at)
    assert at.session_state[state.CONFIRM_CLEAR_KEY] is False
    assert "confirm-text" not in page
    history = at.session_state[state.HISTORY_KEY]
    assert [entry.result for entry in history] == [5.0, 15.0]


def test_history_survives_an_unexpected_exception() -> None:
    at = start_app()
    submit(at, 10.0, 5.0, OperationType.ADD)
    at.button(key="clear_history").click().run()

    def boom(self: Calculator, request: CalculationRequest) -> Calculation:
        raise ValueError("simulated failure")

    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(Calculator, "calculate", boom)
        enter_numbers(at, 1.0, 2.0)
        at.button(key="calculate").click().run()

    assert len(at.exception) == 0
    assert [alert.value for alert in at.error] == [UNEXPECTED_ERROR_MESSAGE]
    assert [entry.result for entry in at.session_state[state.HISTORY_KEY]] == [15.0]
    # The failed attempt leaves the previous result untouched.
    assert at.session_state[state.LAST_RESULT_KEY].result == 15.0
