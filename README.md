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

   ## Live Demo Walkthrough (4 Key Beats)
1. **Tier-1 Approval (`<$2,500`):** Click **Simulate Alert: #R-402 (#HYD99)** to see the Knowledge Graph map `#RY-884` -> `#TY-884` (`$1,420.00`), then click **Approve & Commit Clean-Core SAP Order** to watch Columbus stock drop from `6` to `5` and generate an immutable JSON audit receipt.
2. **Segregation of Duties (SoD) Block:** Switch the sidebar role to `Z_DEALER_TECH_READONLY` to verify read-only technicians are blocked from committing SAP orders.
3. **Tier-2 Dual Sign-Off (`>=$2,500`):** Click **Simulate Alert: #R-815 (#DRV44)** (`$3,250.00`) to see the approval button stay locked until the secondary regional supervisor checkbox is verified.
4. **Reset:** Click **Reset Demo Database** in the sidebar to restore starting warehouse inventory between rehearsals.
