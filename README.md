# TMHNA Cross-Brand Service & Parts Copilot (PoC)

Local prototype demonstrating a Headless Clean-Core AI copilot backed by a simulated SAP Datasphere Federated Knowledge Graph (`#RY-884` <-> `#TY-884`), Entra ID role propagation, tiered approval gates (`<$2,500` vs. `>=$2,500`), and immutable JSON audit logging.

## Quick Start
1. Create and activate a virtual environment:
   `python -m venv .venv`
   `.\.venv\Scripts\Activate.ps1`
2. Install dependencies:
   `pip install -r requirements.txt`
3. Seed the local SQLite database:
   `python database.py`
4. Launch the Streamlit UI:
   `python -m streamlit run app.py`