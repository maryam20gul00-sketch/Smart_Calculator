"""Smart Calculator — Streamlit entry point.

Run with::

    streamlit run app.py

This module is the controller: it configures the page, loads the stylesheet,
composes the components, and connects the interface to the pure calculation
domain in :mod:`calculator`. It contains no arithmetic itself.
"""

from __future__ import annotations

import logging
from pathlib import Path

import streamlit as st

from calculator import CalculationRequest, Calculator, CalculatorError
from components import (
    render_calculator_form,
    render_footer,
    render_header,
    render_history,
    render_result_panel,
)
from utils import session_state as state

BASE_DIR = Path(__file__).resolve().parent
STYLES_PATH = BASE_DIR / "assets" / "style.css"

UNEXPECTED_ERROR_MESSAGE = "Something went wrong while calculating. Please try again."

logger = logging.getLogger(__name__)


def configure_page() -> None:
    """Set the browser tab title, icon, and layout (must run first)."""
    st.set_page_config(
        page_title="Smart Calculator",
        page_icon="🧮",
        layout="wide",
        initial_sidebar_state="collapsed",
    )


def load_styles() -> None:
    """Inject ``assets/style.css`` as an app-wide stylesheet.

    ``st.html`` wraps a ``Path`` to a CSS file in ``<style>`` tags and sends
    style-only content to the event container, so nothing is rendered inline
    and no ``unsafe_allow_html`` is needed.
    """
    st.html(STYLES_PATH)


def _handle_submission(request: CalculationRequest) -> None:
    """Calculate a request and update session state with the outcome.

    Known failures become a friendly message in the result card; unexpected
    failures are logged and replaced with a generic message. Failed
    calculations are never added to history.
    """
    calculator = Calculator()

    try:
        calculation = calculator.calculate(request)
    except CalculatorError as exc:
        state.set_last_error(str(exc))
    except Exception:
        logger.exception("Unexpected error while calculating %r", request)
        state.set_last_error(UNEXPECTED_ERROR_MESSAGE)
    else:
        state.set_last_result(calculation)
        state.clear_last_error()
        state.add_history_entry(calculation)
        # A successful calculation starts a fresh interaction; close any
        # lingering "clear history" confirmation.
        state.cancel_clear_history()


def main() -> None:
    """Render the whole Smart Calculator page."""
    configure_page()
    load_styles()
    state.init_session_state()

    render_header()

    calculator_column, result_column = st.columns([1.1, 1], gap="large")

    with calculator_column:
        request = render_calculator_form()

    # Handle the submission before drawing the result panel and history so
    # the new result and history entry appear in the same run (no st.rerun).
    if request is not None:
        _handle_submission(request)

    with result_column:
        render_result_panel(state.get_last_result(), state.get_last_error())

    render_history(state.get_history(), state.get_confirm_clear())
    render_footer()


if __name__ == "__main__":
    main()
