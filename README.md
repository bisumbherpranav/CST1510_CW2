<div align="center">

# Pranav's Data App

**A Streamlit application for exploring a country-level COVID-19 dataset.**

[![Python](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/built%20with-Streamlit-ff4b4b.svg)](https://streamlit.io/)

[Demo Video](https://youtu.be/WHphSPSdssI) 

<img src="images/image.png" alt="Dashboard screenshot" width="800">

</div>

---

## About

Users can register and log in, inspect and manage records, compare countries and continents in a dashboard, and ask an AI assistant questions about the data.

## Features

- **Accounts:** register and log in with passwords stored as salted bcrypt hashes.
- **Data browser:** search records by a selected column, filter by reported deaths, sort results, and view the matching rows.
- **Dashboard:** filter by continent and country, review summary metrics, and compare reported totals and population-based rates.
- **Record management:** add rows, edit individual values, and delete rows.
- **Ask AI:** ask questions about the dataset using Groq. The app supplies a compact dataset summary and relevant matching rows to the model.

## Data

The app gets country-level COVID-19 records from the [disease.sh COVID-19 API](https://disease.sh/), using its `/v3/covid-19/countries` endpoint. `fetch_data.py` keeps the country, continent, cases, deaths, recovered, tests, population, and active fields, then saves them to `DATA/raw.csv`.

The source data is a snapshot and does not include dates. The dashboard can compare reported values, but it cannot show how they changed over time. Figures should be understood as values in the fetched dataset, not necessarily current totals.

## Technology

| Area | Tools |
|---|---|
| Language and app | Python, Streamlit |
| Data handling | pandas, requests |
| Database | SQLite |
| Password security | bcrypt |
| AI integration | OpenAI Python client with Groq's compatible API |
| Tests | pytest |

## Getting Started

### Requirements

- Python 3.11 or later
- Internet access to fetch the dataset and use the AI feature
- A Groq API key to use Ask AI (the rest of the app works without it)

### Install and run

Clone the repository and open a terminal in its folder:

```powershell
git clone https://github.com/bisumbherpranav/CST1510_CW2.git
cd CST1510_CW2
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python fetch_data.py
python load_data.py
streamlit run main.py
```

If PowerShell does not allow environment activation, run the app using the virtual environment directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe fetch_data.py
.\.venv\Scripts\python.exe load_data.py
.\.venv\Scripts\python.exe -m streamlit run main.py
```

`fetch_data.py` downloads and prepares the CSV. `load_data.py` imports that CSV into the SQLite database at `DATA/app.db`. Run these setup commands again when you want to refresh the data; loading the CSV replaces the records table.

### Configure Ask AI

The AI page uses Groq by default. Create a Groq API key and put it in `.streamlit/secrets.toml`:

```toml
AI_API_KEY = "your-groq-api-key"
```

Alternatively, set an environment variable named `AI_API_KEY` before starting Streamlit. The environment variable takes precedence over the secrets file. Keep the key private: `.streamlit/secrets.toml` is excluded from Git, and the app sends the question and relevant dataset context to the configured AI provider when you use Ask AI.

The provider and model are configured in `app_model/ai.py`. The current Groq model is `openai/gpt-oss-120b`. If you change providers or models, use a key and model ID supported by that provider.

## Using the App

1. Open the app and register an account, then log in.
2. Use the sidebar to open **Data**, **Dashboard**, **Manage**, or **Ask AI**.
3. Use **Data** to search and sort the records, and filter by the deaths range.
4. Use **Dashboard** to select continents or countries and compare the reported totals and rates.
5. Use **Manage** to add, edit, or delete database records.
6. Use **Ask AI** to ask questions about the dataset. Clear chat to start a fresh conversation.

<img src="images/image-1.png" alt="Data page" width="400"> <img src="images/image.png" alt="Dashboard page" width="400" > <img src="images/image-2.png" alt="Manage page" width="400"> <img src="images/image-3.png" alt="Ask AI page" width="400">

## How It Works

1. `main.py` initializes Streamlit session state, ensures the users table exists, and provides registration and login forms.
2. Login and registration logic in `app_model/users.py` validates credentials and stores bcrypt password hashes in SQLite. `app_model/session.py` tracks the logged-in user between Streamlit reruns and protects the app pages.
3. `fetch_data.py` requests the country data from disease.sh and writes a cleaned CSV. `load_data.py` loads the CSV into the records table in SQLite.
4. The pages read or update the database through shared helpers in `app_model/records.py` and `app_model/db.py`.
5. The Ask AI page passes a data summary and question-relevant rows to the AI provider as context. Check AI answers against the dataset, since the model may still include information that is not in that context.

## Project Structure

```text
CST1510_CW2/
├── main.py                 # Streamlit entry point: registration and login
├── auth.py                 # Earlier command-line authentication exercise
├── fetch_data.py           # Fetch and prepare country COVID-19 data
├── load_data.py            # Load the CSV data into SQLite
├── app_model/
│   ├── ai.py               # AI provider settings, data context, and chat calls
│   ├── db.py               # SQLite database connection
│   ├── records.py          # Read, search, add, update, and delete data rows
│   ├── schema.py           # Database table creation
│   ├── session.py          # Login state and page access checks
│   └── users.py            # User registration, login, and password hashing
├── pages/
│   ├── 1_Data.py           # Search, filter, sort, and view records
│   ├── 2_Dashboard.py     # COVID-19 metrics, charts, and comparisons
│   ├── 3_Manage.py        # Add, edit, and delete records
│   └── 4_Ask_AI.py        # Ask questions about the dataset
├── DATA/
│   ├── raw.csv             # Downloaded source data
│   └── app.db              # SQLite database created by the app
├── tests/
│   └── test_project.py     # Automated tests for accounts, records, and AI helpers
├── .streamlit/
│   └── secrets.toml        # Local API key configuration; do not commit
├── requirements.txt        # Python dependencies
└── README.md
```

## Tests

Run the automated tests from the project folder:

```powershell
python -m pytest
```

The tests use temporary databases and a fake AI client, so they do not need a real API key or make network calls.

## Security Notes

- Passwords are stored as salted bcrypt hashes, not as plain text.
- SQL query values use parameters; column names used for record operations are checked against the database columns.
- Keep API keys in the ignored secrets file or environment variables, never in source code or commits.
- Only logged-in users can access the data pages.

## Author

**Pranav Bisumbher** · M01144608 · [GitHub](https://github.com/bisumbherpranav/CST1510_CW2)  
Built for **CST1510**, Middlesex University.

## Acknowledgements

- **Data:** [disease.sh COVID-19 API](https://disease.sh/)
- **Libraries:** [Streamlit](https://docs.streamlit.io/), [pandas](https://pandas.pydata.org/), [requests](https://docs.python-requests.org/en/latest/), [bcrypt](https://pypi.org/project/bcrypt/), [OpenAI Python library](https://github.com/openai/openai-python), and [pytest](https://docs.pytest.org/)
- **Generative AI:** help investigate the API errors, understand parts of the code, and add explanatory comments.
