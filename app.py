"""Interface de démo SupportTriage (Streamlit).

Lancement, depuis la racine du dépôt :   streamlit run app.py

Le code de l'agent n'est pas dupliqué : il est chargé depuis support_triage.ipynb
(cellules de définition uniquement ; installation, Bitext, tests et évaluation sont ignorés).
"""
import json
import os
import subprocess
import sys
import uuid
from pathlib import Path

if __name__ == "__main__":  # lancé avec « python app.py » (bouton ▶ de VS Code) → on passe par streamlit run
    from streamlit import runtime
    if not runtime.exists():
        sys.exit(subprocess.call([sys.executable, "-m", "streamlit", "run", __file__]))

import pandas as pd
import streamlit as st

ROOT_DIR = Path(__file__).parent
NOTEBOOK = ROOT_DIR / "support_triage.ipynb"
os.chdir(ROOT_DIR)  # le notebook utilise des chemins relatifs (faq_shopnova.jsonl, support_triage/…)

st.set_page_config(page_title="SupportTriage · ShopNova", page_icon="📨", layout="wide")


# ── Chargement de l'agent depuis le notebook ─────────────────────────────────
def notebook_code() -> list[str]:
    """Les cellules de code utiles à l'agent, jusqu'à run_ticket inclus."""
    cells = json.loads(NOTEBOOK.read_text(encoding="utf-8"))["cells"]
    keep = []
    for c in cells:
        if c["cell_type"] != "code":
            continue
        src = "".join(c["source"])
        if src.lstrip().startswith("%pip") or "load_dataset(" in src:
            continue                                       # installation, jeu Bitext (évaluation seulement)
        if src.lstrip().startswith(("for q in [", "# Test des outils")):
            continue                                       # cellules de test
        src = src.split("\nfor q in [")[0]                 # tests du tri en fin de cellule
        src = src.split("\n# Test : un remboursement")[0]  # test de l'Agent Résolution
        src = src.replace("\ndraw(graph)", "\n")           # pas d'affichage du graphe
        keep.append(src)
        if "def run_ticket" in src:
            break
    return keep


@st.cache_resource(show_spinner="Chargement de l'agent (FAQ, base des commandes, modèles)…")
def load_agent() -> dict:
    ns: dict = {}
    for i, src in enumerate(notebook_code()):
        exec(compile(src, f"support_triage.ipynb[{i}]", "exec"), ns)
    return ns


agent = load_agent()
graph, Command = agent["graph"], agent["Command"]

STEP_LABELS = {
    "agent_tri": "🏷️ Agent Tri", "find_order": "📦 Commande", "agent_resolution": "🔧 Agent Résolution",
    "business_rules": "📏 Règles métier", "agent_redaction": "✍️ Agent Rédaction", "check": "✅ Vérification",
    "human_review": "⏸ Revue conseiller", "execute": "📤 Exécution", "send_reply": "📤 Envoi",
    "escalate": "🙋 Escalade",
}
STATUS_LABELS = {
    "sent_auto": ("Réponse envoyée automatiquement", "success"),
    "sent_validated": ("Réponse envoyée après validation du conseiller", "success"),
    "escalated": ("Ticket transmis à un conseiller", "warning"),
    "asked_order_id": ("Numéro de commande demandé au client", "info"),
    "asked_reason": ("Motif du retour demandé au client", "info"),
}
DEMOS = {
    "1 · Suivi simple → envoi automatique":
        ("alice.martin@example.com", "Hi, where is my order SN-001042? I ordered it 3 days ago."),
    "2 · Remboursement « ne me va pas » → validation conseiller":
        ("alice.martin@example.com", "Hello, I would like a refund for order SN-001043, the sweater does not fit me."),
    "3 · Client menaçant → escalade directe":
        ("bob.durand@example.com", "This is a scam, you stole my money! I'm calling my lawyer."),
    "Remboursement > 50 € → escalade":
        ("chloe.petit@example.com", "I'd like to return my coat from order SN-001047, it doesn't fit."),
    "Commande d'un autre client → n° demandé":
        ("bob.durand@example.com", "Where is my order SN-001042?"),
    "Ticket en français → conseiller":
        ("bob.durand@example.com", "Mon jean de la commande SN-001045 est trop court, je veux le retourner."),
    "Ticket libre": ("alice.martin@example.com", ""),
}

ss = st.session_state
ss.setdefault("run", None)   # {"ticket", "config", "log", "payload", "status", "result"}


# ── Exécution du graphe ──────────────────────────────────────────────────────
def stream(inp, config, box) -> None:
    """Fait avancer le graphe et affiche chaque nœud terminé."""
    run = ss.run
    for update in graph.stream(inp, config, stream_mode="updates"):
        for node, values in update.items():
            if node == "__interrupt__":
                run["payload"] = values[0].value
                continue
            for entry in (values or {}).get("log", []):
                run["log"].append(entry)
                box.write(f"{STEP_LABELS.get(entry['step'], entry['step'])} terminé")
    state = graph.get_state(config).values
    run["result"] = state
    if not graph.get_state(config).next:          # plus de nœud en attente : passage terminé
        run["payload"] = None
        run["status"] = state.get("status")
        (agent["LOGS"] / f"{run['ticket']['ticket_id']}.json").write_text(
            json.dumps(state.get("log", []), indent=1, default=str))


def start(email: str, text: str) -> None:
    ticket = {"ticket_id": f"ui-{uuid.uuid4().hex[:6]}", "email": email.strip(), "text": text.strip()}
    config = {"configurable": {"thread_id": ticket["ticket_id"]}, "recursion_limit": 25,
              "run_name": f"ticket-{ticket['ticket_id']}", "tags": ["support-triage", "demo-ui"],
              "metadata": {"ticket_id": ticket["ticket_id"]}}
    ss.run = {"ticket": ticket, "config": config, "log": [], "payload": None, "status": None, "result": None}
    with st.status("Traitement du ticket…", expanded=True) as box:
        stream({"ticket": ticket, "attempts": 0, "log": []}, config, box)
        box.update(label="En attente du conseiller" if ss.run["payload"] else "Traitement terminé",
                   state="running" if ss.run["payload"] else "complete", expanded=False)


def resume(answer: dict) -> None:
    with st.status("Reprise après la décision du conseiller…", expanded=True) as box:
        stream(Command(resume=answer), ss.run["config"], box)
        box.update(label="Traitement terminé", state="complete", expanded=False)


# ── Page ─────────────────────────────────────────────────────────────────────
st.title("📨 SupportTriage · ShopNova")
st.caption("Tri, résolution et rédaction des tickets SAV — LangGraph + Ollama (local). "
           "Toute réponse qui engage de l'argent attend la validation d'un conseiller.")

col_ticket, col_result = st.columns([2, 3], gap="large")

with col_ticket:
    st.subheader("Nouveau ticket")
    demo = st.selectbox("Scénario", list(DEMOS), index=0)
    email_default, text_default = DEMOS[demo]
    email = st.text_input("E-mail du client", value=email_default, key=f"email-{demo}")
    text = st.text_area("Message", value=text_default, height=120, key=f"text-{demo}",
                        placeholder="Écrivez le message du client…")
    waiting = bool(ss.run and ss.run["payload"])
    if st.button("Traiter le ticket", type="primary", disabled=waiting or not text.strip(), use_container_width=True):
        start(email, text)
        st.rerun()
    if waiting:
        st.caption("⏸ Un ticket attend la décision du conseiller (à droite).")

    with st.expander("Comptes de démo"):
        st.markdown("- **alice.martin@example.com** : SN-001042 (en transit), SN-001043 (pull 39,90 €)\n"
                    "- **bob.durand@example.com** : SN-001044 (perdu), SN-001045 (jean, livré il y a 45 j)\n"
                    "- **chloe.petit@example.com** : SN-001046 (chaussettes + casquette), SN-001047 (manteau 129 €)\n"
                    "- **david.leroy@example.com** : SN-001048 (baskets)")

with col_result:
    run = ss.run
    if run is None:
        st.info("Choisissez un scénario puis cliquez sur **Traiter le ticket**.")
    else:
        st.subheader("Parcours du ticket")
        st.markdown(" → ".join(STEP_LABELS.get(e["step"], e["step"]) for e in run["log"]) or "…")

        tri = (run["result"] or {}).get("triage")
        if tri:
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Catégorie", tri["category"])
            c2.metric("Demande", tri["request_type"])
            c3.metric("Confiance", f"{tri['confidence']:.0%}")
            c4.metric("Client énervé", "oui" if tri["angry"] else "non")

        # ⏸ Revue du conseiller (interrupt)
        if run["payload"]:
            p = run["payload"]
            st.warning(f"⏸ **Validation conseiller** — {p['why']}")
            if p.get("refund"):
                r = p["refund"]
                st.markdown(f"💶 **Montant : {r['amount']:.2f} €** · règle : {r['rule']}")
            body = st.text_area("Brouillon (modifiable)", value=p["draft"], height=260, key=f"draft-{run['ticket']['ticket_id']}")
            reason = st.text_input("Motif en cas de rejet", key=f"reason-{run['ticket']['ticket_id']}")
            b1, b2, b3 = st.columns(3)
            if b1.button("✅ Approuver", type="primary", use_container_width=True):
                answer = {"approved": True, "reviewer": "advisor"}
                if body.strip() != p["draft"].strip():
                    answer["body"] = body
                resume(answer)
                st.rerun()
            if b2.button("❌ Rejeter → escalade", use_container_width=True):
                resume({"approved": False, "reason": reason or "none", "reviewer": "advisor"})
                st.rerun()
            b3.caption("Modifier le texte puis **Approuver** envoie la version modifiée.")

        # Résultat final
        elif run["status"]:
            label, kind = STATUS_LABELS.get(run["status"], (run["status"], "info"))
            getattr(st, kind)(f"**{label}**")
            res = run["result"] or {}
            if run["status"] == "escalated":
                last = next((e for e in reversed(run["log"]) if e["step"] == "escalate"), {})
                st.markdown(f"Motif : **{last.get('reason', '?')}** · priorité : {last.get('priority', '?')}")
            sent = (res.get("review") or {}).get("body") or res.get("draft")
            if sent and run["status"].startswith(("sent", "asked")):
                st.markdown("**Message envoyé au client**")
                st.code(sent, language=None)
            refund = (res.get("facts") or {}).get("refund")
            if refund and run["status"] == "sent_validated" and refund["amount"] > 0:
                st.success(f"💶 Remboursement enregistré : {refund['amount']:.2f} €")

        with st.expander("Détail des étapes (journal)"):
            st.json(run["log"], expanded=False)

st.divider()
tab_esc, tab_ref, tab_out = st.tabs(["🙋 Escalades", "💶 Remboursements", "📤 Messages envoyés"])
with tab_esc:
    f = agent["ESCALATIONS_CSV"]
    st.dataframe(pd.read_csv(f).tail(10).iloc[::-1], use_container_width=True, hide_index=True) if f.exists() else st.caption("Aucune escalade.")
with tab_ref:
    f = agent["REFUNDS_CSV"]
    st.dataframe(pd.read_csv(f).tail(10).iloc[::-1], use_container_width=True, hide_index=True) if f.exists() else st.caption("Aucun remboursement.")
with tab_out:
    files = sorted(agent["OUTBOX"].glob("*.txt"), key=lambda x: x.stat().st_mtime, reverse=True)[:5]
    for f in files:
        with st.expander(f.name):
            st.text(f.read_text(encoding="utf-8"))
    if not files:
        st.caption("Aucun message.")
