"""Session-state helpers for Smart Calculator.

This is the only module that knows the raw session-state keys. Keeping all
reads and writes here makes the state easy to follow and test.
"""

from __future__ import annotations

import streamlit as st

from calculator.models import Calculation, OperationType

HISTORY_KEY = "history"
LAST_RESULT_KEY = "last_result"
LAST_ERROR_KEY = "last_error"
CONFIRM_CLEAR_KEY = "confirm_clear"
OPERATION_KEY = "calc_operation"
LEFT_INPUT_KEY = "calc_left"
RIGHT_INPUT_KEY = "calc_right"

MAX_HISTORY = 50
DEFAULT_OPERATION = OperationType.ADD


# ---------------------------------------------------------------------------
# Initialisation
# ---------------------------------------------------------------------------
def init_session_state() -> None:
    """Create app-owned state keys once, before any widget is rendered.

    Widget keys (``calc_left`` / ``calc_right``) are intentionally not seeded
    here; their initial values come from the widget ``value=None`` arguments.
    """
    st.session_state.setdefault(HISTORY_KEY, [])
    st.session_state.setdefault(LAST_RESULT_KEY, None)
    st.session_state.setdefault(LAST_ERROR_KEY, None)
    st.session_state.setdefault(CONFIRM_CLEAR_KEY, False)
    st.session_state.setdefault(OPERATION_KEY, DEFAULT_OPERATION)


# ---------------------------------------------------------------------------
# Operation selection
# ---------------------------------------------------------------------------
def get_selected_operation() -> OperationType:
    """Return the selected operation, falling back to addition."""
    value = st.session_state.get(OPERATION_KEY, DEFAULT_OPERATION)
    if isinstance(value, OperationType):
        return value
    try:
        return OperationType(value)
    except ValueError:
        return DEFAULT_OPERATION


def select_operation(operation: OperationType) -> None:
    """Button callback: remember which operation the user picked."""
    st.session_state[OPERATION_KEY] = operation


# ---------------------------------------------------------------------------
# Result and error state
# ---------------------------------------------------------------------------
def get_last_result() -> Calculation | None:
    """Return the most recent successful calculation, if any."""
    return st.session_state.get(LAST_RESULT_KEY)


def set_last_result(calculation: Calculation) -> None:
    """Store the most recent successful calculation."""
    st.session_state[LAST_RESULT_KEY] = calculation


def get_last_error() -> str | None:
    """Return the message for the most recent failed calculation, if any."""
    return st.session_state.get(LAST_ERROR_KEY)


def set_last_error(message: str) -> None:
    """Store a friendly error message for the result panel."""
    st.session_state[LAST_ERROR_KEY] = message


def clear_last_error() -> None:
    """Remove any displayed error message."""
    st.session_state[LAST_ERROR_KEY] = None


# ---------------------------------------------------------------------------
# History
# ---------------------------------------------------------------------------
def get_history() -> list[Calculation]:
    """Return the in-session history, newest first."""
    return st.session_state[HISTORY_KEY]


def add_history_entry(calculation: Calculation) -> None:
    """Prepend a calculation to history and keep only the newest entries."""
    history = st.session_state[HISTORY_KEY]
    history.insert(0, calculation)
    del history[MAX_HISTORY:]


def get_confirm_clear() -> bool:
    """Return whether the clear-history confirmation is visible."""
    return bool(st.session_state.get(CONFIRM_CLEAR_KEY, False))


def request_clear_history() -> None:
    """Button callback: show the inline clear-history confirmation."""
    st.session_state[CONFIRM_CLEAR_KEY] = True


def cancel_clear_history() -> None:
    """Button callback: hide the clear-history confirmation."""
    st.session_state[CONFIRM_CLEAR_KEY] = False


def clear_history() -> None:
    """Button callback: remove every saved calculation.

    The current result card is kept; only the history list is cleared.
    """
    st.session_state[HISTORY_KEY] = []
    st.session_state[CONFIRM_CLEAR_KEY] = False
    st.toast("History cleared", icon=":material/delete:")


# ---------------------------------------------------------------------------
# Inputs
# ---------------------------------------------------------------------------
def clear_inputs() -> None:
    """Button callback: reset both number inputs and the result panel.

    Callbacks run before the script reruns, so assigning to the widget keys
    here is the supported way to reset the inputs programmatically.
    """
    st.session_state[LEFT_INPUT_KEY] = None
    st.session_state[RIGHT_INPUT_KEY] = None
    st.session_state[LAST_RESULT_KEY] = None
    st.session_state[LAST_ERROR_KEY] = None
    st.session_state[CONFIRM_CLEAR_KEY] = False
