"""Calculator form and result panel components.

These functions only render widgets and translate widget values into a
:class:`CalculationRequest`. They never perform arithmetic; ``app.py`` passes
the request to the :class:`Calculator` service.
"""

from __future__ import annotations

import html

import streamlit as st

from calculator import Calculation, CalculationRequest, OperationType
from calculator.operations import Calculator
from components.ui import render_section_header
from utils import session_state as state
from utils.formatting import (
    format_number,
    format_operand,
    format_timestamp,
)

_OPERATION_HELP: dict[OperationType, str] = {
    OperationType.ADD: "Add the second number to the first (+).",
    OperationType.SUBTRACT: "Subtract the second number from the first (−).",
    OperationType.MULTIPLY: "Multiply the first number by the second (×).",
    OperationType.DIVIDE: "Divide the first number by the second (÷).",
}


# ---------------------------------------------------------------------------
# Calculator form
# ---------------------------------------------------------------------------
def _render_operation_buttons(selected: OperationType) -> None:
    """Render the four operation buttons as one selectable group."""
    st.html('<p class="field-label">Operation</p>')

    with st.container(key="operation_grid"):
        for operation in Calculator.supported_operations():
            st.button(
                f"{operation.symbol}  {operation.label}",
                key=f"op_{operation.value}",
                type="primary" if operation is selected else "secondary",
                on_click=state.select_operation,
                args=(operation,),
                width="stretch",
                help=_OPERATION_HELP[operation],
            )


def _render_number_inputs() -> tuple[float | None, float | None]:
    """Render the two operand inputs and return their current values."""
    left_column, right_column = st.columns(2, gap="medium")

    with left_column:
        first = st.number_input(
            "First number",
            value=None,
            step=1.0,
            format="%.10g",
            placeholder="e.g. 12.5",
            key=state.LEFT_INPUT_KEY,
        )

    with right_column:
        second = st.number_input(
            "Second number",
            value=None,
            step=1.0,
            format="%.10g",
            placeholder="e.g. 4.5",
            key=state.RIGHT_INPUT_KEY,
        )

    return first, second


def _render_action_buttons() -> bool:
    """Render Calculate and Clear Inputs; return True if Calculate was clicked."""
    calculate_column, clear_column = st.columns(
        [1.55, 1], gap="small", vertical_alignment="center"
    )

    with calculate_column:
        submitted = st.button(
            "Calculate",
            key="calculate",
            type="primary",
            icon=":material/calculate:",
            width="stretch",
        )

    with clear_column:
        st.button(
            "Clear Inputs",
            key="clear_inputs",
            icon=":material/restart_alt:",
            on_click=state.clear_inputs,
            width="stretch",
        )

    return submitted


def render_calculator_form() -> CalculationRequest | None:
    """Render the calculator card and return a request when Calculate is clicked."""
    selected = state.get_selected_operation()

    with st.container(key="calculator_card"):
        render_section_header(
            "New calculation",
            "Choose an operation and enter two numbers.",
        )
        _render_operation_buttons(selected)
        first, second = _render_number_inputs()
        submitted = _render_action_buttons()
        st.html(
            '<p class="form-hint">Decimals are welcome — use a dot, like '
            "<code>2.5</code>. Both fields accept negative numbers.</p>"
        )

    if not submitted:
        return None

    # ``None`` values are passed through on purpose: Calculator validates them
    # and raises a friendly "First number is required." style message.
    return CalculationRequest(operation=selected, left=first, right=second)


# ---------------------------------------------------------------------------
# Result panel
# ---------------------------------------------------------------------------
def _render_result_empty() -> None:
    """Show the placeholder state before any calculation has succeeded."""
    # The glyph inside .result-empty-icon is a CSS background image
    # (assets/style.css); st.html's sanitizer removes inline SVG.
    st.html(
        '<div class="result-empty">'
        '<div class="result-empty-icon" aria-hidden="true"></div>'
        '<p class="result-empty-title">Your result will appear here</p>'
        '<p class="result-empty-hint">Choose an operation, enter two numbers, '
        "and press <strong>Calculate</strong>.</p>"
        "</div>"
    )


def _render_result_error(message: str) -> None:
    """Show a friendly error message in place of the previous result."""
    st.error(message, icon=":material/error:")
    st.html(
        '<p class="result-hint">Check the values above, adjust what\'s needed, '
        "and press <strong>Calculate</strong> again.</p>"
    )


def _render_result_success(calculation: Calculation) -> None:
    """Show the operation, both operands, the final result, and a status pill."""
    request = calculation.request
    operation = request.operation
    symbol = html.escape(operation.symbol)
    label = html.escape(operation.label)
    result_text = format_number(calculation.result)
    # Shrink the headline in steps as the printed result gets longer so a
    # number such as "2.77777777778" never breaks in the middle.
    if len(result_text) > 15:
        size_class = " is-xlong"
    elif len(result_text) > 10:
        size_class = " is-long"
    else:
        size_class = ""

    st.html(
        f'<div class="result-body" data-op="{operation.value}">'
        '<div class="result-topline">'
        f'<span class="op-chip" data-op="{operation.value}">'
        f'<span class="op-chip-symbol">{symbol}</span>{label}</span>'
        '<span class="result-time">'
        f"{html.escape(format_timestamp(calculation.created_at))}</span>"
        "</div>"
        '<p class="result-expression">'
        f"{html.escape(format_operand(request.left))} "
        f'<span class="expr-op">{symbol}</span> '
        f"{html.escape(format_operand(request.right))} "
        '<span class="expr-eq">=</span>'
        "</p>"
        '<p class="result-caption">Final result</p>'
        f'<p class="result-value{size_class}">'
        f"{html.escape(result_text)}</p>"
        '<dl class="result-facts">'
        '<div class="result-fact">'
        "<dt>First number</dt>"
        f"<dd>{html.escape(format_operand(request.left))}</dd>"
        "</div>"
        '<div class="result-fact">'
        "<dt>Second number</dt>"
        f"<dd>{html.escape(format_operand(request.right))}</dd>"
        "</div>"
        '<div class="result-fact">'
        "<dt>Operation</dt>"
        f"<dd>{label}</dd>"
        "</div>"
        "</dl>"
        "</div>"
    )
    st.success("Calculated successfully", icon=":material/check_circle:")


def render_result_panel(calculation: Calculation | None, error: str | None) -> None:
    """Render the result card: error first, then latest result, then empty state."""
    with st.container(key="result_panel"):
        st.html(
            '<div class="panel-eyebrow"><span class="eyebrow-dot" aria-hidden="true">'
            "</span>Result</div>"
        )

        if error:
            _render_result_error(error)
        elif calculation is not None:
            _render_result_success(calculation)
        else:
            _render_result_empty()
