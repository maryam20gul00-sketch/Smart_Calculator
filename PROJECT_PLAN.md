# Smart Calculator — Project Blueprint & UI Specification

**Version:** 1.0 (planning only — no implementation code written)
**Date:** 17 December 2026
**Tech stack:** Python 3.11+ (3.14 works), Streamlit 1.68.x, pytest (dev)

---

## 0. Pre-flight notes

1. **The workspace `D:\AI-Saylani\Smart Calculator` is currently empty.** No basic calculator file was found. This blueprint assumes the standard four-operation version (add, subtract, multiply, divide). If you have the original code elsewhere, share it before Phase 1 so its behaviour can be preserved.
2. **Streamlit is not installed** in any Python found on this machine. Installation happens in Phase 0 using a virtual environment. Streamlit 1.68.0 supports Python 3.11–3.15, so both local interpreters (3.12 and 3.14) work; 3.14 is the default, 3.12 is the conservative choice.
3. **History scope:** in-memory, per browser session (resets on refresh/close). Persistent storage is explicitly out of scope for v1.
4. **Nothing is implemented until you approve this blueprint.**

---

## 1. Project Architecture

### 1.1 Architectural style

A **layered single-page application**: presentation on top, a thin state layer, and a pure-Python calculation core underneath. It is deliberately small — no database, no API server, no JavaScript framework, no custom Streamlit component.

| Layer | Folders / files | Knows about | Must never |
|---|---|---|---|
| **Presentation** | `app.py`, `components/`, `assets/style.css`, `.streamlit/config.toml` | Streamlit, `calculator` public API, `utils` | Do arithmetic or mutate history directly |
| **State / application** | `utils/session_state.py` | `st.session_state`, `Calculation` | Contain maths or UI markup |
| **Domain** | `calculator/` | Python standard library, `utils.validators` | Import Streamlit or render anything |
| **Utilities** | `utils/validators.py`, `utils/formatting.py` | `calculator.models`, `calculator.exceptions` | Import `calculator.operations` or Streamlit UI |

**Dependency direction:** `app.py → components → utils.session_state → calculator` and `calculator.operations → utils.validators → calculator.models / calculator.exceptions`. The calculation core has no Streamlit imports, so it can be unit-tested and reused later in a CLI or API.

### 1.2 How Streamlit shapes the design

- Streamlit **reruns `app.py` from top to bottom** on every interaction. Local variables disappear between runs; only `st.session_state` survives.
- **Forms** (`st.form`) batch the operation choice and both numbers into one rerun when Calculate is pressed. Typing does not recompute anything.
- **`st.session_state`** is the single source of truth for the current result, the last error, and history. This is what makes the result and history survive unrelated reruns (such as opening the clear-history confirmation).
- **Calculation is synchronous** and takes microseconds, so no spinners, queues, or caching are needed.
- **Classes and enums live in `calculator/` modules, never in `app.py`.** Streamlit re-executes `app.py` each run but caches imported modules; defining a dataclass in `app.py` would recreate the class each rerun and break `isinstance`/equality checks and widget option matching.

### 1.3 OOP approach (right-sized)

- `OperationType` — enum of the four operations with display metadata.
- `CalculationRequest` / `Calculation` — frozen dataclasses (immutable value objects).
- `Calculator` — stateless service class that validates, dispatches to four pure functions, and returns a `Calculation`.
- Exception hierarchy — `CalculatorError` and three specific subclasses.
- The UI is **not** wrapped in classes. Streamlit is function-oriented; small render functions are simpler and compose better. OOP is used where it adds value: the calculation domain.

### 1.4 Architecture at a glance

```
                 Browser (desktop / mobile)
                            │  form submit, button clicks
                            ▼
  ┌─────────────────────────────────────────────────────────┐
  │ app.py  (controller: page config, CSS, orchestration)   │
  └───────┬───────────────────────────────┬─────────────────┘
          │ returns CalculationRequest    │ reads / writes
          ▼                               ▼
  ┌───────────────────┐         ┌──────────────────────────┐
  │ components/       │         │ utils/session_state.py   │
  │  header.py        │         │  history, last_result,   │
  │  calculator_ui.py │         │  last_error, confirm flag│
  │  history.py       │         └────────────┬─────────────┘
  └───────────────────┘                      │ stores
                                             ▼
                                    st.session_state (per tab)
          │
          ▼  Calculator.calculate(request)
  ┌─────────────────────────────────────────────────────────┐
  │ calculator/                                             │
  │  operations.py   add · subtract · multiply · divide     │
  │                  Calculator (registry + validation)     │
  │  models.py       OperationType, CalculationRequest,     │
  │                  Calculation                            │
  │  exceptions.py   CalculatorError hierarchy              │
  └─────────────────────────────────────────────────────────┘
          │ uses
          ▼
  utils/validators.py   utils/formatting.py   (pure helpers)
```

---

## 2. Folder Structure & Purpose of Every File

```
smart_calculator/
├── app.py
├── requirements.txt
├── requirements-dev.txt
├── README.md
├── .gitignore
├── PROJECT_PLAN.md
│
├── .streamlit/
│   └── config.toml
│
├── calculator/
│   ├── __init__.py
│   ├── exceptions.py
│   ├── models.py
│   └── operations.py
│
├── components/
│   ├── __init__.py
│   ├── header.py
│   ├── calculator_ui.py
│   └── history.py
│
├── utils/
│   ├── __init__.py
│   ├── validators.py
│   ├── formatting.py
│   └── session_state.py
│
├── assets/
│   └── style.css
│
└── tests/
    ├── test_operations.py
    ├── test_validators.py
    ├── test_formatting.py
    └── test_app.py
```

| Path | Purpose |
|---|---|
| `app.py` | Entry point for `streamlit run app.py`. Sets page config, injects CSS, initialises session state, composes the header, form, result panel and history, and maps exceptions to friendly messages. Contains no arithmetic. |
| `requirements.txt` | Runtime dependency: `streamlit>=1.68,<2.0`. |
| `requirements-dev.txt` | Includes `-r requirements.txt` plus `pytest` and `ruff` for tests and linting. |
| `README.md` | Project overview, screenshot/GIF, features, quick-start, folder map, architecture summary, testing commands, roadmap. |
| `.gitignore` | Ignores `.venv/`, `__pycache__/`, `*.pyc`, `.pytest_cache/`, `.ruff_cache/`, `.streamlit/secrets.toml`, `.env`, OS files. **Does not ignore** `.streamlit/config.toml` (the theme is part of the app). |
| `PROJECT_PLAN.md` | This blueprint. |
| `.streamlit/config.toml` | Native dark theme: base colours, accent, fonts, radii, borders. Preferred over CSS hacks for widget styling. Contains no secrets. |
| `calculator/__init__.py` | Re-exports the public domain API (`Calculator`, `OperationType`, `Calculation`, `CalculationRequest`, exceptions) so callers use one clean import path. |
| `calculator/exceptions.py` | Exception hierarchy: `CalculatorError`, `InvalidInputError`, `DivisionByZeroError`, `ResultOutOfRangeError`. No imports; leaf module. |
| `calculator/models.py` | `OperationType` enum and frozen dataclasses `CalculationRequest`, `Calculation`. Immutable, display-agnostic, Streamlit-free. No project imports. |
| `calculator/operations.py` | Four pure functions (`add`, `subtract`, `multiply`, `divide`) and the `Calculator` service class that validates inputs, dispatches via a registry, checks for overflow, and builds `Calculation` records. |
| `components/__init__.py` | Re-exports the render functions for tidy imports in `app.py`. |
| `components/header.py` | Renders the branded header (badge, title, subtitle). Presentation only. |
| `components/calculator_ui.py` | `render_calculator_form()` (operation selector, two number inputs, Calculate button) and `render_result_panel()` (empty, success, error states). Returns a `CalculationRequest` on submit; performs no maths. |
| `components/history.py` | Renders the history header, count, Clear History control with inline confirmation, empty state, and history rows. Wires buttons to state callbacks. |
| `utils/__init__.py` | Marks the package; optionally re-exports helpers. |
| `utils/validators.py` | Input validation: numeric type check, bool rejection, finite check, optional text-to-float parsing for future inputs/tests. Raises `InvalidInputError`. |
| `utils/formatting.py` | Display helpers: number formatting (floating-point cleanup, scientific notation), expression text, timestamp formatting. No Streamlit imports. |
| `utils/session_state.py` | The only module that touches Streamlit session-state keys. Initialises state, reads/writes history, result and error, enforces the history cap, and exposes clear-history callbacks. |
| `assets/style.css` | Custom look: gradient background, glass cards, typography, result display, history rows, operation accents, animations, responsive breakpoints, reduced-motion support. Loaded once via `st.html(Path(...))`. |
| `tests/test_operations.py` | Unit tests for the four operations, dispatch, division by zero, invalid inputs, overflow, registry completeness. |
| `tests/test_validators.py` | Unit tests for validation rules and exception types/messages. |
| `tests/test_formatting.py` | Unit tests for floating-point formatting, scientific notation, negative zero, expressions, timestamps. |
| `tests/test_app.py` | Streamlit `AppTest` smoke tests: page renders, a calculation adds a history entry, division by zero shows an error and adds nothing, clear history empties the list. |

**Why these additions to the suggested structure:** `.streamlit/config.toml` (native theming), `calculator/models.py` and `calculator/exceptions.py` (keeps `operations.py` focused and avoids circular imports), `utils/formatting.py` (float display is a real calculator concern), `utils/session_state.py` (one place owns state keys), `tests/` and `requirements-dev.txt` (professional baseline). No other folders are needed.

---

## 3. Responsibilities of Classes and Functions

### 3.1 Classes and types

| Symbol | Kind | Responsibility | Contract |
|---|---|---|---|
| `OperationType` | `str, Enum` in `models.py` | Identity and display metadata of the four core operations. | Members: `ADD = "add"`, `SUBTRACT = "subtract"`, `MULTIPLY = "multiply"`, `DIVIDE = "divide"`. Properties: `symbol` (`+`, `−`, `×`, `÷`) and `label` (`Add`, `Subtract`, `Multiply`, `Divide`). Never stores functions. |
| `CalculationRequest` | Frozen dataclass in `models.py` | Carries what the user asked to compute. | Fields: `operation: OperationType`, `left: float`, `right: float`. Dumb data carrier; no validation or formatting. |
| `Calculation` | Frozen dataclass in `models.py` | Immutable history record of a successful calculation. | Fields: `request: CalculationRequest`, `result: float`, `created_at: datetime` (timezone-aware local time). Never created for failed calculations. |
| `Calculator` | Service class in `operations.py` | Validates a request, dispatches to the right operation, checks the result, and returns a `Calculation`. | Stateless. `calculate(request) -> Calculation`; `supported_operations() -> tuple[OperationType, ...]`. Raises `CalculatorError` subclasses. No Streamlit imports. |
| `CalculatorError` | Exception base in `exceptions.py` | Root of all expected calculation failures. | Subclasses carry user-safe messages: `InvalidInputError`, `DivisionByZeroError`, `ResultOutOfRangeError`. |
| `HistoryStore` | **Not created** | — | Session-state functions are enough; a class here would only wrap `st.session_state` and add indirection. |

### 3.2 Functions

| Symbol | Location | Responsibility | Inputs → Outputs / Raises |
|---|---|---|---|
| `add(a, b)` | `calculator/operations.py` | `a + b`. | floats → float. |
| `subtract(a, b)` | `calculator/operations.py` | `a - b`. | floats → float. |
| `multiply(a, b)` | `calculator/operations.py` | `a * b`. | floats → float. |
| `divide(a, b)` | `calculator/operations.py` | `a / b` with explicit zero check. | floats → float; raises `DivisionByZeroError` when `b == 0.0` (covers `-0.0`). |
| `Calculator.calculate(request)` | `calculator/operations.py` | Look up the operation, normalise and validate operands, call the function, reject non-finite results, normalise `-0.0`, build `Calculation`. | `CalculationRequest` → `Calculation`; raises `InvalidInputError`, `DivisionByZeroError`, `ResultOutOfRangeError`. |
| `Calculator.supported_operations()` | `calculator/operations.py` | Single source of truth for the operation list used by the UI and tests. | `()` → tuple of four `OperationType` values. |
| `validate_operand(value, field_name)` | `utils/validators.py` | Accept `int`/`float` but not `bool`; reject `None`, non-numeric values, `NaN`, and infinities; return a `float`. | object, str → float; raises `InvalidInputError` with a field-specific message. |
| `validate_operands(left, right)` | `utils/validators.py` | Convenience wrapper returning both validated floats. | objects → `(float, float)`. |
| `parse_number(text, field_name)` | `utils/validators.py` | Convert user text to float (for tests and any future text-input mode); reject empty/whitespace and non-finite results. Not used by the v1 number widgets. | str → float; raises `InvalidInputError`. |
| `format_number(value)` | `utils/formatting.py` | Render a float for display: `0` for zero/negative zero, up to 12 significant digits (`:.12g`), no trailing zeros, scientific notation for very large/small magnitudes. | float → str. |
| `format_expression(calculation)` | `utils/formatting.py` | Build `"12.5 + 4.5 = 17"` using `OperationType.symbol` and `format_number`. | `Calculation` → str. |
| `format_timestamp(moment)` | `utils/formatting.py` | Format `created_at` as local `"17 Dec 2026, 14:05"`. | datetime → str. |
| `init_session_state()` | `utils/session_state.py` | `setdefault` app-owned keys: `history=[]`, `last_result=None`, `last_error=None`, `confirm_clear=False`. Called once at the start of every run before any widget. | → None. |
| `get_history()` / `add_history_entry(calculation)` | `utils/session_state.py` | Read history; insert a new record at the front and trim to `MAX_HISTORY = 50`. | `Calculation` → None. |
| `set_last_result(calculation)` / `get_last_result()` | `utils/session_state.py` | Store/read the most recent successful calculation for the result panel. | `Calculation` → None; `()` → `Calculation | None`. |
| `set_last_error(message)` / `clear_last_error()` | `utils/session_state.py` | Store/clear the message shown in the result panel. | str → None; `()` → None. |
| `request_clear_history()` / `cancel_clear_history()` | `utils/session_state.py` | Callbacks that show/hide the inline "Clear all?" confirmation. | → None. |
| `clear_history()` | `utils/session_state.py` | Empty the history list and reset the confirmation flag. Keeps the current result card. | → None. |
| `configure_page()` | `app.py` | First Streamlit call: title, icon, wide layout, collapsed sidebar. | → None. |
| `load_styles()` | `app.py` | Feed `assets/style.css` to Streamlit via `st.html(Path)` (no `unsafe_allow_html`). | → None. |
| `_handle_submission(request)` | `app.py` | Call `Calculator.calculate`, update session state on success or store a friendly error on failure. | `CalculationRequest` → None. |
| `render_header()` | `components/header.py` | Branded header markup. | → None. |
| `render_calculator_form()` | `components/calculator_ui.py` | Render the form and return a typed request only on the submitting run. | → `CalculationRequest | None`. |
| `render_result_panel(calculation, error)` | `components/calculator_ui.py` | Show error, or latest result with expression and success status, or the empty state. | `Calculation | None`, `str | None` → None. |
| `render_history(history, confirm_clear)` | `components/history.py` | Header, count, Clear History / confirmation controls, scrollable list or empty state. | list, bool → None. |
| `main()` | `app.py` | Orchestrates the whole page in the order below. | → None. |

---

## 4. How the Frontend Connects to the Backend

There is no REST API, no JavaScript, and no separate frontend. Streamlit's server runs Python and synchronises the browser UI over a WebSocket; "frontend" here means the Streamlit widgets and "backend" means the pure calculation package.

1. `render_calculator_form()` renders the widget tree inside `st.form` and, when submitted, returns a **`CalculationRequest`** — a plain typed object, not raw widget state.
2. `app.py` is the only caller of `Calculator`. Components never import `calculator.operations`, and the domain never imports `streamlit` or `components`.
3. `Calculator.calculate()` either returns a **`Calculation`** or raises a **`CalculatorError`** subclass. It never returns error strings and never prints.
4. `_handle_submission()` is the adaptor: it translates success into session-state updates (result + history) and translates known exceptions into a stored user-facing message. Unknown exceptions are logged and replaced with a generic message.
5. The rest of the script renders **from session state**, not from local variables. That is why the result and history survive every later rerun and why no extra `st.rerun()` is needed after a calculation.
6. The browser never receives Python objects directly; Streamlit serialises what the render functions display. User data is never interpolated into HTML without escaping.

```
Submit form
  └─ Streamlit reruns app.py; widgets now hold the submitted values
       └─ render_calculator_form() → CalculationRequest
            └─ _handle_submission(request)
                 ├─ Calculator.calculate(request)
                 │    ├─ validate operands → InvalidInputError?
                 │    ├─ dispatch operation → DivisionByZeroError?
                 │    └─ finite check → ResultOutOfRangeError?
                 ├─ success: last_result = calc · error = None · history.insert(0, calc) · trim to 50
                 └─ failure: error = friendly message · history untouched · old result hidden
       └─ render_result_panel(last_result, last_error)
       └─ render_history(history, confirm_clear)
```

**Callbacks vs inline handling:** Calculate uses simple inline `if submitted:` logic (easy for beginners to trace). The history confirmation buttons use `on_click` callbacks because they only mutate state and need no returned value.

**Caching:** none. Arithmetic is trivial; caching would add complexity and risk stale data.

---

## 5. Calculation Workflow

**First load**
1. `configure_page()` → page title, icon, wide layout.
2. `load_styles()` → inject `assets/style.css` as a style-only document.
3. `init_session_state()` → empty history, no result, no error, confirmation hidden.
4. Render header → form → empty result panel → empty history → footer.

**User calculates**
1. User picks one of four operations (Add preselected) and enters two numbers (both default `0.0`).
2. User clicks **Calculate** or presses Enter in a number field; the form submits and the script reruns once.
3. `render_calculator_form()` returns `CalculationRequest(operation, left, right)`.
4. `Calculator.calculate()` validates both operands, looks up the operation in the registry, calls the function, rejects a non-finite result, normalises `-0.0`, and returns `Calculation` with a timezone-aware timestamp.
5. `_handle_submission()` stores the calculation as `last_result`, clears any previous error, resets the clear-confirmation flag, inserts the record at the front of history, and trims to 50. Since the display components are rendered **after** submission handling, the new result and history appear in the same run with no `st.rerun()`.
6. Result panel shows the expression, the large formatted result, and a compact success status. History now lists the new entry first and the count increases.

**User triggers an error** (e.g. `5 ÷ 0`)
1. `divide()` raises `DivisionByZeroError`.
2. `_handle_submission()` stores the friendly message in `last_error`; the previous result stays in state but is not shown while an error is present; history is unchanged.
3. Result panel renders the error alert instead of the result.
4. The next successful calculation clears the error and hides it.

**User clears history**
1. **Clear History** is visible only when history is non-empty. Clicking it runs a callback that sets `confirm_clear = True`; the script reruns and shows an inline confirmation ("Clear all 3 calculations? This can't be undone." with **Yes, clear** and **Cancel**).
2. **Cancel** resets the flag. **Yes, clear** empties history, resets the flag, and shows a toast ("History cleared"). The current result card is kept; the history area shows its empty state.

**Exit/reload:** closing or refreshing the tab ends the session; history and the current result are gone by design.

---

## 6. Input Validation & Error Handling Plan

### 6.1 Validation rules

| Check | Where | Rule | Outcome |
|---|---|---|---|
| Numeric type | `validate_operand` | Must be `int` or `float`; `bool`, `None`, strings, and other objects are rejected. Values are normalised to `float`. | `InvalidInputError("Please enter a valid number for the first/second number.")` |
| Finite value | `validate_operand` | `math.isfinite` must be true; `NaN`, `inf`, `-inf` rejected. | `InvalidInputError` with the same friendly message |
| Empty / non-numeric text | `parse_number` (reserved for text inputs and tests) | Strip whitespace; reject empty strings; convert with `float()`; re-check finiteness. | `InvalidInputError` |
| Operation supported | `Calculator.calculate` | The operation must be a key in the registry. | `InvalidInputError("That operation isn't supported. Choose Add, Subtract, Multiply, or Divide.")` |
| Division by zero | `divide` | Exact check `b == 0.0` (also true for `-0.0`). Tiny non-zero divisors such as `1e-320` are **allowed** — no epsilon. | `DivisionByZeroError("Division by zero isn't allowed. Enter a non-zero second number.")` |
| Result overflow | `Calculator.calculate` | After the operation, `math.isfinite(result)` must be true (e.g. `1e308 × 10` gives `inf`). | `ResultOutOfRangeError("The result is too large to calculate. Try smaller numbers.")` |
| Negative zero | `Calculator.calculate` | `-0.0` normalised to `0.0`. | Displays as `0`. |
| Unexpected failure | `app.py` catch-all | Any other exception is logged with `logging.exception` and never shown verbatim. | Generic message: "Something went wrong while calculating. Please try again." |

**UI-level protection (first line):** both operands use `st.number_input` with `value=0.0` and `step=1.0`, so letters and malformed text cannot be entered. No arbitrary minimum or maximum is set — negative numbers and zero are valid operands. Backend validation remains as defence in depth for tests, future text inputs, and any future API.

**No silent failures:** every `except` either maps to a known user-facing message or logs the unexpected error. Bare `except:` is never used.

### 6.2 Error-handling architecture

- Domain code **raises**; it never catches-and-swallows and never formats UI messages beyond its own user-safe exception text.
- `app.py` catches `CalculatorError` first (expected failures) and `Exception` second (bugs/infrastructure).
- Errors are **state**, not local variables: `last_error` is stored so the error survives the rerun and is cleared on the next success.
- Failed calculations are **never** added to history.
- Catch-all messages are generic; stack traces stay in server logs, not on screen.

### 6.3 Floating-point display policy

- Values are stored as Python floats (IEEE-754 double, ~15–17 significant digits).
- `format_number` displays up to 12 significant digits with `:.12g`, so visible artefacts such as `0.1 + 0.2 = 0.30000000000000004` render as `0.3`, and `1/3` renders as `0.333333333333`.
- Trailing zeros are dropped; very large or very small magnitudes switch to scientific notation automatically (e.g. `1e+12`).
- `Decimal` / arbitrary precision is deliberately out of scope for v1 (it requires precision and rounding policy decisions and adds beginner friction). The formatting layer isolates this choice so it can be changed later.

---

## 7. Session State & History Management

All keys live in `utils/session_state.py` as constants; no other module reads or writes raw key strings.

| Key | Type | Initial | Owner | Purpose |
|---|---|---|---|---|
| `history` | `list[Calculation]` | `[]` | `session_state.py` | Newest first, immutable records, capped at 50. |
| `last_result` | `Calculation | None` | `None` | `session_state.py` | Most recent successful calculation shown in the result panel. |
| `last_error` | `str | None` | `None` | `session_state.py` | Friendly error message; takes priority over `last_result` in the result panel. |
| `confirm_clear` | `bool` | `False` | `session_state.py` | Whether the inline clear-history confirmation is visible. |
| `calc_operation` | `OperationType` | widget default `ADD` | `st.segmented_control` | Selected operation (form widget). |
| `calc_left`, `calc_right` | `float` | widget default `0.0` | `st.number_input` | Operands (form widgets). |

**Rules**
1. `init_session_state()` uses `setdefault` for app-owned keys only. Widget values are set through widget parameters (`default=`, `value=`), never pre-seeded in session state — pre-seeding widget keys or changing them after instantiation causes Streamlit warnings and conflicts.
2. History is mutated only through `add_history_entry()` and `clear_history()`. `add_history_entry` inserts at index 0 then trims: `del history[50:]`.
3. Records are frozen dataclasses, so rendering cannot accidentally modify history. Define them in `calculator/models.py` (imported module) so class identity is stable across reruns.
4. History is **not persisted**. It exists for the connected browser tab; a new tab, refresh, or server restart starts empty. This is documented in the UI footer and README.
5. State is isolated per session; multiple users/tabs never see each other's history.
6. Clear history keeps `last_result` (the label says *history*, not *result*). Clearing the result card is not part of v1.
7. `confirm_clear` is reset on confirm, cancel, and every successful calculation, so the confirmation cannot get stuck open.
8. Keys are namespaced (`calc_*`) to avoid collisions with future widgets.

---

## 8. UI Design Specification

### 8.1 Design direction

A **premium dark analytics dashboard**: deep navy canvas with a soft violet-to-cyan aurora gradient, translucent glass cards, crisp Inter body text, Space Grotesk display numerals, and one confident accent gradient. Calm and spacious — not neon, not cluttered, and clearly not a school project.

### 8.2 Page and layout

- Page config: title "Smart Calculator", icon 🧮, `layout="wide"`, collapsed sidebar (no sidebar used).
- Content container: centred, `max-width: 1120px`, desktop padding 32px vertical / 24px horizontal; mobile padding 16px.
- Desktop grid:
  - **Header** — full width.
  - **Row 1:** two columns `[1.1, 1]` with `gap="large"` — left: *New calculation* card; right: *Result* card.
  - **Row 2:** full-width *History* section.
  - **Footer:** full-width muted caption.
- Streamlit columns stack below 640px automatically, so on mobile the order is header → form → result → history. Both depend on `app.py` rendering the result after the form-handling block (the columns are created first, then written into in order).

```
DESKTOP (≥ 900px)
┌────────────────────────────────────────────────────────────────────────┐
│  ● SMART CALCULATOR                                                    │
│  Smart Calculator                                  4 operations ·      │
│  Add, subtract, multiply and divide — instant results, kept in order.  │
├──────────────────────────────────────┬─────────────────────────────────┤
│  NEW CALCULATION                     │  RESULT                         │
│  Operation                           │  ┌───────────────────────────┐  │
│  [ + Add ][ − Subtract ][ × Multiply ][ ÷ Divide ]                     │
│  First number       Second number    │  │  12.5 + 4.5               │  │
│  [   12.5       ]   [   4.5        ] │  │  17                       │  │
│  [            Calculate            ] │  │  ✓ Calculated successfully│  │
│  Press Enter to submit               │  └───────────────────────────┘  │
├──────────────────────────────────────┴─────────────────────────────────┤
│  HISTORY  3 calculations                                  [Clear history] │
│  ┌──────────────────────────────────────────────────────────────────┐  │
│  │ [×]  6 × 7 = 42                                   14:05          │  │
│  │ [+]  12.5 + 4.5 = 17                             14:04          │  │
│  │ [÷]  9 ÷ 4 = 2.25                                 14:03          │  │
│  └──────────────────────────────────────────────────────────────────┘  │
│  Built with Streamlit · History lives only in this browser session.    │
└────────────────────────────────────────────────────────────────────────┘
```

### 8.3 Component hierarchy

```
main()                                    app.py
├── configure_page()
├── load_styles()                         assets/style.css
├── init_session_state()
├── render_header()                       components/header.py
│     └── badge · H1 · subtitle
├── left, right = st.columns([1.1, 1], gap="large")
├── with left:
│     └── render_calculator_form()        components/calculator_ui.py
│           └── st.form("calculator_form", border=False)
│                 ├── st.segmented_control(key="calc_operation", …)
│                 ├── st.columns(2) → two st.number_input(…)
│                 └── st.form_submit_button("Calculate", type="primary", …)
├── request = returned value of the form
├── if request is not None: _handle_submission(request)
├── with right:
│     └── render_result_panel(last_result, last_error)
│           └── st.container(border=True, key="result_panel")
│                 ├── error  → st.error(message)
│                 ├── result → caption · expression (HTML) · big value (HTML) · st.success(…)
│                 └── empty  → icon · "Your result will appear here" · hint
├── render_history(history, confirm_clear) components/history.py
│     ├── header row: title + count badge | Clear history button
│     ├── confirmation row (when confirm_clear): warning text + Yes, clear / Cancel
│     └── st.container(height=380, border=True, key="history_list")
│           ├── empty state, or
│           └── HTML rows: operation chip · expression · timestamp
└── footer caption
```

### 8.4 Component specifications

**Header**
- Small pill badge: accent dot + uppercase "SMART CALCULATOR" (0.72rem, letter-spacing 0.14em).
- H1: "Smart Calculator" — `clamp(2rem, 4.4vw, 3.3rem)`, weight 700, Space Grotesk, tight tracking; the word "Calculator" carries the violet→cyan gradient text.
- Subtitle: one line, muted, max ~60 characters per line.
- Right-side meta chip on desktop ("4 operations · Session history"), hidden on mobile.

**Operation selector (four operation cards)**
- One `st.segmented_control("Operation", options=list(OperationType), default=OperationType.ADD, required=True, format_func=…, width="stretch", wrap=True, key="calc_operation")` inside the form.
- Labels: "＋ Add", "− Subtract", "× Multiply", "÷ Divide" (symbol + short label; symbols from `OperationType.symbol`).
- Styled as four equal-height selectable cards (min-height 52px, radius 14px, 1px border, subtle tinted hover per operation accent; selected state uses the accent gradient and strong text).
- Chosen over four buttons because it is a true single-choice control, keyboard accessible, cannot be left empty, works inside a form, and avoids the "buttons cannot be set through session state" pitfall. It still visually satisfies "four operation cards".

**Number inputs**
- Two side-by-side `st.number_input` fields inside `st.columns(2)` (auto-stack below 640px): labels "First number" and "Second number".
- Defaults `0.0`, `step=1.0`, display format `%.10g` (avoids silently hiding precision; verify rendering in Phase 5). No min/max so negative values are effortless; mobile shows a numeric keypad.
- Helper caption under the row: "Press Enter to submit".

**Calculate button**
- `st.form_submit_button("Calculate", type="primary", width="stretch")`, height 52px, accent gradient, bold text, glow shadow on hover, visible focus ring. Label can carry a Material calculate icon (`:material/calculate:`) if it renders cleanly.

**Result panel** (`key="result_panel"`)
- Glass card, min-height aligned with the form card. Header label "RESULT" (uppercase, muted, tracked).
- **Empty:** large outlined calculator glyph, "Your result will appear here", caption "Choose an operation, enter two numbers, and press Calculate."
- **Success:** expression line (`12.5 + 4.5 =`) in muted 1rem; result in `clamp(2.6rem, 7vw, 4.4rem)`, weight 700, Space Grotesk, `font-variant-numeric: tabular-nums`, white with a faint accent glow; operation chip; compact `st.success("Calculated successfully")` styled as a slim status pill. Long results wrap or shrink via `overflow-wrap: anywhere`.
- **Error:** native `st.error(message)` plus a short hint line (e.g. "Change the second number and try again."); previous result is not shown while an error is present. No tracebacks.
- Values are formatted floats and HTML-escaped; no raw user text is ever inserted into HTML.

**History section**
- Header row: "History" heading + count badge ("3 calculations" / "Latest 50 kept") on the left; **Clear history** button (secondary/tertiary with trash icon, disabled or hidden when empty) on the right.
- Confirmation: when `confirm_clear`, an inline warning row appears under the header: "Clear all 3 calculations? This can't be undone." with **Yes, clear history** (danger/primary) and **Cancel**. No modal or popover needed, so it is deterministic and testable.
- List: `st.container(height=380, border=True, key="history_list")` — scrolls internally; newest first.
- Row anatomy: 32px rounded operation chip (tinted per operation), expression + separated result in medium weight, timestamp right-aligned muted 0.8rem. Rows separated by a hairline; hover highlight; no per-row delete in v1.
- Empty state: subtle list icon, "No calculations yet", caption "Your results will be saved here for this session."
- Toast on clear: "History cleared".

**Footer**
- Muted 0.8rem caption: "Built with Streamlit · History lives only in this browser session."

### 8.5 Design tokens

| Token | Value | Use |
|---|---|---|
| Canvas base | `#070B18` | Page background base (also theme `backgroundColor`) |
| Aurora violet | `#6D5DFB` | Top-left radial glow |
| Aurora cyan | `#22D3EE` | Bottom-right radial glow |
| Aurora magenta | `#C026D3` at low opacity | Optional centre accent |
| Accent | `#7C5CFF` (theme `primaryColor`) | Selected states, focus, primary button |
| Accent gradient | `linear-gradient(135deg, #7C5CFF, #22D3EE)` | Primary button, result highlight |
| Surface | `rgba(17, 24, 46, 0.72)` + `backdrop-filter: blur(14px)` | Cards / panels |
| Surface border | `rgba(148, 163, 184, 0.16)` | Card hairlines (theme `borderColor` ≈ `#263049`) |
| Text primary | `#F1F5F9` | Headings, results, labels |
| Text muted | `#94A3B8` | Captions, timestamps, helper copy |
| Success | `#34D399` | Success status, Add accent |
| Error | `#FB7185` | Error alert, validation |
| Warning | `#FBBF24` | Confirmation, Subtract accent |
| Blue / Pink accents | `#60A5FA` / `#F472B6` | Multiply / Divide accents |
| Radii | cards 22px · inputs 14px · chips 10px | Theme `baseRadius="large"` |
| Spacing scale | 4 · 8 · 12 · 16 · 24 · 32 · 48 px | All margins/padding |
| Fonts | Inter (body) · Space Grotesk (headings, result) | Loaded through `[theme]` font URLs with `display=swap` and sans-serif fallback |
| Motion | 180–220ms ease-out; hover `translateY(-2px)` | Card/result entrance, buttons; disabled under `prefers-reduced-motion` |

Theme ownership: colours, fonts, radii, widget borders and input colours are set in `.streamlit/config.toml` so native widgets inherit them. `assets/style.css` only adds what the theme cannot express: gradient canvas, glass surfaces, result typography, operation chips, history rows, responsive refinements, animations. CSS hooks use Streamlit's documented key classes (`.st-key-calculator_form`, `.st-key-result_panel`, `.st-key-history_list`, etc.) plus a few stable `data-testid` selectors; deep/version-specific selectors are avoided. `style.css` is loaded with `st.html(pathlib.Path)`, which treats style-only content as a stylesheet and needs no `unsafe_allow_html`.

### 8.6 Responsive behaviour and accessibility

- **≥ 900px:** two-column calculator/result, four segments in one row, history rows single-line.
- **641–899px:** two columns remain but tighten; segmented control wraps; result font scales with viewport.
- **≤ 640px:** columns stack (form then result); inputs stack; operation segments wrap into two rows; history timestamp sits under the expression; padding drops to 16px; touch targets ≥ 44px.
- **Keyboard:** logical tab order (operation → first number → second number → Calculate → Clear history); Enter inside a number field submits the form; focus-visible rings are never removed.
- **Contrast:** body and muted text meet WCAG AA on the dark glass surfaces; success/error never rely on colour alone (icons + text).
- **Labels:** every widget keeps a visible label (no empty labels); the segmented control label stays visible.
- **Motion:** animations are short and disabled for `prefers-reduced-motion: reduce`.
- **Zoom:** layout remains usable at 200% browser zoom and 360px width.
- **Dark-only:** theme `base="dark"` with no light override; native Streamlit alerts and inputs are themed to match.

---

## 9. Possible Bugs, Edge Cases & Mitigations

| # | Risk / edge case | Mitigation |
|---|---|---|
| 1 | Division by zero (`5 ÷ 0`, `0 ÷ 0`, `5 ÷ -0.0`) | Exact `b == 0.0` check in `divide()`; `DivisionByZeroError`; tested for `0.0` and `-0.0`. |
| 2 | Tiny divisor rejected by a careless epsilon check | No epsilon; only exact zero is rejected. `1e-320` is a valid divisor. |
| 3 | Floating-point artefacts (`0.1 + 0.2`) | Store raw float; `format_number` rounds to 12 significant digits for display; unit tests pin expected strings. |
| 4 | Overflow to `inf` (`1e308 × 10`, `1e308 ÷ 1e-308`) | Post-operation `math.isfinite` check → `ResultOutOfRangeError`. |
| 5 | `NaN` / `inf` / `None` / `bool` reaching the calculator | `validate_operand` rejects non-numeric, `bool`, and non-finite values; tests call the domain directly. |
| 6 | Negative zero displayed as `-0` | Normalise `-0.0 → 0.0` in `Calculator` and in `format_number`. |
| 7 | Very large/small results breaking the card layout | `format_number` switches to scientific notation; CSS `overflow-wrap: anywhere` and viewport-scaled font. |
| 8 | Negative numbers and zero operands | Allowed everywhere; covered by tests and manual checks. |
| 9 | Float precision limits (~15–17 digits) | Documented; display policy keeps output honest; `Decimal` deferred to v2. |
| 10 | Locale decimal comma (`3,5`) | Not supported by `st.number_input`; README states decimals use a dot. |
| 11 | Duplicate history entries on unrelated reruns | Append only inside the submitting run's `if submitted:` branch; never in render code. |
| 12 | Stale result shown after an error | Result panel gives `last_error` priority; success clears it. |
| 13 | Clear-confirmation flag stuck open | Reset on confirm, cancel, and every successful calculation. |
| 14 | Trying to control buttons through session state | Only state keys are app-owned; buttons use `on_click` callbacks (buttons cannot be set via session state). |
| 15 | Pre-seeding or mutating widget keys after creation | App-owned keys use `setdefault`; widget values stay in widget parameters (`default`, `value`). |
| 16 | Re-defining dataclasses/enums on rerun breaks identity checks | All models live in `calculator/models.py`; imported modules are cached between reruns. |
| 17 | Enum/option identity mismatch in the segmented control | `OperationType` is a module-level `str, Enum`; normalise returned values through `OperationType(value)` inside `validate`/dispatch. |
| 18 | Widget key collisions | Prefixed keys (`calc_operation`, `calc_left`, `calc_right`) and unique button keys. |
| 19 | Unnecessary `st.rerun()` loops | Not used for calculations; render-from-state after submission; callbacks only for history flags. |
| 20 | Success toast repeating on every rerun | No per-calculation toast; inline success comes from `last_result`; one-off feedback only on submit/clear. |
| 21 | History grows without bound | Cap at 50 entries on insert; scrollable fixed-height list. |
| 22 | Empty history / first load rendering errors | Explicit empty states for result and history; Clear History hidden/disabled when empty. |
| 23 | Double-click on Calculate | Each submit is a legitimate calculation and adds one entry; Streamlit processes reruns serially. No duplicate from a single submit. |
| 24 | HTML injection through display strings | Numbers are formatted floats; any dynamic text placed in HTML is `html.escape`d; no user-supplied HTML. |
| 25 | CSS breaks after a Streamlit upgrade | Pin `streamlit>=1.68,<2.0`; rely on theme config and documented `st-key-*` classes; visual regression check each phase. |
| 26 | Font fetch failure / slow load | `display=swap` plus sans-serif fallback stack; self-hosting is a documented future option. |
| 27 | Session state lost on refresh / new tab | By design; disclosed in footer and README; persistence listed as a v2 option. |
| 28 | Timestamps confusing across time zones | Store timezone-aware local time via `datetime.now().astimezone()`; display local time only. |
| 29 | Mobile overflow of four segments | `wrap=True` on the segmented control; 2×2 wrap on narrow screens; tested at 360px. |
| 30 | Unexpected bug inside a render function | Catch-all only around calculation handling; unexpected errors logged; AppTest smoke tests cover the main path. |

---

## 10. Step-by-Step Development Roadmap

| Phase | Work | Deliverable / Acceptance check | Est. |
|---|---|---|---|
| **0 · Approve & set up** | Confirm this blueprint and the open questions; create `.venv` (Python 3.14, or 3.12 if preferred); install `requirements.txt` + `requirements-dev.txt`; create folders, `.gitignore`, empty package files; optional `git init`. | `streamlit version` shows 1.68.x; `streamlit hello` runs; skeleton imports cleanly. | 0.5 day |
| **1 · Domain core** | `exceptions.py`, `models.py`, `operations.py`; `tests/test_operations.py`. | All tests green for +, −, ×, ÷, negatives, zero operands, div-by-zero, overflow, invalid inputs; registry covers all four enum members; no Streamlit import under `calculator/`. | 0.5–1 day |
| **2 · Utilities** | `validators.py`, `formatting.py`; their tests. | Tests cover `bool`/`None`/`NaN`/`inf`, `0.1+0.2`, `1/3`, `-0.0`, scientific notation, expressions, timestamps. | 0.5 day |
| **3 · State layer** | `session_state.py` with keys, cap, callbacks; tests. | History insert order, 50-entry trim, clear resets flag and keeps result, init is idempotent. | 0.5 day |
| **4 · Shell & theme** | `app.py` skeleton, `.streamlit/config.toml`, `assets/style.css`, `components/header.py`; fonts and gradient. | App runs; header, aurora background, glass cards and fonts render on desktop and mobile; theme widgets match. | 0.5–1 day |
| **5 · Calculator & result** | `components/calculator_ui.py`: form, segmented control, number inputs, submit; wire `_handle_submission`; result panel with empty/success/error states. | All four operations work; `0.1 + 0.2` shows `0.3`; `5 ÷ 0` shows the friendly error and adds no history; result persists on reruns. | 1 day |
| **6 · History** | `components/history.py`: header, count, list/empty state, clear confirmation, toast; `tests/test_app.py` AppTest smoke. | Entries newest first with correct expressions/times; cap enforced; confirm/cancel/clear behave correctly; smoke tests pass. | 0.5–1 day |
| **7 · Polish & accessibility** | Responsive tuning (360 / 768 / 1280), keyboard pass, focus rings, contrast check, reduced motion, hover/active states, copy review for all messages. | Manual checklist passes; no horizontal scroll at 360px; full flow usable by keyboard only. | 0.5–1 day |
| **8 · QA & docs** | Run pytest + ruff; README with screenshot/GIF, quick-start, structure, testing; final bug sweep. | Fresh clone + install + run works; all tests green; README accurate. | 0.5–1 day |
| **9 · Optional deploy** | Streamlit Community Cloud or similar; pin Python and dependencies. | Public URL loads with no secrets required. | 0.5 day |

**Total:** roughly 5.5–8 focused days for a beginner, in small runnable checkpoints. Stop after each phase so the app is always in a working state.

### Definition of done
- Four operations work through the UI and are covered by unit tests.
- Validation, division-by-zero, overflow, and unexpected-error handling follow Section 6.
- History persists across reruns within a session, is capped at 50, and can be cleared with confirmation.
- Dark gradient dashboard matches Section 8 on desktop and mobile, with keyboard access and reduced-motion support.
- `pytest` passes; `ruff check` is clean; `.gitignore` excludes environments, caches, and secrets; README lets a newcomer run the app in under five minutes.

---

## 11. Scope, Decisions & Open Questions

### Confirmed scope (v1)
- Add, subtract, multiply, divide only.
- Single page, no sidebar, no login, no database, no external API.
- Session-only history (max 50, newest first).
- Float arithmetic with 12-significant-digit display; no `Decimal` mode.
- Dark theme only.
- Clear History keeps the current result card.

### Explicitly out of scope (future ideas)
Scientific functions, keypad/memory/percent, expression parsing, persistent history (SQLite/JSON), export CSV, accounts, theme toggle, multi-language, arbitrary-precision mode, custom Streamlit components.

### Open questions before implementation
1. **Existing calculator code:** the workspace is empty. Please paste your basic calculator file (or confirm the standard four-operation version) so its logic/behaviour can be carried into `calculator/operations.py`.
2. **History lifetime:** is session-only history acceptable, or do you want it to survive refreshes/restarts from day one?
3. **Operation selector:** single-select segmented cards (recommended, as specified) or four literal `st.button` cards?
4. **Python version for `.venv`:** 3.14 (machine default, supported by Streamlit 1.68) or 3.12 (most conservative)?
5. **Branding:** keep the name "Smart Calculator" and the proposed tagline, or do you have a name/logo preference?

---

**Status: implemented.** The full app, tests, configuration, and documentation
have been built in this workspace. See `README.md` for setup and VS Code
commands, the complete folder structure, verification results (120 tests
passing, `ruff` clean), and the small implementation decisions made during the
build (four literal operation buttons in a 2×2 grid, empty-starting inputs,
CSS data-URI icons where `st.html` strips inline SVG, and Enter-to-calculate
not offered because there is no form).
