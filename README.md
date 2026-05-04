# 🏦 Banking Fraud Detection Agent

AI-powered fraud detection using LangGraph agents.
Analyzes transactions through multiple detection 
layers autonomously.

## 🚀 Live Demo
👉 [Try it here](your-streamlit-url)

## How It Works
The LangGraph agent runs 6 autonomous steps:

1. **Load Data** — fetch transaction + customer history
2. **Transaction Analysis** — amount, time, location, type
3. **History Check** — compare against customer patterns
4. **Rules Engine** — CTR, AML, banking compliance rules
5. **Risk Calculation** — combine all findings into score
6. **AI Report** — generate professional analysis

## Risk Decisions
| Score | Decision | Action |
|-------|----------|--------|
| 0-24 | 🟢 APPROVE | Auto-approved |
| 25-54 | 🟡 FLAG | Manual review |
| 55-74 | 🟠 REVIEW | Hold transaction |
| 75-100 | 🔴 BLOCK | Block + contact customer |

## What Makes This Different
Most fraud detection = simple if/else rules.
This agent:
- Reasons across multiple factors simultaneously
- Explains WHY it flagged each transaction
- Applies real banking rules (CTR, AML)
- Generates professional audit reports
- Uses LangGraph for autonomous multi-step reasoning

## Tech Stack
- **LangGraph** — agent orchestration
- **LangChain + Groq** — AI reasoning
- **LLaMA 3.3 70B** — report generation
- **Streamlit** — web interface

## Setup
```bash
pip install -r requirements.txt
```

Add to `.env`:
```
GROQ_API_KEY=your_key
```

Run:
```bash
streamlit run app.py
```

## Sample Transactions
| ID | Amount | Decision |
|----|--------|----------|
| TXN001 | $15,000 wire to Nigeria 2AM | 🔴 BLOCK |
| TXN002 | $800 Amazon purchase | 🟡 FLAG |
| TXN003 | $5,000 ATM Las Vegas 11PM | 🟠 REVIEW |
| TXN004 | $350 grocery store | 🟢 APPROVE |
| TXN005 | $25,000 crypto 3AM | 🔴 BLOCK |

## What I Learned
- LangGraph state management
- Multi-node agent architecture
- Conditional routing based on risk scores
- Banking fraud rules (CTR, AML, structuring)
- Autonomous AI reasoning patterns

## Future Improvements
- Real database connection (PostgreSQL)
- Kafka consumer for live transactions
- Redis caching for repeated analyses
- FastAPI endpoint for bank system integration
- Model fine-tuning on real fraud datasets
