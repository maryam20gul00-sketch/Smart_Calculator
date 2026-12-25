# 🧮 Smart Calculator

**Simple, Fast & Intelligent Calculations.**

A premium-looking calculator web app built with **Python** and **Streamlit**. It
performs the four core arithmetic operations (addition, subtraction,
multiplication, and division) on whole numbers and decimals, validates every
input with friendly messages, shows a detailed result card, and keeps a
newest-first history of successful calculations for the current session.

The calculation logic lives in a small, framework-free domain layer, so it can
be reused or tested without Streamlit.

Streamlit Link: https://smartcalculator-jtdnsy7crefvwhobagxnoe.streamlit.app/

| | |
| --- | --- |
| **Language / runtime** | Python 3.11+ (developed and tested on Python 3.14) |
| **Framework** | Streamlit 1.68 |
| **Tests** | 120 passing (unit + Streamlit `AppTest` end-to-end) |
| **Lint / format** | `ruff check` and `ruff format --check` clean |

---

## ✨ Features

- **Four operations** — `+ Add`, `− Subtract`, `× Multiply`, `÷ Divide`, chosen
  with four attractive operation tiles styled in their own accent colours.
- **Whole numbers and decimals** — start with empty fields, then type integers
  or decimals (use a dot, e.g. `2.5`); negative numbers are accepted too.
- **Friendly validation** — empty fields, invalid numbers, division by zero,
  out-of-range results, and unsupported operations all produce clear messages.
  No tracebacks ever reach the user.
- **Result card** — shows the selected operation, first number, second number,
  the expression, the final result, a timestamp, and a success message. Errors
  replace the result with a readable explanation.
- **Session history** — every successful calculation is saved newest-first
  (latest 50 kept). Failed attempts never enter the history. A two-step inline
  confirmation protects **Clear History**.
- **Clear Inputs** — resets both fields, the result card, and any error in one
  click while keeping the history and the selected operation.
- **Premium UI** — dark navy canvas with aurora glows, purple/blue gradient
  accents, frosted glass cards, Space Grotesk + Inter typography, soft shadows,
  hover/focus states, and a responsive layout from 360 px phones to wide
  desktops. It does not look like a default Streamlit app.
- **Accessible markup** — semantic headings, labelled native inputs, visible
  keyboard focus rings, `aria-hidden` decorations, and reduced-motion support.

---

## 🚀 Quick start

### Windows (PowerShell)

```powershell
cd "D:\AI-Saylani\Smart Calculator"

# 1. Create a virtual environment (once)
python -m venv .venv

# 2. Activate it
.\.venv\Scripts\Activate.ps1

# 3. Install the runtime dependency
pip install -r requirements.txt

# 4. Start the app
streamlit run app.py
```

> **Execution policy tip:** if PowerShell blocks `Activate.ps1`, either run
> `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` for that terminal
> only, or skip activation and call the interpreter directly:
> `.\.venv\Scripts\python.exe -m streamlit run app.py`.

### macOS / Linux

```bash
cd "path/to/Smart Calculator"
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Streamlit opens `http://localhost:8501` in your browser (if it does not, open
that address manually). Press `Ctrl+C` in the terminal to stop the server.

---

## 🖥️ Running in VS Code

1. Open the project folder in VS Code (`File → Open Folder…`).
2. Select the virtual environment interpreter:
   `Ctrl+Shift+P` → **Python: Select Interpreter** →
   `.\.venv\Scripts\python.exe`.
3. Open a new terminal with `` Ctrl+` `` and run:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   streamlit run app.py
   ```

4. Or simply press **F5** and choose **Smart Calculator (Streamlit)**. The
   included [`.vscode/launch.json`](.vscode/launch.json) starts Streamlit under
   the debugger with breakpoints enabled, so you can debug `app.py`, the
   components, or the calculator domain directly.
5. To run tests from the editor, open the **Testing** sidebar (flask icon),
   click **Configure Python Tests → pytest → `tests`**, or use the commands in
   [Testing](#-testing).

---

## 📁 Project structure

```text
Smart Calculator/
│
├── app.py                      # Entry point / controller: page config, styles, wiring
├── requirements.txt            # Runtime dependency (Streamlit)
├── requirements-dev.txt        # Dev dependencies (pytest, ruff) + runtime
├── pyproject.toml              # pytest + ruff configuration
├── README.md                   # This guide
├── PROJECT_PLAN.md             # Approved project blueprint / design brief
├── .gitignore                  # Ignores venv, caches, secrets, editor files
│
├── .streamlit/
│   └── config.toml             # Native dark theme, fonts, radius, minimal toolbar
├── .vscode/
│   └── launch.json             # "Smart Calculator (Streamlit)" debug configuration
│
├── assets/
│   └── style.css               # Complete custom design system and component styles
│
├── calculator/                 # Pure calculation domain (no Streamlit imports)
│   ├── __init__.py             # Public exports
│   ├── exceptions.py           # CalculatorError hierarchy with friendly messages
│   ├── models.py               # OperationType, CalculationRequest, Calculation
│   └── operations.py           # add/subtract/multiply/divide + Calculator service
│
├── components/                 # Reusable UI pieces (Streamlit widgets + HTML)
│   ├── __init__.py             # Public exports
│   ├── header.py               # Hero: gradient calculator icon, name, subtitle
│   ├── calculator_ui.py        # Operation tiles, inputs, actions, result card
│   ├── history.py              # History panel, rows, confirmation, empty state
│   └── ui.py                   # Small shared helpers (section header, footer)
│
├── utils/                      # Shared helpers
│   ├── __init__.py             # Public exports
│   ├── validators.py           # Operand / operation validation (pure)
│   ├── formatting.py           # Number, operand, expression, timestamp formatting
│   └── session_state.py        # Session-state keys and callbacks (only Streamlit-aware helper)
│
└── tests/
    ├── test_operations.py      # 36 tests — domain logic and Calculator service
    ├── test_validators.py      # 36 tests — operand and operation validation
    ├── test_formatting.py      # 16 tests — display formatting helpers
    └── test_app.py             # 32 tests — full app flows via Streamlit AppTest
```

---

## 🏗️ How it works

Smart Calculator follows a small layered design so that arithmetic never mixes
with presentation:

```text
 User action (click / type)
        │
        ▼
 app.py  ── controller ──────────────────────────────────────────────┐
   │  configure_page() · load_styles() · init_session_state()       │
   │                                                                 │
   ├─► components/header.py            renders the hero             │
   ├─► components/calculator_ui.py     renders tiles + inputs       │
   │        └─ returns CalculationRequest when Calculate is clicked │
   │                                                                 │
   ├─► Calculator.calculate(request)   pure domain (calculator/)    │
   │        ├─ utils.validators         validate operation/operands │
   │        ├─ add / subtract / multiply / divide                   │
   │        └─ returns immutable Calculation  (or raises a          │
   │                                          CalculatorError)       │
   │                                                                 │
   ├─► utils/session_state.py          stores result / error / list │
   │                                                                 │
   ├─► components/calculator_ui.py     renders result card  ◄───────┘
   ├─► components/history.py           renders history rows
   └─► components/ui.py                renders footer
```

- **`calculator/`** knows nothing about Streamlit. `OperationType` is a
  `StrEnum` of the four operations; `CalculationRequest` holds the raw operands
  (including `None` for empty fields); `Calculation` is an immutable record of a
  successful calculation. `Calculator.calculate()` validates, dispatches to the
  pure function `add` / `subtract` / `multiply` / `divide`, rejects non-finite
  results, normalises `-0`, and attaches a timezone-aware timestamp.
- **`utils/validators.py`** and **`utils/formatting.py`** are pure helpers shared
  by the domain, the UI, and the tests.
- **`utils/session_state.py`** is the only place that reads or writes raw
  session-state keys. All widget interactions go through named callbacks
  (`select_operation`, `clear_inputs`, `request_clear_history`,
  `cancel_clear_history`, `clear_history`).
- **`app.py`** is a thin controller: it handles a submitted request, converts
  known `CalculatorError`s into friendly messages, logs unexpected exceptions
  (never showing a traceback), and updates the state before the result card
  and history are drawn in the same run.

### Session-state keys

| Key | Purpose |
| --- | --- |
| `history` | List of `Calculation` records, newest first, capped at 50 |
| `last_result` | The most recent successful `Calculation` (shown in the result card) |
| `last_error` | Message for the most recent failed attempt, or `None` |
| `confirm_clear` | Whether the inline "clear history?" confirmation is open |
| `calc_operation` | Currently selected `OperationType` (Add by default) |
| `calc_left`, `calc_right` | Values of the two number-input widgets (`None` when empty) |

---

## 🧮 Calculation rules and messages

### How numbers are handled

- Inputs are native number fields that accept integers, decimals (dot
  separator), and negative values.
- Both fields start empty; nothing is pre-filled so the validation messages are
  meaningful.
- Results are displayed with up to **12 significant digits** and trailing zeros
  are dropped, so `2.5 + 1.5` shows `4` and `0.1 + 0.2` shows `0.3` instead of
  `0.30000000000000004`. Very large or very small magnitudes switch to
  scientific notation (e.g. `1.21932631113e+17`).
- Long result strings automatically step down to smaller headline sizes
  (`is-long` / `is-xlong`) so they stay on one line.
- The selected operation keeps its own symbols everywhere: `+`, `−` (minus
  sign), `×`, `÷`.

### Error and validation reference

| Situation | Message shown |
| --- | --- |
| First field empty | `First number is required.` |
| Second field empty | `Second number is required.` |
| Non-numeric input | `First number must be a valid number.` / `Second number must be a valid number.` |
| Non-finite number (NaN / infinity) | `First number must be a finite number.` / `Second number must be a finite number.` |
| Division by zero (`10 ÷ 0`) | `Division by zero isn't allowed. Enter a non-zero second number.` |
| Result too large to represent | `The result is too large to calculate. Try smaller numbers.` |
| Unsupported operation | `That operation isn't supported. Choose Add, Subtract, Multiply, or Divide.` |
| Any unexpected exception | `Something went wrong while calculating. Please try again.` (details are logged server-side) |

Errors appear in the result card in place of the previous result and are never
added to the history. Fixing the inputs and pressing **Calculate** again
replaces the error with the new result. Inputs are validated before any
arithmetic runs, including an exact zero check on the divisor (`0` or `-0`).

### Verified examples from the brief

| Operation | First number | Second number | Expected | Verified result |
| --- | --- | --- | --- | --- |
| `+ Add` | `10` | `5` | `15` | ✅ result card shows `15`, saved to history |
| `− Subtract` | `10` | `5` | `5` | ✅ result card shows `5`, saved to history |
| `× Multiply` | `10` | `5` | `50` | ✅ result card shows `50`, saved to history |
| `÷ Divide` | `10` | `5` | `2` | ✅ result card shows `2`, saved to history |
| `÷ Divide` | `10` | `0` | Friendly error message | ✅ `Division by zero isn't allowed. Enter a non-zero second number.` — nothing added to history |
| `+ Add` | `2.5` | `1.5` | `4` | ✅ result card shows `4`, saved to history |

These six scenarios are covered both as unit tests and as end-to-end app tests
(`tests/test_app.py`), and were exercised in a real headless Chrome session at
desktop, tablet, and mobile widths with zero console errors and no horizontal
overflow.

---

## 📜 History and Clear controls

- Every **successful** calculation is prepended to the history list, so the
  newest item is always at the top. The list keeps at most **50** entries.
- Each row shows the operation symbol in a coloured chip, the expression with
  its result (e.g. `10 × 5 = 50`), the operation name, and the local timestamp.
- **Clear History** is disabled while the history is empty. Clicking it opens
  an inline amber confirmation row:
  `Clear all N saved calculations? This can't be undone.` with **Yes, clear**
  and **Cancel** buttons.
  - **Cancel** closes the prompt and keeps every row.
  - **Yes, clear** empties the history, shows a `History cleared` toast, and
    **keeps the current result card** on screen.
- **Clear Inputs** resets both number fields, the result card, and any error
  message. It deliberately keeps the history and the selected operation.
- History lives in `st.session_state` only: it survives Streamlit reruns in the
  same browser tab/session and is cleared by a page reload. Nothing is written
  to disk or sent anywhere.

---

## 🧪 Testing

### Automated tests

Install the developer dependencies once:

```powershell
.\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
```

Run the whole suite:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Current result:

```text
120 passed
```

| Test file | Tests | What it covers |
| --- | --- | --- |
| `tests/test_operations.py` | 36 | Pure functions, `Calculator.calculate()` for all four operations, immutability, operation metadata, division-by-zero, overflow, unsupported operations, timestamps |
| `tests/test_validators.py` | 36 | `validate_operand`, `validate_operands`, `parse_number`, `validate_operation`, exact error messages, bool/NaN/infinity rejection |
| `tests/test_formatting.py` | 16 | Number formatting (float artefacts, zero, negative zero, scientific notation), operands, expressions, timestamps |
| `tests/test_app.py` | 32 | Real `app.py` driven through Streamlit `AppTest`: initial render, all six required examples, error states, Clear Inputs, operation switching, history order/cap/persistence, Clear History confirm/cancel/clear, toast, unexpected-exception path |

Run a single file or test, for example:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_app.py -q
.\.venv\Scripts\python.exe -m pytest tests/test_app.py -k "dividing_by_zero" -q
```

Lint and formatting checks:

```powershell
.\.venv\Scripts\ruff.exe check .
.\.venv\Scripts\ruff.exe format --check .
```

> **Note:** `tests/test_app.py` drives the full application, but the browser is
> simulated. The visual layout and interactions were additionally verified with
> Playwright against a live `streamlit run app.py` server.

### Manual test checklist

Run `streamlit run app.py`, then check:

1. **Initial state** — hero shows "Smart Calculator" and the exact subtitle
   "Simple, Fast & Intelligent Calculations."; Add is highlighted; both fields
   are empty; the result card shows the placeholder; history says
   "No calculations yet"; **Clear History** is disabled.
2. **`10 + 5`** → Calculate → result card shows `10 + 5 =`, `15`, the three
   facts (First number `10`, Second number `5`, Operation `Add`), and
   "Calculated successfully"; one history row appears.
3. **`10 − 5 = 5`**, **`10 × 5 = 50`**, **`10 ÷ 5 = 2`** → click each operation
   tile, then Calculate. The selected tile switches colour, the result card
   updates, and history grows newest-first.
4. **`10 ÷ 0`** → error message appears in the result card; history does not
   change; the operation and numbers stay so you can correct them.
5. **`2.5 + 1.5 = 4`** → select Add, type decimals, Calculate → result `4`.
6. **Empty fields** → press Calculate with both fields empty (and with only one
   filled) → "First number is required." / "Second number is required.".
7. **Clear Inputs** → clears both fields, the result card, and any error;
   history and the selected operation remain.
8. **Clear History** → click it → confirmation row appears and the button is
   temporarily disabled → **Cancel** keeps everything → repeat and choose
   **Yes, clear** → history is empty, the current result card stays, and a
   "History cleared" toast appears.
9. **Responsive** — resize the browser to about 820 px, 640 px, and 360 px:
   cards stay aligned, controls remain reachable, buttons never truncate, and
   no horizontal scrollbar appears.

---

## 🎨 Design and implementation notes

- **Visual language** — canvas `#070B18` with cyan/violet aurora glows; glass
  cards on a `rgba(22, 31, 61, 0.86) → rgba(11, 16, 35, 0.9)` gradient with
  16 px backdrop blur and hairline borders; accent `#7C5CFF`; semantic success
  `#34D399`, error `#FB7185`, warning `#FBBF24`.
- **Operation accents** — Add is emerald, Subtract amber, Multiply blue, Divide
  pink. Tiles are tinted in their operation colour when unselected and become
  accent-glass with a glowing border and white text when selected.
- **Typography** — Inter for body text and Space Grotesk for headings and the
  result headline, loaded through `.streamlit/config.toml` theme font URLs
  (Google Fonts; the app falls back gracefully to system fonts offline).
- **Two sources of truth for theme, on purpose** — `.streamlit/config.toml`
  themes native widgets before any CSS loads; `assets/style.css` layers the
  custom design system on top.

### Deviations from the original blueprint (and why)

| Blueprint idea | What was built | Why |
| --- | --- | --- |
| `st.segmented_control` for operations | Four literal `st.button` tiles (`op_add`, `op_subtract`, `op_multiply`, `op_divide`) in a 2×2 CSS grid | Gives four independently styled accent tiles with tooltips, exact symbols (`+ − × ÷`), and real `primary`/`secondary` states. Inputs live outside a form so clicking an operation button never discards half-typed numbers. |
| A form wrapping the inputs | Plain widgets + an inline `submitted` check on the Calculate button | A form cannot contain the operation buttons without them submitting it, and `st.number_input(value=None)` already lets empty fields be validated with friendly messages. |
| Inline SVG illustrations | CSS data-URI background images for the hero icon and empty-state glyphs; native Material icons (`:material/...:`) for buttons | Streamlit's `st.html` sanitizer removes inline `<svg>`; data-URI backgrounds survive and keep the same look. |
| Segmented-control footer hint about pressing Enter | Hint explains the decimal dot and that negative numbers are accepted | Without a form there is no Enter-to-submit behaviour, so the hint only states what is true. |

### Practical details

- **Icons** — the browser tab icon is 🧮; in-page icons use Streamlit's native
  Material Symbols support.
- **Toolbar hidden** — `.streamlit/config.toml` sets `toolbarMode = "minimal"`
  so the Streamlit developer toolbar stays out of the way. Change it to
  `"auto"` temporarily if you want the developer menu while working on the app.
- **Fonts offline** — if Google Fonts cannot be reached, the CSS font stacks
  fall back to system sans-serif fonts without breaking the layout.
- **Module identity** — domain classes live in imported modules (not in
  `app.py`) so `isinstance`/`Enum` checks remain reliable across Streamlit
  reruns.
- **Unexpected errors** — `app.py` catches `Exception` at the boundary, logs it
  with `logger.exception` (traceback goes to the server console only), and shows
  a generic friendly message in the result card.

---

## 📌 Assumptions and limitations

- **Python 3.11+** is required (`StrEnum`, `X | Y` type syntax). The project was
  built and tested with Python 3.14.4 on Windows; it uses no platform-specific
  code.
- **Floating-point arithmetic** — numbers are IEEE-754 doubles. Display
  formatting hides binary artefacts up to 12 significant digits, but this is not
  an arbitrary-precision or decimal-money calculator.
- **Session-only history** — reloading the page or opening a new tab starts a
  fresh session; there is no database or account system.
- **Keyboard** — inputs and buttons are fully keyboard accessible, but there is
  no global Enter shortcut or on-screen keypad.

### Ideas for future iterations

- Keyboard keypad and Enter-to-calculate.
- Extra unary operations (percent, square root, powers, memory keys).
- Downloadable history (CSV) or persistent storage.
- Light theme toggle using the same design tokens.

---

## 🩺 Troubleshooting

| Symptom | Fix |
| --- | --- |
| `streamlit` is not recognised | Activate the virtual environment first, or run `.\.venv\Scripts\python.exe -m streamlit run app.py`. |
| `Activate.ps1 cannot be loaded` in PowerShell | Run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in that terminal, or call the `.venv` interpreter directly as above. |
| Port 8501 is already in use | Run `streamlit run app.py --server.port 8502` and open `http://localhost:8502`. |
| Fonts look different | Google Fonts could not load (offline or blocked); the app falls back to system fonts. |
| Need to reinstall dependencies | `pip install -r requirements.txt` (runtime) or `pip install -r requirements-dev.txt` (runtime + tests + lint). |

---

Built with [Streamlit](https://streamlit.io/) · **Smart Calculator** — simple,
fast, and intelligent calculations.
