"""Small presentational helpers shared by the UI components."""

from __future__ import annotations

import html

import streamlit as st


def render_section_header(title: str, subtitle: str) -> None:
    """Render a card heading with a short supporting line."""
    st.html(
        '<div class="section-heading">'
        f"<h2>{html.escape(title)}</h2>"
        f"<p>{html.escape(subtitle)}</p>"
        "</div>"
    )


def render_footer() -> None:
    """Render the page footer."""
    st.html(
        '<footer class="app-footer">'
        '<span><span class="footer-dot" aria-hidden="true"></span>'
        "Built with Streamlit</span>"
        '<span class="footer-sep" aria-hidden="true">•</span>'
        "<span>History is stored only in this browser session</span>"
        "</footer>"
    )
