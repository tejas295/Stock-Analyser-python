# Stock Analyser

A Flask app that shows a stock quote and a daily closing-price chart using Alpha Vantage. The INR figure is an estimate using a fixed conversion rate, not a live exchange rate.

## One-time Windows setup

From the project folder in VS Code's PowerShell terminal:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

If you already have a `.env` file, keep it instead of copying over it. [Get your own Alpha Vantage API key](https://www.alphavantage.co/support/#api-key), open `.env`, and put the key next to `ALPHA_VANTAGE_API_KEY=`. Do not put the real key in `.env.example`, source code, or commits. Git ignores `.env`.

## Run it

```powershell
.\.venv\Scripts\python.exe app.py
```

Open http://127.0.0.1:5000 and search for a symbol like `AAPL`. You can also run `run_app.bat` by double-clicking it. Restart the app after changing `.env`. For deployment, set `ALPHA_VANTAGE_API_KEY` in the host's secret or environment settings; an existing environment variable takes priority over the local file.

If a key was previously published, ask [Alpha Vantage support](https://www.alphavantage.co/support/) to revoke it. Removing it from the current code does not disable it or remove it from old Git commits.

## Tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests
```

Tests use simulated Alpha Vantage responses. They do not need a real key or consume API quota.
