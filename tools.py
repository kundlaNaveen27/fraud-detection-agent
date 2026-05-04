# tools.py
# Tools the fraud detection agent can use

from data import get_customer, SAMPLE_TRANSACTIONS


def analyze_transaction_details(transaction: dict) -> dict:
    """
    Tool 1 — Analyzes basic transaction details
    """
    risk_factors = []
    risk_points = 0

    amount = transaction.get("amount", 0)
    if amount > 10000:
        risk_factors.append(f"Very large amount: ${amount:,}")
        risk_points += 30
    elif amount > 5000:
        risk_factors.append(f"Large amount: ${amount:,}")
        risk_points += 15
    elif amount > 2000:
        risk_factors.append(f"Above average amount: ${amount:,}")
        risk_points += 5

    time = transaction.get("time", "")
    if any(t in time for t in ["12:00 AM", "1:", "2:", "3:", "4:"]):
        risk_factors.append(f"Unusual hour: {time}")
        risk_points += 20

    country = transaction.get("recipient_country", "")
    high_risk_countries = [
        "Nigeria", "Russia", "North Korea",
        "Iran", "Cayman Islands", "Unknown"
    ]
    if country in high_risk_countries:
        risk_factors.append(f"High risk country: {country}")
        risk_points += 35

    txn_type = transaction.get("type", "")
    if txn_type == "wire_transfer":
        risk_factors.append("Wire transfer — harder to reverse")
        risk_points += 10

    return {
        "risk_factors": risk_factors,
        "risk_points": risk_points,
        "amount": amount,
        "time": time,
        "country": country,
        "type": txn_type
    }


def check_customer_history(transaction: dict) -> dict:
    """
    Tool 2 — Compares against customer history
    """
    customer_id = transaction.get("customer_id")
    customer = get_customer(customer_id)
    risk_factors = []
    risk_points = 0

    if not customer:
        return {
            "risk_factors": ["Unknown customer"],
            "risk_points": 40,
            "avg_transaction": 0,
            "account_age": 0
        }

    amount = transaction.get("amount", 0)
    avg = customer.get("avg_transaction", 0)
    max_txn = customer.get("max_transaction", 0)

    if amount > max_txn * 3:
        risk_factors.append(
            f"Amount ${amount:,} is {amount//avg}x customer average"
        )
        risk_points += 25
    elif amount > max_txn:
        risk_factors.append(
            f"Amount ${amount:,} exceeds customer max ${max_txn:,}"
        )
        risk_points += 15

    usual_locations = customer.get("usual_locations", [])
    txn_location = transaction.get("location", "")
    if txn_location not in usual_locations and txn_location != "Unknown":
        risk_factors.append(
            f"Unusual location: {txn_location} "
            f"(usually: {', '.join(usual_locations)})"
        )
        risk_points += 15

    prev_flags = customer.get("previous_flags", 0)
    if prev_flags > 0:
        risk_factors.append(f"Customer has {prev_flags} previous flag(s)")
        risk_points += 10 * prev_flags

    age = customer.get("account_age_years", 0)
    if age < 1:
        risk_factors.append("New account — less than 1 year old")
        risk_points += 20

    return {
        "customer_name": customer.get("name"),
        "risk_factors": risk_factors,
        "risk_points": risk_points,
        "avg_transaction": avg,
        "account_age": age
    }


def check_fraud_rules(transaction: dict) -> dict:
    """
    Tool 3 — Applies standard banking fraud rules
    """
    risk_factors = []
    risk_points = 0

    amount = transaction.get("amount", 0)
    txn_type = transaction.get("type", "")
    country = transaction.get("recipient_country", "")
    day = transaction.get("day", "")

    if amount >= 10000:
        risk_factors.append(
            "⚠️ CTR Rule: Transaction ≥$10,000 "
            "requires Currency Transaction Report"
        )
        risk_points += 20

    if 8000 <= amount <= 9999:
        risk_factors.append(
            "⚠️ Structuring Alert: Amount just below "
            "$10,000 CTR threshold"
        )
        risk_points += 30

    if txn_type == "wire_transfer" and country != "USA":
        risk_factors.append(
            f"⚠️ International Wire to {country} — "
            "enhanced due diligence required"
        )
        risk_points += 15

    if day in ["Saturday", "Sunday"] and amount > 5000:
        risk_factors.append(
            "⚠️ Weekend large transfer — "
            "reduced monitoring hours"
        )
        risk_points += 10

    return {
        "rules_triggered": risk_factors,
        "risk_points": risk_points,
        "rules_checked": 4
    }


def calculate_final_risk(all_risk_points: int) -> dict:
    """
    Tool 4 — Calculates final risk score and decision
    """
    score = min(100, all_risk_points)

    if score < 25:
        decision = "APPROVE"
        color = "🟢"
        action = "Transaction approved automatically"
    elif score < 55:
        decision = "FLAG"
        color = "🟡"
        action = "Flag for manual review within 24 hours"
    elif score < 75:
        decision = "REVIEW"
        color = "🟠"
        action = "Hold transaction — immediate review required"
    else:
        decision = "BLOCK"
        color = "🔴"
        action = "Block transaction — contact customer immediately"

    return {
        "risk_score": score,
        "decision": decision,
        "color": color,
        "action": action
    }