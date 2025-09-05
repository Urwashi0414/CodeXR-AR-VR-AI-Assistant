import os, time, base64, datetime, requests
import streamlit as st
from dotenv import load_dotenv

from codexr.utils_auth import signup_user, login_user, load_history, save_history as persist_history, clear_history
from codexr.llm import generate_structured_answer
from codexr.schema import Answer

load_dotenv()
st.set_page_config(page_title="CodeXR", layout="wide", page_icon="assets/logo.png")

ss = st.session_state
ss.setdefault("user", None)
ss.setdefault("last", None)
ss.setdefault("verbosity", "normal")
ss.setdefault("live_mode", False)
ss.setdefault("theme", "dark")
ss.setdefault("query", "")

# Add global color variables
accent_color_1 = ""
accent_color_2 = ""
code_bg = ""

# ----------------- Sophisticated & Clean Theme -----------------
def inject_theme():
    global accent_color_1, accent_color_2, code_bg
    dark = ss["theme"] == "dark"
    if dark:
        bg_primary = "#10061C"
        bg_secondary = "#1A0C2B"
        ss["text_primary"] = "#E0E7F7"
        ss["text_secondary"] = "#A1B0CC"
        accent_color_1 = "#8A2BE2"
        accent_color_2 = "#00FFCC"
        border_color = "rgba(138, 43, 226, 0.4)"
        card_bg = "rgba(26, 12, 43, 0.7)"
        button_bg_gradient = f"linear-gradient(90deg, {accent_color_2}, {accent_color_1})"
        button_text = "#FFFFFF"
        input_bg = "#25173B"
        input_border = "rgba(138, 43, 226, 0.6)"
        code_bg = "#150D27"
    else:
        bg_primary = "#F0F5FD"
        bg_secondary = "#FFFFFF"
        ss["text_primary"] = "#1F2937"
        ss["text_secondary"] = "#6B7280"
        accent_color_1 = "#6D28D9"
        accent_color_2 = "#06B6D4"
        border_color = "rgba(109, 40, 217, 0.2)"
        card_bg = "#FFFFFF"
        button_bg_gradient = f"linear-gradient(90deg, {accent_color_2}, {accent_color_1})"
        button_text = "#FFFFFF"
        input_bg = "#F9FAFB"
        input_border = "rgba(109, 40, 217, 0.3)"
        code_bg = "#F3F4F6"

    st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
    [data-testid="stAppViewContainer"] {{
        background: {bg_primary};
        color: {ss['text_primary']};
        font-family: 'Inter', sans-serif;
    }}
    .stApp .card {{
        background: {card_bg};
        border: 1px solid {border_color};
        border-radius: 14px;
        padding: 25px 30px;
        margin-bottom: 25px;
        box-shadow: 0 6px 20px rgba(0,0,0,0.15);
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
    }}
    .stButton button {{
        background: {button_bg_gradient};
        color: {button_text};
        border-radius: 10px;
        padding: 0.8em 1.8em;
        font-weight: 600;
        cursor: pointer;
        box-shadow: 0 4px 15px rgba(138,43,226,0.4);
    }}
    .stTextInput>div>div>input, .stTextArea>div>div>textarea {{
        background-color: {input_bg};
        border: 1px solid {input_border};
        border-radius: 10px;
        color: {ss['text_primary']};
        padding: 12px 18px;
    }}
    .stTextInput label, .stTextArea label {{ color: {ss['text_secondary']}; font-weight: 500; }}
    code {{ background-color: {code_bg}; color: {accent_color_2}; border-radius: 8px; padding: 15px; display: block; overflow-x: auto; }}
    #MainMenu, footer {{ visibility: hidden; }}
    </style>
    """, unsafe_allow_html=True)

inject_theme()

def get_image_as_base64(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode()

# ----------------- Google redirect handling -----------------
query_params = st.query_params.to_dict()
if not ss["user"] and "email" in query_params:
    ss["user"] = {
        "email": query_params.get("email"),
        "name": query_params.get("name", query_params["email"].split('@')[0])
    }
    st.rerun()  # Changed from st.experimental_rerun()
# ----------------- Auth Gate -----------------
if not ss["user"]:
    col1, col2, col3 = st.columns([1,2,1])
    with col2:
        st.markdown(f"<div class='card' style='text-align:center; padding:40px;'>"
                    f"<img src='data:image/png;base64,{get_image_as_base64('assets/logo.png')}' height='50' style='margin-bottom:20px;'>"
                    f"<h1 style='font-size:36px;'>CodeXR</h1></div>", unsafe_allow_html=True)

        login_tab, signup_tab = st.tabs(["🔑 Login", "🆕 Sign Up"])
        with login_tab:
            email = st.text_input("Email", key="login_email", placeholder="Enter your email")
            pw = st.text_input("Password", type="password", key="login_pw", placeholder="Enter your password")
            if st.button("Login", key="manual_login_btn", use_container_width=True):
                if not email or not pw:
                    st.error("Please enter both email and password.")
                else:
                    ok, res = login_user(email, pw)
                    if ok:
                        ss["user"] = {"email": email, "name": res.get("name", email.split('@')[0])}
                        st.rerun()  # Changed from st.experimental_rerun()
                    else:
                        st.error(res)

        with signup_tab:
            name = st.text_input("Name", key="signup_name", placeholder="Your Name")
            semail = st.text_input("Email", key="signup_email", placeholder="Enter your email")
            spw = st.text_input("Password", type="password", key="signup_pw", placeholder="Create a password")
            if st.button("Create account", key="create_account_btn", use_container_width=True):
                if not name or not semail or not spw:
                    st.error("Please fill in all fields.")
                else:
                    ok, msg = signup_user(semail, name, spw)
                    if ok:
                        st.success(msg)
                        st.info("You can now log in using your new account.")
                    else:
                        st.error(msg)

        # ---------------- Google continue ----------------
        st.markdown(
    f"<div style='margin-top:40px; border-top:1px solid rgba(255,255,255,0.1); padding-top:30px; text-align:center;'>"
    f"<p style='color:{ss['text_secondary']}; font-weight:500;'>Or</p>"
    f"<a class='google-btn' href='http://localhost:5000/login' "
    f"style='display:inline-flex; align-items:center; justify-content:center; gap:8px; padding:8px 20px; border-radius:8px; "
    f"background:rgba(255,255,255,0.05); color:{ss['text_primary']}; text-decoration:none; font-weight:500;'>"
    f"<img src='data:image/png;base64,{get_image_as_base64('assets/google.png')}' height='20' alt='Google'>Continue with Google</a>"
    f"</div>",
    unsafe_allow_html=True
)

    st.stop()

user = ss["user"]

# ----------------- Header -----------------
with st.container():
    col_logo, col_user, col_theme = st.columns([0.15, 0.7, 0.15])
    with col_logo:
        st.markdown(f"<div style='display:flex; align-items:center; gap:8px;'>"
                    f"<img src='data:image/png;base64,{get_image_as_base64('assets/logo.png')}' height='30'>"
                    f"<h1 style='margin:0; font-size:28px;'>{'CodeXR'}</h1></div>", unsafe_allow_html=True)
    with col_user:
        st.markdown(
            f"<div style='text-align:right; margin-top:12px; font-weight:500; color:{ss['text_secondary']}'>"
            f"Welcome, {user['name']}!</div>", 
            unsafe_allow_html=True
        )
        if st.button("Sign out", key="signout_btn", type="secondary"):
            ss["user"] = None
            ss["last"] = None
            ss["query"] = ""
            st.rerun()

# ----------------- Main App -----------------
st.markdown("<div class='card'>", unsafe_allow_html=True)
st.markdown("<h3>Query</h3>", unsafe_allow_html=True)
q = st.text_area("", value=ss.get("query",""), height=120, placeholder="Ask about Unity XR, Unreal, OpenXR, shaders, optimization...", key="user_query")

col_live, col_verbosity = st.columns([0.5, 0.5])
with col_live:
    ss["live_mode"] = st.checkbox("Live Mode", value=ss["live_mode"])
with col_verbosity:
    v_opts = ["Concise","Normal","Detailed"]
    v_sel = st.selectbox("Response Length", v_opts, index={"Concise":0,"Normal":1,"Detailed":2}[ss["verbosity"].capitalize()])
    ss["verbosity"] = {"Concise":"concise","Normal":"normal","Detailed":"detailed"}[v_sel]

if st.button("Generate Response", use_container_width=True):
    if q.strip():
        with st.spinner("Processing your request..."):
            try:
                ans_dict = generate_structured_answer(q, verbosity=ss["verbosity"], live_mode=ss["live_mode"])
                ans = Answer(**ans_dict)
                ss["last"] = ans; ss["query"]=q
                persist_history(user["email"], {"query":q,"answer":ans.model_dump()})
            except Exception as e:
                st.error(f"An error occurred: {e}")
    else:
        st.warning("Please enter a query to get a response.")
st.markdown("</div>", unsafe_allow_html=True)

# ----------------- Display Response -----------------
if ss.get("last") and isinstance(ss["last"], Answer):
    res: Answer = ss["last"]
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.markdown(f"<p style='color:{ss['text_secondary']}'>Context: <span style='color:{ss['text_primary']}'>{res.context}</span></p>", unsafe_allow_html=True)
    st.markdown(f"<p style='color:{ss['text_secondary']}'>Target: <span style='color:{ss['text_primary']}'>{res.target}</span> | Difficulty: <span style='color:{ss['text_primary']}'>{res.difficulty}</span></p>", unsafe_allow_html=True)

    if res.subtasks:
        for i, s in enumerate(res.subtasks):
            st.markdown(f"""
            <div style='background: rgba(26,12,43,0.6); border:1px solid rgba(138,43,226,0.3); 
                        border-radius:12px; padding:18px; margin-bottom:18px;'>
                <h4 style='margin-top:0; color:{accent_color_1};'>{i+1}. {s.title}</h4>
                <p style='color:{ss['text_primary']}; margin-bottom:10px;'>{s.details if s.details else ""}</p>
                { '<ul>' + ''.join(f'<li style="color:{ss["text_primary"]};">{step}</li>' for step in s.steps) + '</ul>' if s.steps else '' }
            </div>
            """, unsafe_allow_html=True)

    if res.snippet and res.snippet.code.strip():
        st.markdown(f"""
        <h4 style='color:{accent_color_2}'>Code Snippet ({res.snippet.language})</h4>
        <pre style='background:{code_bg}; color:{accent_color_2}; padding:15px; border-radius:10px; overflow-x:auto;'><code>{res.snippet.code}</code></pre>
        <p style='color:{ss['text_primary']}'>{res.snippet.explanation if res.snippet.explanation else ''}</p>
        """, unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)

# ----------------- History Section -----------------
st.markdown("<div class='card'>", unsafe_allow_html=True)
st.markdown(f"""
    <div style='display: flex; justify-content: space-between; align-items: center;'>
        <h3 style='margin: 0;'>History</h3>
    </div>
""", unsafe_allow_html=True)

# Load history
history = load_history(user["email"])

# Add clear history button if there's history
if history:
    if st.button("Clear History", key="clear_history_btn", type="secondary"):
        if clear_history(user["email"]):
            st.success("History cleared successfully!")
            st.rerun()
        else:
            st.error("Failed to clear history.")

# Display history entries
for entry in history:
    timestamp = datetime.datetime.fromtimestamp(entry.get("timestamp", 0))
    formatted_date = timestamp.strftime("%B %d, %Y at %I:%M %p")
    
    st.markdown(f"""
        <div style='background: rgba(26,12,43,0.6); border:1px solid rgba(138,43,226,0.3); 
                    border-radius:12px; padding:18px; margin-bottom:18px;'>
            <div style='display: flex; justify-content: space-between; align-items: center;'>
                <h4 style='margin:0; color:{accent_color_1};'>Query</h4>
                <span style='color:{ss["text_secondary"]}; font-size:0.9em;'>{formatted_date}</span>
            </div>
            <p style='color:{ss["text_primary"]}; margin:10px 0;'>{entry.get("query", "")}</p>
    """, unsafe_allow_html=True)
    
    # Display answer if available
    answer = entry.get("answer")
    if answer:
        ans = Answer(**answer)
        st.markdown(f"""
            <div style='margin-top:15px; padding-top:15px; border-top:1px solid rgba(138,43,226,0.2);'>
                <p style='color:{ss["text_secondary"]}'>Context: 
                    <span style='color:{ss["text_primary"]}'>{ans.context}</span>
                </p>
                <p style='color:{ss["text_secondary"]}'>Target: 
                    <span style='color:{ss["text_primary"]}'>{ans.target}</span> | 
                    Difficulty: <span style='color:{ss["text_primary"]}'>{ans.difficulty}</span>
                </p>
            </div>
        """, unsafe_allow_html=True)
        
        # Display code snippet if available
        if ans.snippet and ans.snippet.code.strip():
            st.markdown(f"""
                <div style='margin-top:15px;'>
                    <h5 style='color:{accent_color_2}; margin:0;'>Code Snippet ({ans.snippet.language})</h5>
                    <pre style='background:{code_bg}; color:{accent_color_2}; 
                              padding:15px; border-radius:10px; margin:10px 0; 
                              overflow-x:auto;'><code>{ans.snippet.code}</code></pre>
                </div>
            """, unsafe_allow_html=True)
    
    st.markdown("</div>", unsafe_allow_html=True)

if not history:
    st.info("No history available.")

st.markdown("</div>", unsafe_allow_html=True)

# ----------------- Footer -----------------
st.markdown(f"<div style='text-align:center; color:{ss['text_secondary']}; margin-top:30px;'>Made with ❤️ - Urwashi Thombre</div>", unsafe_allow_html=True)
