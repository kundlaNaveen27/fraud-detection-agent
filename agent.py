# agent.py
# LangGraph Fraud Detection Agent
# Uses AI reasoning + tools to analyze transactions

import os
from typing import TypedDict, List, Annotated
import operator
from dotenv import load_dotenv
from langgraph.graph import StateGraph, END
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage

from tools import (
    analyze_transaction_details,
    check_customer_history,
    check_fraud_rules,
    calculate_final_risk
)
from data import get_transaction, get_customer

load_dotenv()

# ── STEP 1: DEFINE STATE ─────────────────────────────
# State = agent's notebook
# Everything the agent knows and discovers
class FraudState(TypedDict):
    transaction: dict           # the transaction to analyze
    customer: dict              # customer history
    transaction_analysis: dict  # findings from tool 1
    history_analysis: dict      # findings from tool 2
    rules_analysis: dict        # findings from tool 3
    all_risk_factors: List[str] # combined risk factors
    total_risk_points: int      # total points before scoring
    risk_result: dict           # final score + decision
    report: str                 # final explanation report
    steps_taken: List[str]      # track what agent did


# ── STEP 2: DEFINE NODES ─────────────────────────────
# Each node = one step in the analysis

def load_data_node(state: FraudState) -> FraudState:
    """
    Node 1 — Load transaction and customer data
    """
    print("  📥 Loading transaction data...")

    txn = state["transaction"]
    customer_id = txn.get("customer_id", "")
    customer = get_customer(customer_id)

    steps = state.get("steps_taken", [])
    steps.append("Loaded transaction and customer data")

    return {
        **state,
        "customer": customer,
        "steps_taken": steps
    }


def analyze_transaction_node(state: FraudState) -> FraudState:
    """
    Node 2 — Analyze basic transaction details
    Checks amount, time, country, type
    """
    print("  🔍 Analyzing transaction details...")

    result = analyze_transaction_details(state["transaction"])

    steps = state.get("steps_taken", [])
    steps.append(
        f"Transaction analysis: found {len(result['risk_factors'])} "
        f"risk factors ({result['risk_points']} points)"
    )

    return {
        **state,
        "transaction_analysis": result,
        "steps_taken": steps
    }


def check_history_node(state: FraudState) -> FraudState:
    """
    Node 3 — Compare against customer history
    Detects behavioral anomalies
    """
    print("  📊 Checking customer history...")

    result = check_customer_history(state["transaction"])

    steps = state.get("steps_taken", [])
    steps.append(
        f"History check: found {len(result['risk_factors'])} "
        f"anomalies ({result['risk_points']} points)"
    )

    return {
        **state,
        "history_analysis": result,
        "steps_taken": steps
    }


def check_rules_node(state: FraudState) -> FraudState:
    """
    Node 4 — Apply banking fraud rules
    CTR, structuring, international wire rules
    """
    print("  📋 Checking fraud rules...")

    result = check_fraud_rules(state["transaction"])

    steps = state.get("steps_taken", [])
    steps.append(
        f"Rules check: {len(result['rules_triggered'])} "
        f"rules triggered ({result['risk_points']} points)"
    )

    return {
        **state,
        "rules_analysis": result,
        "steps_taken": steps
    }


def calculate_risk_node(state: FraudState) -> FraudState:
    """
    Node 5 — Combine all findings into risk score
    """
    print("  🧮 Calculating risk score...")

    # combine all risk factors
    all_factors = []
    total_points = 0

    # from transaction analysis
    txn_analysis = state.get("transaction_analysis", {})
    all_factors.extend(txn_analysis.get("risk_factors", []))
    total_points += txn_analysis.get("risk_points", 0)

    # from history analysis
    hist_analysis = state.get("history_analysis", {})
    all_factors.extend(hist_analysis.get("risk_factors", []))
    total_points += hist_analysis.get("risk_points", 0)

    # from rules analysis
    rules_analysis = state.get("rules_analysis", {})
    all_factors.extend(rules_analysis.get("rules_triggered", []))
    total_points += rules_analysis.get("risk_points", 0)

    # calculate final risk
    risk_result = calculate_final_risk(total_points)

    steps = state.get("steps_taken", [])
    steps.append(
        f"Risk calculated: {risk_result['risk_score']}/100 "
        f"→ {risk_result['decision']}"
    )

    return {
        **state,
        "all_risk_factors": all_factors,
        "total_risk_points": total_points,
        "risk_result": risk_result,
        "steps_taken": steps
    }


def generate_report_node(state: FraudState) -> FraudState:
    """
    Node 6 — Use AI to generate human-readable report
    This is where LLM adds value — explaining the decision
    """
    print("  📝 Generating AI report...")

    llm = ChatGroq(
        api_key=os.getenv("GROQ_API_KEY"),
        model_name="llama-3.3-70b-versatile"
    )

    txn = state["transaction"]
    risk_result = state.get("risk_result", {})
    risk_factors = state.get("all_risk_factors", [])
    customer = state.get("customer", {})
    hist_analysis = state.get("history_analysis", {})

    # format risk factors for AI
    factors_text = "\n".join([f"• {f}" for f in risk_factors])
    if not factors_text:
        factors_text = "• No significant risk factors found"

    response = llm.invoke([
        SystemMessage(content="""You are a senior fraud analyst 
        at a bank. Write clear, professional fraud analysis reports.
        Be specific about risks. Use banking terminology.
        Keep reports concise but comprehensive."""),

        HumanMessage(content=f"""
Write a fraud analysis report for this transaction:

TRANSACTION DETAILS:
- ID: {txn.get('id')}
- Customer: {customer.get('name', 'Unknown')}
- Amount: ${txn.get('amount'):,}
- Type: {txn.get('type')}
- Time: {txn.get('time')} on {txn.get('day')}
- Location: {txn.get('location')}
- Recipient: {txn.get('recipient')}
- Country: {txn.get('recipient_country')}

RISK FACTORS IDENTIFIED:
{factors_text}

RISK SCORE: {risk_result.get('risk_score')}/100
DECISION: {risk_result.get('decision')}
REQUIRED ACTION: {risk_result.get('action')}

Customer avg transaction: ${hist_analysis.get('avg_transaction', 0):,}
Account age: {hist_analysis.get('account_age', 0)} years

Write a professional 3-paragraph report:
1. Transaction summary and decision
2. Key risk factors and why they matter
3. Recommended actions for the bank
""")
    ])

    steps = state.get("steps_taken", [])
    steps.append("Generated AI analysis report")

    return {
        **state,
        "report": response.content,
        "steps_taken": steps
    }


# ── STEP 3: BUILD THE GRAPH ──────────────────────────
def create_fraud_agent():
    """
    Builds and compiles the LangGraph fraud detection agent
    """
    # create graph with our state
    graph = StateGraph(FraudState)

    # add all nodes
    graph.add_node("load_data", load_data_node)
    graph.add_node("analyze_transaction", analyze_transaction_node)
    graph.add_node("check_history", check_history_node)
    graph.add_node("check_rules", check_rules_node)
    graph.add_node("calculate_risk", calculate_risk_node)
    graph.add_node("generate_report", generate_report_node)

    # set entry point — where agent starts
    graph.set_entry_point("load_data")

    # add fixed edges — sequential flow
    graph.add_edge("load_data", "analyze_transaction")
    graph.add_edge("analyze_transaction", "check_history")
    graph.add_edge("check_history", "check_rules")
    graph.add_edge("check_rules", "calculate_risk")
    graph.add_edge("calculate_risk", "generate_report")
    graph.add_edge("generate_report", END)

    # compile — makes it runnable
    return graph.compile()


# ── STEP 4: RUN FUNCTION ─────────────────────────────
def analyze_transaction(transaction: dict) -> dict:
    """
    Main function — runs the fraud detection agent
    on a single transaction

    Returns complete analysis with report
    """
    print(f"\n🔍 Analyzing transaction: {transaction.get('id')}")
    print("=" * 50)

    # create agent
    agent = create_fraud_agent()

    # set initial state
    initial_state = {
        "transaction": transaction,
        "customer": {},
        "transaction_analysis": {},
        "history_analysis": {},
        "rules_analysis": {},
        "all_risk_factors": [],
        "total_risk_points": 0,
        "risk_result": {},
        "report": "",
        "steps_taken": []
    }

    # run agent
    result = agent.invoke(initial_state)

    print(f"\n✅ Analysis complete!")
    print(f"   Decision: {result['risk_result'].get('decision')}")
    print(f"   Risk Score: {result['risk_result'].get('risk_score')}/100")

    return result