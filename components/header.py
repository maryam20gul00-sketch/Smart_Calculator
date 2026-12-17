"""Header component: brand icon, application name, and subtitle."""

from __future__ import annotations

import streamlit as st

# The calculator glyph inside .hero-icon is drawn by assets/style.css (as a
# CSS background image) because st.html's sanitizer removes inline SVG.
_HEADER_HTML = """
<header class="hero">
  <div class="hero-icon" aria-hidden="true"></div>
  <div class="hero-copy">
    <p class="hero-eyebrow">Precision, made simple</p>
    <h1 class="hero-title">Smart <span class="hero-gradient">Calculator</span></h1>
    <p class="hero-subtitle">Simple, Fast &amp; Intelligent Calculations.</p>
  </div>
  <div class="hero-badges" aria-hidden="true">
    <span class="hero-badge"><span class="hero-badge-dot"></span>4 operations</span>
    <span class="hero-badge">
      <span class="hero-badge-dot hero-badge-dot--cyan"></span>Session history
    </span>
  </div>
</header>
"""


def render_header() -> None:
    """Render the Smart Calculator hero header."""
    st.html(_HEADER_HTML)
