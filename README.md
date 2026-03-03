# Student Portal (Flask)

Full-stack Flask student portal with authentication, course enrollment, and a grade dashboard.

## Setup (Windows / PowerShell)

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

Run the app:

```powershell
python run.py
```

Seed sample courses (optional):

```powershell
$env:FLASK_APP="run.py"
flask seed
```

Then open `http://127.0.0.1:5000/`.

## Running tests

Unit tests:

```powershell
python -m unittest -v
```

Selenium tests will be added under `tests/selenium/` and run in CI headless mode.
