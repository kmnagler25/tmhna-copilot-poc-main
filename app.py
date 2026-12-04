import streamlit as st
import sqlite3
import pandas as pd
from database import init_db, DB_NAME
from agent import diagnose_fault, execute_sap_order

st.set_page_config(page_title="TMHNA Cross-Brand Service Copilot", layout="wide")
init_db()

st.markdown("""
<div style="background-color:#991B1B; padding:18px 24px; border-radius:8px; margin-bottom:20px;">
    <h1 style="color:white; margin:0; font-size:28px;">TMHNA CROSS-BRAND SERVICE & PARTS COPILOT</h1>
    <p style="color:#F1F5F9; margin:4px 0 0 0; font-size:14px;">Headless Clean-Core AI | SAP Datasphere Knowledge Graph | Zero-Trust Entra ID Propagation</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.header("Zero-Trust Session Context")
    user_email = st.text_input("Entra ID Principal", "m.chen@syracuse-raymond.com")
    sap_role = st.selectbox("SAP Propagated Role", ["Z_DEALER_SVC_MGR", "Z_DEALER_TECH_READONLY"])
    st.info("Approval Policy:\n- < $2,500: Tier-1 Single Sign-Off\n- >= $2,500: Tier-2 Dual Sign-Off")
    if st.button("Reset Demo Database"):
        import os
        if os.path.exists(DB_NAME):
            os.remove(DB_NAME)
        init_db()
        st.session_state.clear()
        st.rerun()

col1, col2 = st.columns([1.25, 1])

with col1:
    st.subheader("1. Dealer Copilot Assistant")
    
    # Quick prompt buttons OR free-text chat input
    quick_col1, quick_col2 = st.columns(2)
    if quick_col1.button("Simulate Alert: #R-402 (#HYD99)"):
        st.session_state["active_truck"] = "#R-402"
        st.session_state["user_prompt"] = "Truck #R-402 in Syracuse threw hydraulic fault #HYD99. Find a compatible replacement part and check stock."
    if quick_col2.button("Simulate Alert: #R-815 (#DRV44)"):
        st.session_state["active_truck"] = "#R-815"
        st.session_state["user_prompt"] = "Truck #R-815 in Syracuse has drive fault #DRV44. Can we source a cross-brand motor?"

    prompt = st.chat_input("Ask TMHNA Copilot (e.g., 'Check replacement options for #R-402')...")
    if prompt:
        st.session_state["user_prompt"] = prompt
        st.session_state["active_truck"] = "#R-815" if "815" in prompt or "DRV" in prompt else "#R-402"

    if "active_truck" in st.session_state:
        with st.chat_message("user"):
            st.write(st.session_state["user_prompt"])

        diag = diagnose_fault(st.session_state["active_truck"])
        eq = diag["equipment"]
        kg = diag["graph_match"]

        with st.chat_message("assistant"):
            st.markdown(
                f"I diagnosed **{eq['brand']} {eq['truck_id']}** ({eq['location']}, fault `{eq['fault_code']}`). "
                f"Syracuse has **0** units of `{eq['failed_part']}`, so I queried the **SAP Datasphere Knowledge Graph**:\n"
                f"- **Verified Match:** `{kg['source_part']}` —[**{kg['relationship']}**]→ **`{kg['substitute_part']}`** ({kg['description']})\n"
                f"- **Available Stock:** **Columbus, IN** has stock ready for immediate dispatch (`${kg['unit_price']:,.2f}`)."
            )

            if sap_role == "Z_DEALER_TECH_READONLY":
                st.error("SoD Block: Read-only technician role cannot commit SAP service orders.")
            elif diag["requires_dual_signoff"]:
                st.warning(f"Tier-2 Governance Gate (${kg['unit_price']:,.2f} >= $2,500): Dual supervisor sign-off required.")
                dual_ok = st.checkbox("Secondary Regional Supervisor Countersignature Verified")
                if st.button("Approve & Commit Clean-Core SAP Order", type="primary", disabled=not dual_ok):
                    st.session_state["last_receipt"] = execute_sap_order(user_email, sap_role, diag, "Columbus, IN")
                    st.rerun()
            else:
                st.info(f"Tier-1 Governance Gate (${kg['unit_price']:,.2f} < $2,500): Single manager approval authorized.")
                if st.button("Approve & Commit Clean-Core SAP Order", type="primary"):
                    st.session_state["last_receipt"] = execute_sap_order(user_email, sap_role, diag, "Columbus, IN")
                    st.rerun()

with col2:
    st.subheader("2. Live S/4HANA Stock & Audit Log")
    conn = sqlite3.connect(DB_NAME)
    live_inv = pd.read_sql_query("SELECT * FROM inventory", conn)
    st.markdown("**Live S/4HANA Material Stock (`API_MATERIAL_STOCK_SRV`)**")
    st.dataframe(live_inv, use_container_width=True, hide_index=True)

    if "last_receipt" in st.session_state:
        st.markdown("**Latest Immutable JSON Audit Receipt**")
        st.json(st.session_state["last_receipt"])
    conn.close()
    