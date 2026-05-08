# =============================================================================
# app.py — Nyaya Setu  |  Redesigned UI
# Run with:  streamlit run app.py
# =============================================================================

import streamlit as st
import os, json, tempfile
from rag_pipeline import (
    load_document, chunk_documents, embed_and_store,
    retrieve, clear_collection, collection_count, get_full_text
)
from llm_engine import query_llm, summarize_doc, draft_clause

st.set_page_config(
    page_title="Nyaya Setu",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Fonts + CSS ───────────────────────────────────────────────────────────────
st.markdown('<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@400;600;700&family=DM+Sans:wght@300;400;500;600&display=swap" rel="stylesheet">', unsafe_allow_html=True)
st.markdown("""
<style>
:root {
  --bg:        #09090b;
  --bg2:       #111114;
  --bg3:       #18181c;
  --border:    #27272a;
  --border2:   #3f3f46;
  --gold:      #c9a84c;
  --gold2:     #e8c97a;
  --green:     #16a34a;
  --green-dim: #14532d;
  --text:      #fafafa;
  --text2:     #a1a1aa;
  --text3:     #52525b;
  --purple:    #7c3aed;
  --purple-dim:#2e1065;
  --red-dim:   #450a0a;
  --red-text:  #fca5a5;
}
*, *::before, *::after { box-sizing: border-box; }

/* ── Base ── */
.stApp { background: var(--bg) !important; font-family: 'DM Sans', sans-serif; color: var(--text); }
/* Hide Streamlit chrome completely */
.stApp > header { display: none !important; }
header[data-testid="stHeader"] { display: none !important; }
#MainMenu, footer { display: none !important; }
.stDeployButton { display: none !important; }
[data-testid="stToolbar"] { display: none !important; }
.stAppViewBlockContainer { padding-top: 1.5rem !important; }
div[data-testid="stDecoration"] { display: none !important; }

/* ── Sidebar ── */
[data-testid="stSidebar"] {
  background: var(--bg2) !important;
  border-right: 1px solid var(--border) !important;
}
[data-testid="stSidebar"] * { color: var(--text2) !important; }
[data-testid="stSidebar"] h3 { color: var(--gold) !important; font-family: 'Cormorant Garamond', serif !important; font-size: 20px !important; }

/* ── Buttons ── */
.stButton > button {
  background: transparent !important;
  color: var(--gold) !important;
  border: 1px solid var(--gold) !important;
  border-radius: 4px !important;
  font-family: 'DM Sans', sans-serif !important;
  font-size: 13px !important;
  font-weight: 500 !important;
  padding: 8px 18px !important;
  transition: all 0.2s ease !important;
  letter-spacing: 0.03em !important;
}
.stButton > button:hover {
  background: var(--gold) !important;
  color: var(--bg) !important;
}

/* ── Inputs ── */
.stTextInput input, .stTextArea textarea {
  background: var(--bg3) !important;
  color: var(--text) !important;
  border: 1px solid var(--border2) !important;
  border-radius: 6px !important;
  font-family: 'DM Sans', sans-serif !important;
  font-size: 14px !important;
}
.stTextInput input:focus, .stTextArea textarea:focus {
  border-color: var(--gold) !important;
  box-shadow: 0 0 0 2px rgba(201,168,76,0.12) !important;
}
.stTextInput label, .stTextArea label, .stSelectbox label {
  color: var(--text2) !important;
  font-size: 12px !important;
  font-weight: 500 !important;
  letter-spacing: 0.06em !important;
  text-transform: uppercase !important;
}

/* ── Selectbox ── */
.stSelectbox > div > div {
  background: var(--bg3) !important;
  border: 1px solid var(--border2) !important;
  color: var(--text) !important;
  border-radius: 6px !important;
}

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {
  background: transparent !important;
  border-bottom: 1px solid var(--border) !important;
  gap: 0 !important;
}
.stTabs [data-baseweb="tab"] {
  background: transparent !important;
  color: var(--text3) !important;
  font-family: 'DM Sans', sans-serif !important;
  font-size: 13px !important;
  font-weight: 500 !important;
  padding: 10px 20px !important;
  border-bottom: 2px solid transparent !important;
  letter-spacing: 0.02em !important;
}
.stTabs [aria-selected="true"] {
  color: var(--gold) !important;
  border-bottom-color: var(--gold) !important;
}

/* ── File uploader ── */
[data-testid="stFileUploader"] {
  background: var(--bg3) !important;
  border: 1px dashed var(--border2) !important;
  border-radius: 8px !important;
}

/* ── Spinner ── */
.stSpinner > div { border-top-color: var(--gold) !important; }

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 4px; }
::-webkit-scrollbar-track { background: var(--bg); }
::-webkit-scrollbar-thumb { background: var(--border2); border-radius: 2px; }

/* ── Custom components ── */
.ns-page-title {
  font-family: 'Cormorant Garamond', serif;
  font-size: 28px;
  font-weight: 600;
  color: var(--text);
  letter-spacing: -0.01em;
  margin: 0 0 4px 0;
}
.ns-page-sub {
  font-size: 13px;
  color: var(--text3);
  margin-bottom: 24px;
  letter-spacing: 0.01em;
}
.ns-divider {
  height: 1px;
  background: var(--border);
  margin: 20px 0;
}
.ns-badge {
  display: inline-block;
  padding: 2px 10px;
  border-radius: 20px;
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.06em;
  text-transform: uppercase;
}
.ns-badge-gold  { background: rgba(201,168,76,0.12); color: var(--gold2); border: 1px solid rgba(201,168,76,0.25); }
.ns-badge-green { background: rgba(22,163,74,0.1); color: #4ade80; border: 1px solid rgba(22,163,74,0.2); }

/* Chat bubbles */
.ns-msg-user {
  background: var(--bg3);
  border: 1px solid var(--border);
  border-left: 3px solid var(--gold);
  border-radius: 0 8px 8px 0;
  padding: 12px 16px;
  margin: 10px 0;
  font-size: 14px;
  line-height: 1.6;
}
.ns-msg-ai {
  background: #0f0f13;
  border: 1px solid var(--border);
  border-left: 3px solid var(--purple);
  border-radius: 0 8px 8px 0;
  padding: 12px 16px;
  margin: 10px 0;
  font-size: 14px;
  line-height: 1.7;
  color: #e4e4e7;
}
.ns-msg-label {
  font-size: 10px;
  font-weight: 600;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  margin-bottom: 6px;
}
.ns-msg-label-user { color: var(--gold); }
.ns-msg-label-ai   { color: #a78bfa; }

.ns-citation {
  margin-top: 8px;
  padding: 6px 12px;
  background: rgba(201,168,76,0.06);
  border: 1px solid rgba(201,168,76,0.15);
  border-radius: 4px;
  font-size: 11px;
  color: var(--gold);
}

/* Helpline card */
.ns-helpline {
  background: var(--bg3);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 14px 18px;
  margin: 8px 0;
  transition: border-color 0.2s;
}
.ns-helpline:hover { border-color: var(--border2); }
.ns-helpline-name { font-size: 13px; font-weight: 600; color: var(--text); margin-bottom: 2px; }
.ns-helpline-num  { font-family: 'Cormorant Garamond', serif; font-size: 26px; font-weight: 700; color: var(--gold2); letter-spacing: 0.02em; }
.ns-helpline-desc { font-size: 12px; color: var(--text2); margin-top: 3px; }
.ns-helpline-time { font-size: 11px; color: var(--text3); margin-top: 2px; }

.ns-disclaimer {
  background: var(--red-dim);
  border: 1px solid rgba(239,68,68,0.2);
  border-radius: 6px;
  padding: 10px 14px;
  font-size: 12px;
  color: var(--red-text);
  margin-top: 16px;
  line-height: 1.5;
}

/* Landing cards */
.ns-card-vakeel {
  background: linear-gradient(135deg, #0c1a10 0%, #0a1208 100%);
  border: 1px solid rgba(22,163,74,0.25);
  border-radius: 12px;
  padding: 28px;
  height: 100%;
  transition: border-color 0.3s, transform 0.2s;
  cursor: pointer;
}
.ns-card-vakeel:hover { border-color: rgba(22,163,74,0.5); }
.ns-card-nagarik {
  background: linear-gradient(135deg, #0d0c1a 0%, #0a0910 100%);
  border: 1px solid rgba(124,58,237,0.25);
  border-radius: 12px;
  padding: 28px;
  height: 100%;
  transition: border-color 0.3s;
}
.ns-card-nagarik:hover { border-color: rgba(124,58,237,0.5); }

.ns-info-box {
  background: rgba(124,58,237,0.06);
  border: 1px solid rgba(124,58,237,0.18);
  border-radius: 8px;
  padding: 12px 16px;
  font-size: 13px;
  color: #c4b5fd;
  margin-bottom: 16px;
  line-height: 1.6;
}
.ns-success-box {
  background: rgba(22,163,74,0.07);
  border: 1px solid rgba(22,163,74,0.2);
  border-radius: 6px;
  padding: 10px 14px;
  font-size: 13px;
  color: #86efac;
}
.ns-warn-box {
  background: rgba(234,179,8,0.06);
  border: 1px solid rgba(234,179,8,0.2);
  border-radius: 6px;
  padding: 10px 14px;
  font-size: 13px;
  color: #fde047;
}
</style>
""", unsafe_allow_html=True)

# ── Helplines ─────────────────────────────────────────────────────────────────
@st.cache_data
def load_helplines():
    try:
        with open("helplines.json", "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return {}

HELPLINES = load_helplines()

# ── Session state ─────────────────────────────────────────────────────────────
for k, v in {
    "portal": None,
    "vakeel_chat": [],
    "nagarik_chat": [],
    "vakeel_docs_loaded": False,
    "uploaded_filenames": [],
    "temp_files": {}
}.items():
    if k not in st.session_state:
        st.session_state[k] = v


# =============================================================================
# LANDING
# =============================================================================
def show_landing():
    st.markdown("<br>", unsafe_allow_html=True)

    # Header
    st.markdown("""
    <div style="text-align:center; padding: 32px 0 8px;">
      <div style="font-size:13px; font-weight:600; letter-spacing:.2em; color:#c9a84c;
                  text-transform:uppercase; font-family:'DM Sans',sans-serif; margin-bottom:10px;">
        न्याय सेतु
      </div>
      <div style="font-family:'Cormorant Garamond',serif; font-size:52px; font-weight:700;
                  color:#fafafa; line-height:1; margin-bottom:12px; letter-spacing:-0.02em;">
        Nyaya Setu
      </div>
      <div style="font-size:14px; color:#71717a; letter-spacing:0.04em; margin-bottom:6px;">
        Private · Offline · Indian Law
      </div>
      <div style="display:flex; justify-content:center; gap:10px; margin-top:16px;">
        <span style="background:rgba(201,168,76,0.1); border:1px solid rgba(201,168,76,0.2);
                     padding:3px 12px; border-radius:20px; font-size:11px; color:#c9a84c;
                     font-weight:600; letter-spacing:0.06em;">ZERO INTERNET</span>
        <span style="background:rgba(201,168,76,0.1); border:1px solid rgba(201,168,76,0.2);
                     padding:3px 12px; border-radius:20px; font-size:11px; color:#c9a84c;
                     font-weight:600; letter-spacing:0.06em;">ZERO DATA LEAK</span>
        <span style="background:rgba(201,168,76,0.1); border:1px solid rgba(201,168,76,0.2);
                     padding:3px 12px; border-radius:20px; font-size:11px; color:#c9a84c;
                     font-weight:600; letter-spacing:0.06em;">LOCAL AI</span>
      </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br><br>", unsafe_allow_html=True)

    col1, gap, col2 = st.columns([5, 0.4, 5])

    with col1:
        st.markdown("""
        <div class="ns-card-vakeel">
          <div style="font-size:11px; font-weight:600; letter-spacing:.12em; color:#4ade80;
                      text-transform:uppercase; margin-bottom:14px;">For Legal Professionals</div>
          <div style="font-family:'Cormorant Garamond',serif; font-size:30px; font-weight:700;
                      color:#fafafa; margin-bottom:10px;">⚖️ Vakeel Portal</div>
          <div style="font-size:13px; color:#71717a; margin-bottom:20px; line-height:1.7;">
            For advocates, law firms &amp; legal teams managing case documents.
          </div>
          <div style="font-size:12px; color:#4ade80; line-height:2.2;">
            ✦ Upload case files — PDF, DOCX, TXT<br>
            ✦ Ask questions across all documents<br>
            ✦ Summarize long contracts instantly<br>
            ✦ Answers with document &amp; page citation<br>
            ✦ Draft NDA, employment &amp; indemnity clauses
          </div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
        if st.button("Enter Vakeel Portal →", key="btn_vakeel", use_container_width=True):
            st.session_state.portal = "vakeel"; st.rerun()

    with col2:
        st.markdown("""
        <div class="ns-card-nagarik">
          <div style="font-size:11px; font-weight:600; letter-spacing:.12em; color:#a78bfa;
                      text-transform:uppercase; margin-bottom:14px;">For Every Indian Citizen</div>
          <div style="font-family:'Cormorant Garamond',serif; font-size:30px; font-weight:700;
                      color:#fafafa; margin-bottom:10px;">🏛️ Nagarik Portal</div>
          <div style="font-size:13px; color:#71717a; margin-bottom:20px; line-height:1.7;">
            Know your rights before spending on lawyers. Free guidance in plain language.
          </div>
          <div style="font-size:12px; color:#a78bfa; line-height:2.2;">
            ✦ Describe your problem in plain Hindi or English<br>
            ✦ Get the exact Indian law section number<br>
            ✦ Step-by-step: how to file your case<br>
            ✦ Which court or government office to visit<br>
            ✦ Relevant emergency helpline numbers
          </div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
        if st.button("Enter Nagarik Portal →", key="btn_nagarik", use_container_width=True):
            st.session_state.portal = "nagarik"; st.rerun()

    st.markdown("<br><br>", unsafe_allow_html=True)
    st.markdown("""
    <div style="text-align:center; font-size:11px; color:#3f3f46; letter-spacing:0.04em;">
      Runs 100% on your machine · No data leaves this device · Not a substitute for a registered advocate
    </div>
    """, unsafe_allow_html=True)


# =============================================================================
# VAKEEL PORTAL
# =============================================================================
def show_vakeel():
    with st.sidebar:
        st.markdown("### ⚖️ Vakeel Portal")
        st.markdown("<div class='ns-divider'></div>", unsafe_allow_html=True)

        if st.button("← Back to Home", key="vakeel_back"):
            st.session_state.portal = None; st.rerun()

        st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
        st.markdown("<div style='font-size:11px; font-weight:600; letter-spacing:.08em; text-transform:uppercase; color:#52525b; margin-bottom:8px;'>Upload Documents</div>", unsafe_allow_html=True)

        uploaded_files = st.file_uploader(
            "PDF, DOCX or TXT",
            type=["pdf", "docx", "txt"],
            accept_multiple_files=True,
            key="vakeel_uploader"
        )

        if uploaded_files:
            new_files = [f.name for f in uploaded_files if f.name not in st.session_state.uploaded_filenames]
            if new_files:
                with st.spinner(f"Indexing {len(new_files)} file(s)..."):
                    for uf in uploaded_files:
                        if uf.name in st.session_state.uploaded_filenames: continue
                        suffix = os.path.splitext(uf.name)[1]
                        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
                        tmp.write(uf.read()); tmp.close()
                        st.session_state.temp_files[uf.name] = tmp.name
                        docs   = load_document(tmp.name)
                        chunks = chunk_documents(docs)
                        for c in chunks: c["source"] = uf.name
                        embed_and_store(chunks, "case_files")
                        st.session_state.uploaded_filenames.append(uf.name)
                        st.session_state.vakeel_docs_loaded = True
                st.markdown(f"<div class='ns-success-box'>✓ {len(new_files)} file(s) indexed</div>", unsafe_allow_html=True)

        count = collection_count("case_files")
        if count > 0:
            st.markdown(f"<div style='font-size:12px; color:#52525b; margin-top:12px;'>{count} chunks · {len(st.session_state.uploaded_filenames)} file(s)</div>", unsafe_allow_html=True)
            for fn in st.session_state.uploaded_filenames:
                st.markdown(f"<div style='font-size:12px; color:#a1a1aa; padding:2px 0;'>📄 {fn}</div>", unsafe_allow_html=True)

        st.markdown("<div class='ns-divider'></div>", unsafe_allow_html=True)
        col_a, col_b = st.columns(2)
        with col_a:
            if st.button("🗑 Clear Docs", key="clear_docs"):
                clear_collection("case_files")
                st.session_state.vakeel_docs_loaded = False
                st.session_state.uploaded_filenames = []
                st.session_state.vakeel_chat = []
                for p in st.session_state.temp_files.values():
                    try: os.unlink(p)
                    except: pass
                st.session_state.temp_files = {}
                st.rerun()
        with col_b:
            if st.button("↺ Clear Chat", key="clear_vakeel_chat"):
                st.session_state.vakeel_chat = []; st.rerun()

    # ── Main ──
    st.markdown("<div class='ns-page-title'>⚖️ Vakeel Portal</div>", unsafe_allow_html=True)
    st.markdown("<div class='ns-page-sub'>Law firm document intelligence — private &amp; offline</div>", unsafe_allow_html=True)

    tab_qa, tab_summary, tab_clause = st.tabs(["💬 Case Q&A", "📋 Summarize", "📝 Draft Clause"])

    # Q&A tab
    with tab_qa:
        if not st.session_state.vakeel_docs_loaded:
            st.markdown("<div class='ns-warn-box'>📂 Upload case documents using the sidebar to begin.</div>", unsafe_allow_html=True)
        else:
            for msg in st.session_state.vakeel_chat:
                if msg["role"] == "user":
                    st.markdown(f"<div class='ns-msg-user'><div class='ns-msg-label ns-msg-label-user'>You</div>{msg['content']}</div>", unsafe_allow_html=True)
                else:
                    st.markdown(f"<div class='ns-msg-ai'><div class='ns-msg-label ns-msg-label-ai'>Assistant</div>{msg['content']}</div>", unsafe_allow_html=True)
                    if msg.get("citations"):
                        cites = "  ·  ".join([f"📄 {c['source']} p.{c['page']}" for c in msg["citations"]])
                        st.markdown(f"<div class='ns-citation'>{cites}</div>", unsafe_allow_html=True)

            st.markdown("<div class='ns-divider'></div>", unsafe_allow_html=True)
            question = st.text_input("Ask a question:", placeholder="e.g. What are the payment terms in the agreement?", key="vakeel_question")
            if st.button("Ask →", key="vakeel_ask") and question.strip():
                with st.spinner("Searching & generating answer..."):
                    chunks = retrieve(question, "case_files", k=2)
                    if not chunks:
                        answer, citations = "No relevant information found in the uploaded documents.", []
                    else:
                        context  = "\n\n---\n\n".join([c["text"] for c in chunks])
                        answer   = query_llm(question, context, portal="vakeel")
                        citations = [{"source": c["source"], "page": c["page"]} for c in chunks]
                st.session_state.vakeel_chat.append({"role": "user", "content": question})
                st.session_state.vakeel_chat.append({"role": "assistant", "content": answer, "citations": citations})
                st.rerun()

    # Summarize tab
    with tab_summary:
        if not st.session_state.uploaded_filenames:
            st.markdown("<div class='ns-warn-box'>📂 Upload documents first using the sidebar.</div>", unsafe_allow_html=True)
        else:
            selected_doc = st.selectbox("Select document:", st.session_state.uploaded_filenames, key="summary_select")
            if st.button("📋 Summarize", key="do_summary"):
                if selected_doc in st.session_state.temp_files:
                    with st.spinner("Summarizing... (20-40 seconds)"):
                        full_text = get_full_text(st.session_state.temp_files[selected_doc])
                        summary   = summarize_doc(full_text, portal="vakeel")
                    st.markdown(f"<div class='ns-msg-ai'><div class='ns-msg-label ns-msg-label-ai'>Summary</div>{summary}</div>", unsafe_allow_html=True)

    # Clause tab
    with tab_clause:
        clause_type = st.selectbox("Clause type:", ["nda", "employment", "non_compete", "indemnity"],
            format_func=lambda x: {"nda":"NDA","employment":"Employment Contract","non_compete":"Non-Compete","indemnity":"Indemnification"}[x],
            key="clause_type")
        col_a, col_b = st.columns(2)
        details = {}
        with col_a:
            details["party_a"]      = st.text_input("Party A:", key="party_a", placeholder="ABC Technologies Pvt Ltd")
            details["party_b"]      = st.text_input("Party B:", key="party_b", placeholder="Rajesh Kumar")
            details["jurisdiction"] = st.text_input("Jurisdiction:", key="jurisdiction", placeholder="Mumbai")
        with col_b:
            details["duration"] = st.text_input("Duration:", key="duration", placeholder="2 years")
            if clause_type == "nda":
                details["purpose"] = st.text_input("Purpose:", key="purpose", placeholder="Business partnership discussions")
            elif clause_type == "employment":
                details["designation"]   = st.text_input("Designation:", key="designation", placeholder="Senior Engineer")
                details["salary"]        = st.text_input("Monthly salary (₹):", key="salary", placeholder="50000")
                details["notice_period"] = st.text_input("Notice period:", key="notice_period", placeholder="30 days")
                details["location"]      = st.text_input("Location:", key="location", placeholder="Bangalore")
            elif clause_type == "non_compete":
                details["geography"] = st.text_input("Geography:", key="geography", placeholder="India")
                details["industry"]  = st.text_input("Industry:", key="industry", placeholder="Software")
            elif clause_type == "indemnity":
                details["contract_type"] = st.text_input("Contract type:", key="contract_type", placeholder="Service Agreement")
                details["liability_cap"] = st.text_input("Liability cap (₹):", key="liability_cap", placeholder="500000")

        if st.button("📝 Draft Clause", key="do_draft"):
            if not details.get("party_a") or not details.get("party_b"):
                st.markdown("<div class='ns-warn-box'>⚠ Please fill in Party A and Party B.</div>", unsafe_allow_html=True)
            else:
                with st.spinner("Drafting... (10-20 seconds)"):
                    drafted = draft_clause(clause_type, details)
                st.markdown(f"<div class='ns-msg-ai'><div class='ns-msg-label ns-msg-label-ai'>Drafted Clause</div>{drafted}</div>", unsafe_allow_html=True)
                st.download_button("⬇ Download .txt", drafted, file_name=f"{clause_type}_clause.txt", mime="text/plain")


# =============================================================================
# NAGARIK PORTAL
# =============================================================================
def show_nagarik():
    with st.sidebar:
        st.markdown("### 🏛️ Nagarik Portal")
        st.markdown("<div class='ns-divider'></div>", unsafe_allow_html=True)

        if st.button("← Back to Home", key="nagarik_back"):
            st.session_state.portal = None; st.rerun()

        law_count = collection_count("indian_laws")
        if law_count > 0:
            st.markdown(f"<div class='ns-success-box'>✓ {law_count} law sections loaded</div>", unsafe_allow_html=True)
            st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
            for act in ["Indian Penal Code 1860","CrPC 1973","RTI Act 2005",
                        "Payment of Wages 1936","Consumer Protection 2019",
                        "Domestic Violence Act 2005","POCSO Act 2012","Land Acquisition Act 2013"]:
                st.markdown(f"<div style='font-size:12px; color:#52525b; padding:2px 0;'>● {act}</div>", unsafe_allow_html=True)
        else:
            st.markdown("<div class='ns-warn-box'>⚠ Law database not loaded.<br>Run: python ingest_laws.py</div>", unsafe_allow_html=True)

        st.markdown("<div class='ns-divider'></div>", unsafe_allow_html=True)
        if st.button("↺ Clear Chat", key="clear_nagarik_chat"):
            st.session_state.nagarik_chat = []; st.rerun()

    # ── Main ──
    st.markdown("<div class='ns-page-title'>🏛️ Nagarik Portal</div>", unsafe_allow_html=True)
    st.markdown("<div class='ns-page-sub'>Indian legal awareness — know your rights, free &amp; offline</div>", unsafe_allow_html=True)

    tab_help, tab_rights, tab_helplines = st.tabs(["💬 Describe Your Problem", "📖 Browse Rights", "📞 Helplines"])

    with tab_help:
        law_count = collection_count("indian_laws")
        if law_count == 0:
            st.markdown("<div class='ns-warn-box'>⚠ Indian law database not loaded. Run <code>python ingest_laws.py</code> first.</div>", unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class='ns-info-box'>
              💡 Describe your problem in plain language — Hindi or English. Be specific.<br>
              <i>Example: "My employer has not paid my salary for 2 months. What can I do?"</i>
            </div>
            """, unsafe_allow_html=True)

            for msg in st.session_state.nagarik_chat:
                if msg["role"] == "user":
                    st.markdown(f"<div class='ns-msg-user'><div class='ns-msg-label ns-msg-label-user'>You</div>{msg['content']}</div>", unsafe_allow_html=True)
                else:
                    st.markdown(f"<div class='ns-msg-ai'><div class='ns-msg-label ns-msg-label-ai'>Legal Guidance</div>{msg['content']}</div>", unsafe_allow_html=True)
                    if msg.get("citations"):
                        cites = "  ·  ".join([f"📖 {c['source']}" for c in msg["citations"]])
                        st.markdown(f"<div class='ns-citation'>{cites}</div>", unsafe_allow_html=True)

            st.markdown("<div class='ns-divider'></div>", unsafe_allow_html=True)
            problem = st.text_area("Describe your problem:", placeholder="My landlord changed the locks on my rented house...", height=90, key="nagarik_problem")

            if st.button("Get Guidance →", key="nagarik_ask") and problem.strip():
                with st.spinner("Searching Indian law database..."):
                    chunks = retrieve(problem, "indian_laws", k=2)
                    if not chunks:
                        answer    = "Could not find specific sections. Contact NALSA at 15100 for free legal aid."
                        citations = []
                    else:
                        context   = "\n\n---\n\n".join([c["text"] for c in chunks])
                        answer    = query_llm(problem, context, portal="nagarik")
                        citations = [{"source": c["source"]} for c in chunks]
                st.session_state.nagarik_chat.append({"role": "user",      "content": problem})
                st.session_state.nagarik_chat.append({"role": "assistant", "content": answer, "citations": citations})
                st.rerun()

            st.markdown("""
            <div class='ns-disclaimer'>
              ⚠ <b>Important:</b> This is for legal awareness only. Always consult a registered advocate before taking legal action.
              For free legal aid: <b>NALSA — 15100</b>
            </div>
            """, unsafe_allow_html=True)

    with tab_rights:
        topics = {
            "Workplace & Salary Rights":  "What are my rights if my employer does not pay salary or exploits me?",
            "Consumer & Product Rights":  "What are my rights if I bought a defective product or was cheated?",
            "Women's Safety & Violence":  "What laws protect women from domestic violence and harassment in India?",
            "Land & Property Rights":     "What are my rights if my land is being illegally acquired or encroached?",
            "RTI — Right to Information": "How do I use the RTI Act to get information from a government office?",
            "Child Protection Rights":    "What laws protect children from abuse and exploitation in India?",
            "Tenant & Rental Rights":     "What are my rights as a tenant if my landlord is harassing me?",
            "Police & FIR Rights":        "What are my rights when dealing with police and filing an FIR?",
        }
        selected_topic = st.selectbox("Choose a topic:", list(topics.keys()), key="rights_topic")
        if st.button("📖 Show My Rights", key="show_rights"):
            if collection_count("indian_laws") == 0:
                st.markdown("<div class='ns-warn-box'>Run python ingest_laws.py first.</div>", unsafe_allow_html=True)
            else:
                with st.spinner("Loading..."):
                    chunks  = retrieve(topics[selected_topic], "indian_laws", k=2)
                    context = "\n\n---\n\n".join([c["text"] for c in chunks]) if chunks else ""
                    answer  = query_llm(topics[selected_topic], context, portal="nagarik") if chunks else "Run ingest_laws.py first."
                st.markdown(f"<div class='ns-msg-ai'><div class='ns-msg-label ns-msg-label-ai'>{selected_topic}</div>{answer}</div>", unsafe_allow_html=True)
                st.markdown("<div class='ns-disclaimer'>⚠ For free legal aid: NALSA — 15100</div>", unsafe_allow_html=True)

    with tab_helplines:
        st.markdown("<div style='font-size:13px; color:#71717a; margin-bottom:16px;'>Indian legal &amp; emergency helplines</div>", unsafe_allow_html=True)
        col1, col2 = st.columns(2)
        items = list(HELPLINES.items())
        for i, (_, info) in enumerate(items):
            col = col1 if i % 2 == 0 else col2
            with col:
                st.markdown(f"""
                <div class='ns-helpline'>
                  <div class='ns-helpline-name'>{info['name']}</div>
                  <div class='ns-helpline-num'>{info['number']}</div>
                  <div class='ns-helpline-desc'>{info['description']}</div>
                  <div class='ns-helpline-time'>🕐 {info['available']}</div>
                </div>
                """, unsafe_allow_html=True)
        st.markdown("""
        <div class='ns-disclaimer' style='margin-top:20px;'>
          ⚠ Verify current helpline numbers at your state's official government website.
        </div>
        """, unsafe_allow_html=True)


# =============================================================================
# ROUTER
# =============================================================================
def main():
    p = st.session_state.portal
    if p is None:       show_landing()
    elif p == "vakeel": show_vakeel()
    elif p == "nagarik": show_nagarik()

if __name__ == "__main__":
    main()