"""History panel component: header, clear controls, rows, and empty state."""

from __future__ import annotations

import html

import streamlit as st

from calculator.models import Calculation
from utils import session_state as state
from utils.formatting import format_number, format_operand, format_timestamp


def _pluralize(count: int) -> str:
    return "calculation" if count == 1 else "calculations"


def _build_history_row(calculation: Calculation) -> str:
    """Build the escaped HTML for one saved calculation."""
    request = calculation.request
    operation = request.operation

    return (
        f'<div class="history-row" data-op="{operation.value}" role="listitem">'
        f'<span class="history-chip" data-op="{operation.value}" aria-hidden="true">'
        f"{html.escape(operation.symbol)}</span>"
        '<div class="history-body">'
        '<p class="history-expression">'
        f"{html.escape(format_operand(request.left))} "
        f'<span class="history-op">{html.escape(operation.symbol)}</span> '
        f"{html.escape(format_operand(request.right))} "
        '<span class="history-eq">=</span> '
        '<strong class="history-result">'
        f"{html.escape(format_number(calculation.result))}</strong>"
        "</p>"
        f'<p class="history-meta">{html.escape(operation.label)}</p>'
        "</div>"
        '<time class="history-time">'
        f"{html.escape(format_timestamp(calculation.created_at))}</time>"
        "</div>"
    )


def _build_history_rows(history: list[Calculation]) -> str:
    """Build the full list of history rows, newest first."""
    rows = "".join(_build_history_row(calculation) for calculation in history)
    return f'<div class="history-rows" role="list">{rows}</div>'


def _render_empty_history() -> None:
    # The glyph inside .history-empty-icon is a CSS background image
    # (assets/style.css); st.html's sanitizer removes inline SVG.
    st.html(
        '<div class="history-empty">'
        '<div class="history-empty-icon" aria-hidden="true"></div>'
        '<p class="history-empty-title">No calculations yet</p>'
        '<p class="history-empty-hint">Your results will be saved here for '
        "this session.</p>"
        "</div>"
    )


def _render_confirm_row(count: int) -> None:
    """Show the inline confirmation before clearing saved calculations."""
    text_column, yes_column, cancel_column = st.columns(
        [2.2, 1.1, 0.8], gap="small", vertical_alignment="center"
    )

    with text_column:
        st.html(
            '<p class="confirm-text">'
            f"Clear all {count} saved {_pluralize(count)}? This can't be undone."
            "</p>"
        )

    with yes_column:
        st.button(
            "Yes, clear",
            key="confirm_clear_yes",
            type="primary",
            icon=":material/delete:",
            on_click=state.clear_history,
            width="stretch",
        )

    with cancel_column:
        st.button(
            "Cancel",
            key="confirm_clear_no",
            on_click=state.cancel_clear_history,
            width="stretch",
        )


def render_history(history: list[Calculation], confirm_clear: bool) -> None:
    """Render the history section from the current session state."""
    count = len(history)
    show_confirmation = confirm_clear and count > 0

    with st.container(key="history_section"):
        heading_column, action_column = st.columns(
            [2.2, 1], gap="medium", vertical_alignment="center"
        )

        with heading_column:
            st.html(
                '<div class="history-heading">'
                "<h2>History</h2>"
                f'<span class="history-count">{count} {_pluralize(count)}</span>'
                '<span class="history-note">Newest first · latest 50 kept</span>'
                "</div>"
            )

        with action_column:
            st.button(
                "Clear History",
                key="clear_history",
                icon=":material/delete_sweep:",
                on_click=state.request_clear_history,
                disabled=count == 0 or show_confirmation,
                width="stretch",
            )

        if show_confirmation:
            with st.container(key="confirm_clear_row"):
                _render_confirm_row(count)

        with st.container(key="history_list"):
            if history:
                st.html(_build_history_rows(history))
            else:
                _render_empty_history()
