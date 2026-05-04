from agent import analyze_transaction
from data import SAMPLE_TRANSACTIONS

for txn in SAMPLE_TRANSACTIONS:
    result = analyze_transaction(txn)
    risk = result["risk_result"]
    print(f"\n{risk['color']} {txn['id']}: "
          f"${txn['amount']:,} → "
          f"{risk['decision']} "
          f"(Score: {risk['risk_score']}/100)")
    print("-" * 40)