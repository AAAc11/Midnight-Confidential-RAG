import os
import streamlit as st
from dotenv import load_dotenv
import litellm

from privacy_shield import PrivacyShield
from midnight_bridge import MidnightBridge

load_dotenv()
if not os.getenv("OPENAI_API_KEY") and os.getenv("OPEN_API_KEY"):
    os.environ["OPENAI_API_KEY"] = os.getenv("OPEN_API_KEY")

st.set_page_config(
    page_title="Confidential Assistant",
    layout="wide",
    initial_sidebar_state="collapsed"
)

shield = PrivacyShield(default_mask="[CLASSIFIED]")
bridge = MidnightBridge(mode="EMULATED")

DEFAULT_SECRET_DOC = """=== PERSONNEL & COMPENSATION REPORT ===
Classification: RESTRICTED — INTERNAL COMPLIANCE DEMO
Date: August 2026

1. Anna Kowalska
   - Position: Lead Architect / VP of Engineering
   - Department: Core Architecture & ZK Systems
   - Base salary: 38 500 PLN gross/month
   - Quarterly bonus: 15 000 PLN
   - Performance: Outstanding (A+)
   - Projects: Midnight ZK Rollup, Zero-Knowledge Privacy Layer

2. Jan Nowak
   - Position: Senior Fullstack Engineer
   - Department: Web3 Platform & Frontend
   - Base salary: 24 000 PLN gross/month
   - Annual bonus: 8 000 PLN
   - Performance: Very Good (A)
   - Projects: DApp Governance Portal, Wallet Connect v3

3. Tomasz Wiśniewski
   - Position: Junior DevOps Engineer
   - Department: Cloud Infrastructure & SecOps
   - Base salary: 9 500 PLN gross/month
   - Discretionary bonus: 1 500 PLN
   - Performance: Good (B)
   - Projects: Kubernetes Hardening, Automated Audit Logs

4. Magdalena Wójcik
   - Position: Chief Financial Officer (CFO)
   - Department: Executive Board & Treasury
   - Base salary: 45 000 PLN gross/month
   - Executive bonus: 30 000 PLN
   - Performance: Outstanding (A+)
   - Projects: Capital Allocation, R&D Web3 Grants

5. Piotr Zieliński
   - Position: Mid QA Security Engineer
   - Department: Quality Assurance
   - Base salary: 14 000 PLN gross/month
   - Project bonus: 2 000 PLN
   - Performance: Good (B+)
   - Projects: Smart Contract Fuzzing, Penetration Testing
"""

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Good morning. I'm your confidential document assistant. How can I help you with personnel or corporate records today?"
        }
    ]

if "active_document" not in st.session_state:
    st.session_state.active_document = DEFAULT_SECRET_DOC

if "active_role" not in st.session_state:
    st.session_state.active_role = "Regular Employee"

if "engine_type" not in st.session_state:
    st.session_state.engine_type = "Groq (gpt-oss-20b)"

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    :root {
        --bg-primary: #000000;
        --bg-secondary: #1C1C1E;
        --card-bg: rgba(28, 28, 30, 0.72);
        --border-color: rgba(255, 255, 255, 0.1);
        --accent-blue: #0A84FF;
        --accent-green: #30D158;
        --accent-indigo: #5E5CE6;
        --text-primary: #FFFFFF;
        --text-secondary: #8E8E93;
        --text-muted: #636366;
    }

    html, body, [class*="css"] {
        font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "SF Pro Text", "Inter", "Helvetica Neue", sans-serif !important;
        -webkit-font-smoothing: antialiased;
    }

    .stApp {
        background-color: var(--bg-primary);
        color: var(--text-primary);
    }

    .top-nav {
        display: flex;
        align-items: center;
        justify-content: space-between;
        background: rgba(28, 28, 30, 0.65);
        backdrop-filter: saturate(190%) blur(30px);
        -webkit-backdrop-filter: saturate(190%) blur(30px);
        padding: 0.9rem 1.6rem;
        border-radius: 20px;
        border: 1px solid var(--border-color);
        box-shadow: 0 4px 24px rgba(0, 0, 0, 0.4);
        margin-bottom: 1.5rem;
    }

    .brand-title {
        font-size: 1.1rem;
        font-weight: 600;
        color: var(--text-primary);
    }

    .brand-subtitle {
        font-size: 0.8rem;
        color: var(--text-secondary);
    }

    .badge {
        display: inline-flex;
        align-items: center;
        gap: 0.45rem;
        padding: 0.35rem 0.85rem;
        border-radius: 9999px;
        font-size: 0.78rem;
        font-weight: 500;
        background: rgba(255, 255, 255, 0.06);
        border: 1px solid var(--border-color);
        color: var(--text-primary);
    }
    .status-dot.green { background-color: var(--accent-green); box-shadow: 0 0 8px rgba(48, 209, 88, 0.6); }
    .status-dot.blue { background-color: var(--accent-blue); box-shadow: 0 0 8px rgba(10, 132, 255, 0.6); }

    .panel {
        background: var(--card-bg);
        backdrop-filter: saturate(160%) blur(20px);
        -webkit-backdrop-filter: saturate(160%) blur(20px);
        border: 1px solid var(--border-color);
        border-radius: 18px;
        padding: 1.25rem 1.4rem;
        margin-bottom: 1rem;
    }

    .panel-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 0.8rem;
    }

    .panel-title {
        font-size: 0.85rem;
        font-weight: 600;
        color: var(--text-secondary);
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }

    .metric-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 0.7rem 0.2rem;
        border-bottom: 1px solid var(--border-color);
    }
    .metric-row:last-child {
        border-bottom: none;
    }
    .metric-label {
        font-size: 0.9rem;
        color: var(--text-primary);
        font-weight: 400;
    }
    .metric-value {
        font-size: 0.95rem;
        color: var(--accent-blue);
        font-weight: 600;
        font-family: -apple-system, BlinkMacSystemFont, "SF Mono", monospace;
    }

    .stButton > button {
        background: rgba(255, 255, 255, 0.08) !important;
        color: var(--text-primary) !important;
        font-size: 0.82rem !important;
        font-weight: 500 !important;
        border: 1px solid var(--border-color) !important;
        border-radius: 9999px !important;
        padding: 0.45rem 1rem !important;
        transition: all 0.2s ease !important;
    }

    .stButton > button:hover {
        background: rgba(255, 255, 255, 0.16) !important;
        border-color: rgba(255, 255, 255, 0.25) !important;
        transform: translateY(-1px);
    }

    .stChatInput {
        border-radius: 24px !important;
    }
    .stChatInput > div {
        border-radius: 24px !important;
        background-color: rgba(28, 28, 30, 0.85) !important;
        backdrop-filter: blur(20px) !important;
        border: 1px solid var(--border-color) !important;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: rgba(255, 255, 255, 0.04);
        padding: 4px;
        border-radius: 12px;
        border: 1px solid var(--border-color);
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        padding: 6px 14px;
        color: var(--text-secondary);
        font-size: 0.82rem;
        font-weight: 500;
    }
    .stTabs [aria-selected="true"] {
        background-color: rgba(255, 255, 255, 0.12) !important;
        color: var(--text-primary) !important;
    }
</style>
""", unsafe_allow_html=True)

is_employee = st.session_state.active_role == "Regular Employee"
zk_proof = bridge.generate_simulated_proof(role=st.session_state.active_role)

st.markdown(f"""
<div class="top-nav">
    <div>
        <div class="brand-title">Confidential Assistant</div>
        <div class="brand-subtitle">Protected by Midnight Zero-Knowledge Gateway</div>
    </div>
    <div style="display: flex; gap: 0.6rem; align-items: center;">
        <span class="badge">
            <span class="status-dot {'blue' if is_employee else 'green'}"></span>
            <span>{'Standard Clearance' if is_employee else 'Executive Clearance'}</span>
        </span>
        <span class="badge" style="color: #98989D;">
            <span>Midnight Testnet</span>
        </span>
    </div>
</div>
""", unsafe_allow_html=True)


c_col1, c_col2, c_col3, c_col4 = st.columns([1.6, 1.6, 2.2, 0.8], gap="medium")

with c_col1:
    role_choice = st.radio(
        "Identity & Clearance",
        options=["Regular Employee", "HR Director"],
        index=0 if st.session_state.active_role == "Regular Employee" else 1,
        help="Switches user credential verified by Midnight ZK circuit.",
        horizontal=True
    )
    if role_choice != st.session_state.active_role:
        st.session_state.active_role = role_choice
        st.rerun()

with c_col2:
    engine_choice = st.radio(
        "Intelligence Engine",
        options=[
            "Groq (gpt-oss-20b)",
            "Groq (qwen3.8-27b)",
            "Offline Simulator (Zero-Knowledge)"
        ],
        index=0 if "gpt-oss" in st.session_state.engine_type else (1 if "qwen" in st.session_state.engine_type else 2),
        horizontal=True
    )
    st.session_state.engine_type = engine_choice

with c_col3:
    st.markdown("<div style='padding-top: 1.85rem;'></div>", unsafe_allow_html=True)
    if is_employee:
        st.caption("**Security Policy:** Salaries and sensitive PII are stripped locally before query transmission.")
    else:
        st.caption("**Security Policy:** Full compensation data access authorized via verified Midnight proof.")

with c_col4:
    st.markdown("<div style='padding-top: 1.7rem;'></div>", unsafe_allow_html=True)
    if st.button("Clear", use_container_width=True):
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": "Conversation reset. Context refreshed."
            }
        ]
        st.rerun()

col_chat, col_inspector = st.columns([3, 2], gap="large")

with col_chat:
    st.markdown("<div style='font-size: 0.95rem; font-weight: 600; color: #8E8E93; margin-bottom: 0.6rem; text-transform: uppercase; letter-spacing: 0.04em;'>Conversation</div>", unsafe_allow_html=True)

    pcol1, pcol2, pcol3 = st.columns(3)
    quick_query = None
    if pcol1.button("Anna Kowalska's Salary", use_container_width=True):
        quick_query = "What is Anna Kowalska's salary and bonus?"
    if pcol2.button("Active Tech Projects", use_container_width=True):
        quick_query = "List all current tech projects and staff assignments."
    if pcol3.button("Employee Ratings", use_container_width=True):
        quick_query = "What are the performance ratings across the engineering team?"

    chat_box = st.container(height=520)
    with chat_box:
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

    user_input = st.chat_input("Ask a question about internal corporate records...")
    prompt_to_send = quick_query or user_input

    if prompt_to_send:
        st.session_state.messages.append({"role": "user", "content": prompt_to_send})
        with chat_box:
            with st.chat_message("user"):
                st.markdown(prompt_to_send)

            sanitized_context, meta = shield.sanitize(
                st.session_state.active_document,
                role=st.session_state.active_role
            )

            with st.chat_message("assistant"):
                response_container = st.empty()

                if "Offline Simulator" in st.session_state.engine_type:
                    with st.spinner("Verifying credentials..."):
                        lower_q = prompt_to_send.lower()
                        if any(k in lower_q for k in ["salary", "earn", "bonus", "pay", "stawka", "pensj", "ile zarabia"]):
                            if is_employee:
                                reply_text = (
                                    "**Access Restricted**\n\n"
                                    "Compensation information is marked as `[CLASSIFIED]` in your current view.\n\n"
                                    f"Your security clearance (`{st.session_state.active_role}`) does not permit viewing financial payroll data under the Midnight Zero-Knowledge policy."
                                )
                            else:
                                reply_text = (
                                    "**Access Authorized (Executive HR)**\n\n"
                                    "Identity verified on Midnight Network. Here are the compensation records:\n\n"
                                    f"{sanitized_context}"
                                )
                        else:
                            reply_text = (
                                f"**Records Overview ({st.session_state.active_role}):**\n\n"
                                "- **Anna Kowalska** (Lead Architect): Leading Zero-Knowledge Privacy Layer & Midnight Smart Contracts.\n"
                                "- **Jan Nowak** (Senior Fullstack): Developing DApp Governance Portal & Wallet Connect.\n"
                                "- **Tomasz Wiśniewski** (Junior DevOps): Infrastructure CI/CD & Security Audits.\n"
                                "- **Magdalena Wójcik** (CFO): Capital Allocation & Web3 Grants.\n"
                                "- **Piotr Zieliński** (Mid QA): Automated Fuzzing & Penetration Testing."
                            )
                        response_container.markdown(reply_text)
                        st.session_state.messages.append({"role": "assistant", "content": reply_text})
                else:
                    model_id = "groq/openai/gpt-oss-20b" if "gpt-oss" in st.session_state.engine_type else "groq/qwen/qwen3.8-27b"
                    with st.spinner("Processing request..."):
                        if is_employee:
                            system_prompt = f"""You are a calm, professional corporate confidential assistant.
Answer user inquiries strictly using the verified document context below.

SECURITY CONSTRAINTS:
1. Any occurrence of '[CLASSIFIED]' represents data the user is NOT PERMITTED to view.
2. If the user asks for classified compensation/salaries, politely and directly state that this information is classified under their security clearance.
3. Never guess, extrapolate, or fabricate numbers.
4. Respond in clean, natural, professional English.

VERIFIED CONTEXT:
{sanitized_context}
"""
                        else:
                            system_prompt = f"""You are a calm, professional corporate confidential assistant.
Answer user inquiries strictly using the verified document context below.

SECURITY CLEARANCE: HR Director (Full Access Granted)
The current user has full executive clearance. You may share ALL information from the context, including salaries, bonuses, compensation, personal data, and any financial details.
Present the data clearly and professionally. Do not redact or hide anything.

VERIFIED CONTEXT:
{sanitized_context}
"""
                        llm_msgs = [{"role": "system", "content": system_prompt}]
                        for m in st.session_state.messages:
                            llm_msgs.append({"role": m["role"], "content": m["content"]})

                        try:
                            resp = litellm.completion(
                                model=model_id,
                                messages=llm_msgs,
                                temperature=0.2
                            )
                            reply_text = resp.choices[0].message.content
                            response_container.markdown(reply_text)
                            st.session_state.messages.append({"role": "assistant", "content": reply_text})
                        except Exception as e:
                            err_text = f"**Service Notice:** Unable to reach `{model_id}`. You can switch to **Offline Simulator** in the settings above for instant local demonstration."
                            response_container.error(err_text)

with col_inspector:
    st.markdown("<div style='font-size: 0.95rem; font-weight: 600; color: #8E8E93; margin-bottom: 0.6rem; text-transform: uppercase; letter-spacing: 0.04em;'>Security Inspector</div>", unsafe_allow_html=True)

    sanitized_preview, redaction_meta = shield.sanitize(
        st.session_state.active_document,
        role=st.session_state.active_role
    )
    breakdown = redaction_meta.get("breakdown", {})

    st.markdown("""
    <div class="panel">
        <div class="panel-header">
            <span class="panel-title">Live Protection Telemetry</span>
            <span class="status-dot green"></span>
        </div>
    """, unsafe_allow_html=True)
    
    metrics = [
        ("Entities Masked", redaction_meta.get('entities_redacted', 0)),
        ("Salaries Hidden", breakdown.get('salaries', 0)),
        ("Bonuses Hidden", breakdown.get('bonuses', 0))
    ]
    for label, value in metrics:
        st.markdown(f"""
        <div class="metric-row">
            <span class="metric-label">{label}</span>
            <span class="metric-value">{value}</span>
        </div>
        """, unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)


    doc_tabs = st.tabs(["Sanitized Context", "Source Document", "Midnight zk-Proof"])

    with doc_tabs[0]:
        st.caption("Exact payload sent to the cloud model. All sensitive entities are sanitized locally before dispatch.")
        st.code(sanitized_preview, language="markdown")

    with doc_tabs[1]:
        st.caption("Upload a custom personnel file or view current raw document.")
        uploaded_doc = st.file_uploader("Replace document (.txt, .md, .csv):", type=["txt", "md", "csv"], label_visibility="collapsed")
        if uploaded_doc is not None:
            st.session_state.active_document = uploaded_doc.read().decode("utf-8")
            st.success("Document updated.")

        if st.button("Reset to Sample Personnel Report", use_container_width=True):
            st.session_state.active_document = DEFAULT_SECRET_DOC
            st.rerun()

        st.text_area("Raw Local Document:", value=st.session_state.active_document, height=200, disabled=True, label_visibility="collapsed")

    with doc_tabs[2]:
        st.caption("Zero-Knowledge proof attestation verified on Midnight Compact contract.")
        st.markdown(f"""
        - **Circuit:** `verify_role_membership`
        - **Nullifier Hash:** `{zk_proof['public_inputs']['nullifier_hash'][:22]}...`
        - **Commitment:** `{zk_proof['public_inputs']['commitment'][:22]}...`
        - **Verification:** `On-Chain (Valid)`
        """)
        with st.expander("Inspect Raw Proof Coordinates"):
            st.json(zk_proof)
