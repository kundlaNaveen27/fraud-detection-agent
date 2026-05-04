import streamlit as st
from agent import analyze_transaction
from data import SAMPLE_TRANSACTIONS, get_transaction

# ── PAGE CONFIG ──────────────────────────────────────
st.set_page_config(
    page_title="Fraud Detection Agent",
    page_icon="🏦",
    layout="wide"
)

st.title("🏦 Banking Fraud Detection Agent")
st.markdown("""
AI-powered fraud detection using LangGraph agents.
Analyzes transactions through multiple detection layers autonomously.
""")
st.divider()

# ── SIDEBAR ──────────────────────────────────────────
with st.sidebar:
    st.header("🔍 Select Transaction")

    txn_options = {
        f"{t['id']} — ${t['amount']:,} {t['type']} "
        f"({t['recipient_country']})": t['id']
        for t in SAMPLE_TRANSACTIONS
    }

    selected = st.selectbox(
        "Choose a transaction:",
        options=list(txn_options.keys())
    )

    txn_id = txn_options[selected]
    transaction = get_transaction(txn_id)

    st.divider()

    if transaction:
        st.header("📋 Transaction Details")
        st.markdown(f"**ID:** {transaction['id']}")
        st.markdown(f"**Amount:** ${transaction['amount']:,}")
        st.markdown(f"**Type:** {transaction['type']}")
        st.markdown(f"**Time:** {transaction['time']}")
        st.markdown(f"**Day:** {transaction['day']}")
        st.markdown(f"**Location:** {transaction['location']}")
        st.markdown(f"**Recipient:** {transaction['recipient']}")
        st.markdown(f"**Country:** {transaction['recipient_country']}")

    st.divider()

    analyze_btn = st.button(
        "🚀 Analyze Transaction",
        type="primary",
        use_container_width=True
    )

    st.divider()

    # analyze all button
    analyze_all_btn = st.button(
        "📊 Analyze All Transactions",
        use_container_width=True
    )

# ── MAIN AREA ────────────────────────────────────────
if not analyze_btn and not analyze_all_btn:

    # welcome screen
    st.markdown("### How It Works")
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.info("""
        **Step 1**
        🔍 Transaction
        Analysis
        Amount, time,
        location, type
        """)
    with col2:
        st.info("""
        **Step 2**
        📊 History
        Check
        Compare against
        customer patterns
        """)
    with col3:
        st.info("""
        **Step 3**
        📋 Rules
        Engine
        CTR, AML and
        banking rules
        """)
    with col4:
        st.info("""
        **Step 4**
        🤖 AI Report
        Professional
        fraud analysis
        """)

    st.markdown("### 👈 Select a transaction and click Analyze!")

# ── SINGLE TRANSACTION ANALYSIS ──────────────────────
elif analyze_btn and transaction:

    with st.spinner("🤖 Agent analyzing transaction..."):
        result = analyze_transaction(transaction)

    risk = result["risk_result"]
    score = risk["risk_score"]

    # decision banner
    if risk["decision"] == "APPROVE":
        st.success(f"## {risk['color']} {risk['decision']} — Score: {score}/100")
    elif risk["decision"] in ["FLAG", "REVIEW"]:
        st.warning(f"## {risk['color']} {risk['decision']} — Score: {score}/100")
    else:
        st.error(f"## {risk['color']} {risk['decision']} — Score: {score}/100")

    st.markdown(f"**Required Action:** {risk['action']}")
    st.divider()

    # two columns
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("⚠️ Risk Factors")
        factors = result.get("all_risk_factors", [])
        if factors:
            for factor in factors:
                st.markdown(f"- {factor}")
        else:
            st.success("No risk factors detected ✅")

        st.divider()

        st.subheader("🔄 Agent Steps")
        for i, step in enumerate(result["steps_taken"]):
            st.markdown(f"{i+1}. {step}")

    with col2:
        st.subheader("📊 Risk Breakdown")

        txn_pts = result.get(
            "transaction_analysis", {}
        ).get("risk_points", 0)

        hist_pts = result.get(
            "history_analysis", {}
        ).get("risk_points", 0)

        rules_pts = result.get(
            "rules_analysis", {}
        ).get("risk_points", 0)

        col_a, col_b = st.columns(2)
        with col_a:
            st.metric("Transaction", f"{txn_pts} pts")
            st.metric("History", f"{hist_pts} pts")
        with col_b:
            st.metric("Rules", f"{rules_pts} pts")
            st.metric("Total Score", f"{score}/100")

    st.divider()

    # AI report
    st.subheader("📝 AI Analysis Report")
    st.markdown(result["report"])

# ── ALL TRANSACTIONS ANALYSIS ────────────────────────
elif analyze_all_btn:

    st.subheader("📈 Analyzing All Transactions...")

    results_summary = []
    progress = st.progress(0)
    status = st.empty()

    for i, txn in enumerate(SAMPLE_TRANSACTIONS):
        status.text(f"Analyzing {txn['id']}...")

        with st.spinner(f"Processing {txn['id']}..."):
            r = analyze_transaction(txn)
            risk_r = r["risk_result"]

            results_summary.append({
                "ID": txn["id"],
                "Customer": txn["customer_id"],
                "Amount": f"${txn['amount']:,}",
                "Type": txn["type"],
                "Country": txn["recipient_country"],
                "Time": txn["time"],
                "Risk Score": f"{risk_r['risk_score']}/100",
                "Decision": f"{risk_r['color']} {risk_r['decision']}"
            })

        progress.progress((i + 1) / len(SAMPLE_TRANSACTIONS))

    status.text("✅ All transactions analyzed!")

    st.divider()
    st.subheader("📊 Results Summary")
    st.dataframe(results_summary, use_container_width=True)

    # summary stats
    st.divider()
    decisions = [r["Decision"] for r in results_summary]
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        blocked = sum(1 for d in decisions if "BLOCK" in d)
        st.metric("🔴 Blocked", blocked)
    with col2:
        reviewed = sum(1 for d in decisions if "REVIEW" in d)
        st.metric("🟠 Review", reviewed)
    with col3:
        flagged = sum(1 for d in decisions if "FLAG" in d)
        st.metric("🟡 Flagged", flagged)
    with col4:
        approved = sum(1 for d in decisions if "APPROVE" in d)
        st.metric("🟢 Approved", approved)