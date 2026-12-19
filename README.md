# StartupSetu AI

AI-enabled digital facilitation platform connecting startups, incubators and ecosystem support.

## Current application

The project currently runs as a single Streamlit application in `app.py`.

### Startup workspace
- Account registration and login
- Startup profile and pitch details
- Incubator discovery and applications
- Application status and onboarding documents
- Government grants, investors and job listings

### Incubator workspace
- Incubator profile and programmes
- Startup application review
- Mentor and investor meeting tracking
- Partners, resources and onboarding documents
- Funding and traction tracking

## Technology
- Python 3.11+
- Streamlit
- PostgreSQL
- SQLAlchemy
- pandas and Plotly
- bcrypt
- python-dotenv

## Setup

1. Clone the repository.
2. Create and activate a virtual environment.
3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Create a local `.env` file in the project root. Do not commit this file.

```env
DATABASE_URL=postgresql+psycopg2://USERNAME:PASSWORD@localhost:5432/startupsetu_ai
```

Replace the placeholders with your local PostgreSQL credentials and database name.

5. Start the application:

```bash
streamlit run app.py
```

## Repository structure

```text
StartupSetu_AI/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
└── .vscode/
    └── settings.json
```

## Database

The application connects to PostgreSQL using `DATABASE_URL`. Back up your database before changing existing tables or application models.

## Development note

This is the current single-file application structure. Keep new dependencies and files limited to features that are actually implemented. Separate modules should be introduced only when the application is deliberately refactored.
