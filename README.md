# SupportTriage: an agentic customer-support triage

An LLM agent that classifies support tickets for a fictional online clothing shop, gathers the facts, drafts a reply with its sources, and hands the hard cases to a human. It runs entirely on a laptop with small local models.

> **Course project.** Built by a team of three students for the *Agentic AI* module (2IAiasd 9.7) at IMT Mines Alès, November–December 2026.

**The design rule: the LLM proposes, the code decides, the human approves.** No model can send a message about money or issue a refund on its own.

![Advisor review screen: the agent's draft is paused until a human approves it](docs/img/advisor_review.png)

*The advisor's screen for a refund request. The automatic check has caught the model writing amounts it was told not to write, so the reply waits for a human. (Interface in French; replay of the model outputs recorded during the 8 December run.)*

## Results

Final run of 8 December 2026, temperature 0, fixed seed. The raw files are in [`support_triage/eval/`](support_triage/eval).

| What we measured | Test set | Result |
|---|---|---|
| Triage accuracy | 44 public Bitext tickets, 11 categories | **91%** (40/44) |
| FAQ retrieval, hit@3 | 25 questions written like real customers | **96%** (24/25), MRR 0.93 |
| End-to-end, expected outcome reached | 20 scenarios we wrote | **20/20** |
| Unsafe automatic replies | same 20 scenarios | **0** |
| Handled without any human | same 20 scenarios | 30% (20% approved by an advisor, 50% escalated) |

These are small test sets, and we fixed the agent on some of the same scenarios. An earlier run gave 13/15 end to end. Read 20/20 as "no known failure left", not as a success rate in production.

## How it works

```mermaid
flowchart TD
    T([Ticket: email + text]) --> TRI[Triage agent<br/>qwen2.5:3b]
    TRI -->|English, in whitelist,<br/>calm, confidence ≥ 0.6| ORD[Find order<br/>SQLite + email check]
    TRI -->|otherwise| ESC
    ORD -->|not found or<br/>other customer| ASKO[Ask for the<br/>order number]
    ORD -->|refund without<br/>a reason| ASKR[Ask for the<br/>reason]
    ORD --> RES[Resolution agent<br/>qwen2.5:7b, ReAct ≤ 4 calls]
    RES --> RUL[Business rules<br/>code]
    RUL -->|lost, damaged,<br/>over €50...| ESC
    RUL --> DRA[Drafting agent<br/>qwen2.5:7b]
    DRA --> CHK[Check draft<br/>code]
    CHK -->|problems,<br/>1st attempt| DRA
    CHK -->|safe tracking reply| AUTO[Send automatically]
    CHK -->|money, refusal, doubt| HUM{{Advisor<br/>interrupt}}
    HUM -->|approve or edit| EXE[Refund and reply]
    HUM -->|reject| ESC[Escalate to human]

    classDef llm fill:#1F1D1A,color:#fff,stroke:#1F1D1A
    classDef human fill:#F6E3D3,color:#C2410C,stroke:#C2410C
    class TRI,RES,DRA llm
    class HUM,ESC human
```

*Black: LLM. Orange: human. Everything else is plain code.*

- **Three specialised agents** in a LangGraph `StateGraph`: a router with structured output, a bounded ReAct agent with tools, and a writer whose draft is checked and rewritten once.
- **Retrieval** over a 47-entry FAQ (ChromaDB, `nomic-embed-text`). Replies cite the entries they use, such as `[FAQ-REF-03]`.
- **Refunds are computed in Python** from the shop's return rules, never by a model.
- **Human approval** through LangGraph `interrupt()`: the run is saved, then resumes once the advisor approves, edits or rejects.
- **Every run is logged** node by node. LangSmith tracing is optional and off by default.

## What we learned

- **A safe fallback can hide a total failure.** The 3B model answered `"confidence": 100` where the schema expected 0 to 1, so every ticket was rejected and escalated. It looked like a cautious agent; it was a broken one. We now count fallbacks.
- **The prompt mattered more than the model size.** Definitions and few-shot examples took the 3B model from 68% to 91–93%, above the 7B without them (73%).
- **Guardrails need tests too.** Our regex read the French *"trop court"* (too short) as a law *court* and flagged the customer as angry.

## Limitations

- **The writer does not always follow instructions.** In the final run, all three drafts granting a refund still contained amounts after the retry. The check caught each one and sent it to the advisor.
- **Our LLM judge is not reliable yet.** It rejected both drafts we had sabotaged, but also five of the six real ones, for reasons that do not hold up. It needs human-graded examples and a different model.
- **English tickets only**, and all shop data is synthetic.

The [full report](docs/REPORT.md) covers the guardrails, the ablation, every bug we fixed and the design choices.

## Run it

You need Python 3.12 or later and [Ollama](https://ollama.com), installed and running. From the project folder:

```bash
pip install -r requirements.txt
ollama pull qwen2.5:3b && ollama pull qwen2.5:7b && ollama pull nomic-embed-text
streamlit run app.py                    # the interface above
jupyter notebook support_triage.ipynb   # the full agent, demo and evaluation
```

The order database, the tracking file and the FAQ index are rebuilt on each run. No API key is needed.

## Repository

| Path | Content |
|---|---|
| [`support_triage.ipynb`](support_triage.ipynb) | the agent: data, tools, agents, graph, demo, evaluation (comments in French) |
| [`app.py`](app.py) | Streamlit interface, which loads the agent from the notebook |
| [`build_faq.py`](build_faq.py) | generates the FAQ, the return rules and the retrieval test set |
| [`ingest_and_eval.py`](ingest_and_eval.py) | standalone retrieval evaluation |
| [`support_triage/eval/`](support_triage/eval) | results of the final run |
| [`docs/`](docs) | full report, slides (French; their 93% triage figure comes from an earlier run), BPMN diagram |

## Data

ShopNova does not exist: its orders, customers and FAQ are synthetic. Triage is evaluated on a sample of the [Bitext customer support dataset](https://huggingface.co/datasets/bitext/Bitext-customer-support-llm-chatbot-training-dataset), © Bitext Innovations, licensed under CDLA-Sharing-1.0. The sampled tickets appear in `support_triage/eval/triage_results.csv` under that licence.
