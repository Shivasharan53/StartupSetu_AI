import os
from datetime import datetime, date
from decimal import Decimal
import bcrypt
import pandas as pd
import plotly.express as px
import streamlit as st
from dotenv import load_dotenv
from sqlalchemy import (
    create_engine, Column, Integer, String, Text, DateTime, Date, Numeric,
    ForeignKey, UniqueConstraint
)
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

load_dotenv(override=True)
st.set_page_config(page_title="StartupSetu AI", page_icon="🚀", layout="wide",
                   initial_sidebar_state="expanded")

# Visual identity: inspired by polished public innovation portals, not a copy.
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
:root{--navy:#102a56;--blue:#2463eb;--cyan:#4ca6d9;--ink:#192b45;--muted:#718096;--line:#e6ecf4;--canvas:#f4f7fb}
html,body,[class*="css"]{font-family:'DM Sans',sans-serif;color:var(--ink)}
.stApp{background:var(--canvas)}
.block-container{max-width:1500px;padding:1.5rem 2.2rem 3rem}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#102a56 0%,#173d72 100%);border-right:0}
[data-testid="stSidebar"] *{color:#eef5ff}
[data-testid="stSidebar"] [data-testid="stRadio"] label{padding:.42rem .65rem;border-radius:9px}
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover{background:#ffffff18}
[data-testid="stSidebar"] hr{border-color:#ffffff24}
h1,h2,h3{font-family:'Manrope',sans-serif;letter-spacing:-.035em;color:#142b4c}
h1{font-size:2rem!important;font-weight:800!important}
h2{font-size:1.25rem!important;font-weight:750!important}
h3{font-size:1.02rem!important;font-weight:700!important}
p,.stCaption{color:var(--muted)}
[data-testid="stMetric"]{background:#fff;border:1px solid var(--line);padding:18px 18px 14px;border-radius:15px;box-shadow:0 5px 18px #17345d08}
[data-testid="stMetricLabel"]{color:#718096;font-weight:600}
[data-testid="stMetricValue"]{color:#16345f;font-family:'Manrope',sans-serif;font-weight:800}
[data-testid="stMetricDelta"]{font-size:.8rem}
[data-testid="stVerticalBlockBorderWrapper"]{background:#fff;border:1px solid var(--line);border-radius:16px;padding:10px}
.stButton>button,.stFormSubmitButton>button{border-radius:9px;border:0;background:#2463eb;color:white;font-weight:700;padding:.55rem 1rem}
.stButton>button:hover,.stFormSubmitButton>button:hover{background:#164cbe;color:white;border:0}
.stTextInput input,.stTextArea textarea,.stSelectbox [data-baseweb="select"],.stNumberInput input{border-radius:9px}
[data-testid="stDataFrame"]{border:1px solid var(--line);border-radius:12px;overflow:hidden}
hr{border-color:var(--line)}
.hero{background:linear-gradient(112deg,#102a56 0%,#1b4f91 66%,#277bb2 100%);padding:27px 30px;border-radius:18px;color:white;margin-bottom:18px}
.hero h2{color:white!important;font-size:1.55rem!important;margin:0 0 6px}
.hero p{color:#e0edff!important;margin:0;font-size:.96rem}
.eyebrow{font-size:.72rem;font-weight:800;letter-spacing:.13em;text-transform:uppercase;color:#bcd8ff;margin-bottom:9px}
.section-kicker{color:#718096;text-transform:uppercase;letter-spacing:.11em;font-size:.7rem;font-weight:800;margin-bottom:5px}
.status{display:inline-block;padding:4px 9px;border-radius:20px;background:#e9f2ff;color:#2459ae;font-size:.72rem;font-weight:700}
/* Readable, consistent light workspace */
.stApp,[data-testid="stAppViewContainer"],[data-testid="stMain"]{background:#f3f6fb!important;color:#172b4d!important}
[data-testid="stMain"] .block-container{padding-top:2rem;padding-bottom:3rem;max-width:1440px}
[data-testid="stMain"] h1,[data-testid="stMain"] h2,[data-testid="stMain"] h3,
[data-testid="stMain"] [data-testid="stMarkdownContainer"] strong{color:#142b4c!important}
[data-testid="stMain"] p,[data-testid="stMain"] label,[data-testid="stMain"] .stCaption{color:#52647d!important}
[data-testid="stMain"] label p{color:#344761!important;font-weight:600!important}
[data-testid="stMain"] input,[data-testid="stMain"] textarea,
[data-testid="stMain"] [data-baseweb="select"]>div,
[data-testid="stMain"] [data-baseweb="input"]>div{
 background:#fff!important;color:#172b4d!important;border:1px solid #cbd5e1!important;
 border-radius:10px!important;box-shadow:none!important
}
[data-testid="stMain"] input::placeholder,[data-testid="stMain"] textarea::placeholder{color:#8290a5!important;opacity:1}
[data-testid="stMain"] [data-baseweb="select"] *{color:#172b4d!important}
[data-testid="stMain"] [data-testid="stForm"]{background:#fff;border:1px solid #e0e7f0;border-radius:16px;padding:20px}
[data-testid="stMain"] [data-testid="stMetric"]{min-height:112px}
[data-testid="stMain"] [data-testid="stMetricLabel"] *{color:#64748b!important}
[data-testid="stMain"] [data-testid="stMetricValue"] *{color:#12366b!important}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#0b1f42 0%,#123b70 100%)!important}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p{color:#dbeafe!important}
[data-testid="stSidebar"] [data-testid="stRadio"] label{
 display:flex;align-items:center;min-height:42px;padding:7px 12px!important;
 margin:3px 0;border:1px solid transparent;border-radius:10px!important;
 color:#eaf2ff!important;font-weight:600!important
}
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover{background:#ffffff18!important;border-color:#ffffff25}
[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked){
 background:#ffffff20!important;border-color:#8db8ff!important;color:#fff!important
}
[data-testid="stSidebar"] [data-testid="stRadio"] label p{color:inherit!important}
[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"]{gap:3px}
[data-testid="stSidebar"] .stButton>button{background:#2463eb!important;color:#fff!important;border:1px solid #5b8cff!important}
[data-testid="stSidebar"] .stButton>button:hover{background:#3978f6!important}
.hero{box-shadow:0 12px 30px #102a561c}
/* Keep hero text white: the general page-heading rule must not override it. */
[data-testid="stMain"] .hero h2,
[data-testid="stMain"] .hero p,
[data-testid="stMain"] .hero .eyebrow{color:#ffffff!important}
[data-testid="stMain"] .hero .eyebrow{opacity:.92}
[data-testid="stMain"] .hero p{line-height:1.6}
.login-card{color:#172b4d!important}
.login-card h1,.login-card h2,.login-card h3{color:#142b4c!important}
[data-testid="stMain"] [data-testid="stTabs"] button{color:#24466f!important;font-weight:700!important}
[data-testid="stMain"] [data-testid="stTabs"] button[aria-selected="true"]{color:#1d5ed8!important;border-bottom-color:#2463eb!important}

.section-kicker{color:#526985!important}
.status{background:#e6f0ff!important;color:#174b91!important}
.login-card{background:#fff;border:1px solid #e1e8f2;border-radius:20px;padding:24px;box-shadow:0 16px 40px #18345b12}
.brand-mark{display:flex;align-items:center;gap:11px;font-family:'Manrope',sans-serif;font-size:1.15rem;font-weight:800;color:#fff!important}
.public-header{display:flex;align-items:center;gap:12px;padding:13px 18px;margin-bottom:18px;background:#fff;border:1px solid #e4eaf2;border-radius:15px;box-shadow:0 5px 18px #17345d08}
.public-brand{display:flex;align-items:center;gap:10px;min-width:180px}
.public-brand-icon{display:flex;width:42px;height:42px;align-items:center;justify-content:center;border-radius:12px;background:linear-gradient(135deg,#2463eb,#12366b);color:#fff;font-family:'Manrope',sans-serif;font-size:22px;font-weight:800}
.public-brand-name{font-family:'Manrope',sans-serif;font-size:1.12rem;font-weight:800;color:#142b4c;line-height:1.1}
.public-brand-tag{font-size:.68rem;color:#718096;letter-spacing:.08em;text-transform:uppercase;margin-top:3px}
@media(max-width:800px){.public-header{align-items:flex-start;flex-direction:column}.public-brand{padding-bottom:4px}}

.brand-icon{display:inline-flex;width:38px;height:38px;align-items:center;justify-content:center;border-radius:12px;background:linear-gradient(135deg,#4f8cff,#1e56c7);color:#fff;font-size:20px}
@media(max-width:800px){[data-testid="stMain"] .block-container{padding:1rem 1rem 2rem}.hero{padding:22px}.login-card{padding:16px}}

</style>
""", unsafe_allow_html=True)

DB_URL = os.getenv("DATABASE_URL")
if not DB_URL:
    st.error("DATABASE_URL is missing. Add it to your .env file.")
    st.stop()

engine = create_engine(DB_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

# Core tables. Existing tables with these names are reused.
class User(Base):
    __tablename__ = "users"
    user_id = Column(Integer, primary_key=True)
    full_name = Column(String(150), nullable=False)
    email = Column(String(150), unique=True, nullable=False)
    password_hash = Column(Text, nullable=False)
    user_role = Column(String(20), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class StartupProfile(Base):
    __tablename__ = "startup_profiles"
    startup_id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), unique=True)
    company_name = Column(String(200), nullable=False)
    about = Column(Text); vision = Column(Text); mission = Column(Text)
    website = Column(String(255)); founding_team = Column(Text)
    domain = Column(String(100)); business_model = Column(String(50))
    created_at = Column(DateTime, default=datetime.utcnow)

class ShortPitch(Base):
    __tablename__ = "startup_short_pitch"
    pitch_id = Column(Integer, primary_key=True)
    startup_id = Column(Integer, ForeignKey("startup_profiles.startup_id", ondelete="CASCADE"), unique=True)
    video_url = Column(Text); pitch_summary = Column(Text)
    company_history = Column(Text); achievements = Column(Text)

class DetailedPitch(Base):
    __tablename__ = "startup_detailed_pitch"
    detailed_pitch_id = Column(Integer, primary_key=True)
    startup_id = Column(Integer, ForeignKey("startup_profiles.startup_id", ondelete="CASCADE"), unique=True)
    pitch_deck_url = Column(Text); team_video_url = Column(Text)
    product_video_url = Column(Text); investor_video_url = Column(Text)
    customer_video_url = Column(Text); traction_details = Column(Text)
    investment_ask = Column(Numeric(15,2)); investment_utilization = Column(Text)
    funding_round = Column(String(50))

class Incubator(Base):
    __tablename__ = "incubators"
    incubator_id = Column(Integer, primary_key=True)
    incubator_name = Column(String(200), nullable=False)
    about = Column(Text); key_domains = Column(Text); programs = Column(Text)
    location = Column(String(200)); website = Column(String(255))
    contact_email = Column(String(150)); user_id = Column(Integer, ForeignKey("users.user_id"), unique=True)

class Application(Base):
    __tablename__ = "startup_incubator_applications"
    application_id = Column(Integer, primary_key=True)
    startup_id = Column(Integer, ForeignKey("startup_profiles.startup_id"))
    incubator_id = Column(Integer, ForeignKey("incubators.incubator_id"))
    application_date = Column(DateTime, default=datetime.utcnow)
    application_status = Column(String(50), default="Pending")
    remarks = Column(Text)

class OnboardingDocument(Base):
    __tablename__ = "startup_onboarding_documents"
    document_id = Column(Integer, primary_key=True)
    startup_id = Column(Integer, ForeignKey("startup_profiles.startup_id"))
    incubator_id = Column(Integer, ForeignKey("incubators.incubator_id"))
    document_name = Column(String(200), nullable=False)
    document_url = Column(Text); document_status = Column(String(50), default="Pending")
    uploaded_at = Column(DateTime, default=datetime.utcnow); remarks = Column(Text)

class Grant(Base):
    __tablename__ = "government_grants"
    grant_id = Column(Integer, primary_key=True)
    grant_name = Column(String(200), nullable=False)
    department = Column(String(200)); description = Column(Text)
    eligibility_criteria = Column(Text); grant_amount = Column(Numeric(15,2))
    application_deadline = Column(Date); application_link = Column(Text)
    grant_status = Column(String(50), default="Active")
    created_at = Column(DateTime, default=datetime.utcnow)

# Additional project tables
class Investor(Base):
    __tablename__ = "investors"
    investor_id = Column(Integer, primary_key=True)
    investor_type = Column(String(30), nullable=False)
    investor_name = Column(String(200), nullable=False)
    investment_themes = Column(Text); contact_email = Column(String(150))
    website = Column(String(255))

class Job(Base):
    __tablename__ = "job_openings"
    job_id = Column(Integer, primary_key=True)
    role_title = Column(String(200), nullable=False)
    company_name = Column(String(200)); role_type = Column(String(50))
    description = Column(Text); application_link = Column(Text)

class IncubatorProgram(Base):
    __tablename__ = "incubator_programs"
    program_id = Column(Integer, primary_key=True)
    incubator_id = Column(Integer, ForeignKey("incubators.incubator_id"))
    program_name = Column(String(200), nullable=False)
    cohort = Column(String(100)); description = Column(Text)
    application_open = Column(String(10), default="Yes")

class Mentor(Base):
    __tablename__ = "mentors"
    mentor_id = Column(Integer, primary_key=True)
    incubator_id = Column(Integer, ForeignKey("incubators.incubator_id"))
    mentor_name = Column(String(200), nullable=False)
    domain = Column(String(150)); email = Column(String(150))

class MentorMeeting(Base):
    __tablename__ = "mentor_meetings"
    meeting_id = Column(Integer, primary_key=True)
    incubator_id = Column(Integer, ForeignKey("incubators.incubator_id"))
    startup_id = Column(Integer, ForeignKey("startup_profiles.startup_id"))
    mentor_id = Column(Integer, ForeignKey("mentors.mentor_id"))
    meeting_date = Column(Date); meeting_link = Column(Text)
    discussion = Column(Text); status = Column(String(50), default="Scheduled")
    action_plan = Column(Text)

class InvestorMeeting(Base):
    __tablename__ = "investor_meetings"
    meeting_id = Column(Integer, primary_key=True)
    incubator_id = Column(Integer, ForeignKey("incubators.incubator_id"))
    startup_id = Column(Integer, ForeignKey("startup_profiles.startup_id"))
    investor_name = Column(String(200)); meeting_date = Column(Date)
    meeting_link = Column(Text); discussion = Column(Text)
    status = Column(String(50), default="Scheduled"); action_plan = Column(Text)

class IncubatorResource(Base):
    __tablename__ = "incubator_resources"
    resource_id = Column(Integer, primary_key=True)
    incubator_id = Column(Integer, ForeignKey("incubators.incubator_id"))
    resource_name = Column(String(200), nullable=False)
    resource_type = Column(String(50)); resource_url = Column(Text)

class FundingTraction(Base):
    __tablename__ = "funding_traction"
    record_id = Column(Integer, primary_key=True)
    incubator_id = Column(Integer, ForeignKey("incubators.incubator_id"))
    startup_id = Column(Integer, ForeignKey("startup_profiles.startup_id"))
    funding_amount = Column(Numeric(15,2)); revenue = Column(Numeric(15,2))
    growth_notes = Column(Text); updated_at = Column(DateTime, default=datetime.utcnow)

Base.metadata.create_all(engine)
from sqlalchemy import text
with engine.begin() as conn:
    conn.execute(text(
        "ALTER TABLE incubators ADD COLUMN IF NOT EXISTS "
        "user_id INTEGER UNIQUE REFERENCES users(user_id)"
    ))

def db():
    return SessionLocal()

def hash_password(p):
    return bcrypt.hashpw(p.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

def verify_password(p, hashed):
    try:
        return bcrypt.checkpw(p.encode("utf-8"), hashed.encode("utf-8"))
    except Exception:
        return False

def current_user():
    return st.session_state.get("user")

def get_startup(s, uid):
    return s.query(StartupProfile).filter_by(user_id=uid).first()

def get_incubator(s, uid):
    return s.query(Incubator).filter_by(user_id=uid).first()

def login_page():
    # One-page public website: navigation scrolls to sections instead of replacing the page.
    st.markdown("""
    <style>
    .site-nav{display:flex;align-items:center;justify-content:space-between;gap:14px;
      padding:14px 18px;background:#fff;border:1px solid #e3eaf3;border-radius:12px;
      box-shadow:0 5px 18px #102a560b;margin-bottom:18px;position:sticky;top:0;z-index:99}
    .site-logo{display:flex;align-items:center;flex:0 0 auto;min-width:210px}
    .site-logo img{display:block;width:220px;max-width:100%;height:auto;object-fit:contain}
    @media(max-width:800px){.site-logo img{width:190px}}
    .site-links{display:flex;flex-wrap:wrap;align-items:center;justify-content:flex-end;gap:17px}
    .site-links a{font-size:.78rem;font-weight:700;color:#344761!important;text-decoration:none}
    .site-links a:hover{color:#168caa!important}
    .site-hero{min-height:330px;border-radius:16px;padding:58px 48px;margin:12px 0 22px;
      color:white;background:linear-gradient(110deg,#071d3b 0%,#123e69 58%,#087e91 100%);
      display:flex;align-items:center;justify-content:space-between;gap:20px}
    .site-hero h1{color:#fff!important;font-size:2.45rem!important;max-width:680px;line-height:1.15}
    .site-hero p{color:#e4f4fa!important;font-size:1.02rem;max-width:650px}
    .site-hero-mark{font-size:6rem;line-height:1;opacity:.9}
    .site-section{padding:18px 0 12px}
    .site-kicker{font-size:.72rem;font-weight:800;letter-spacing:.13em;text-transform:uppercase;color:#07869a}
    .site-card{height:100%;padding:20px;background:#fff;border:1px solid #e3eaf3;border-radius:14px}
    .site-card h3{margin-top:0}
    @media(max-width:800px){.site-nav{align-items:flex-start;flex-direction:column}
      .site-links{justify-content:flex-start;gap:12px}.site-hero{padding:30px 22px;min-height:260px}
      .site-hero h1{font-size:1.8rem!important}.site-hero-mark{font-size:3.5rem}}
    </style>
    <div class="site-nav">
      <div class="site-logo"><img src="data:image/png;base64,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" alt="PragyanAI logo"></div>
      <nav class="site-links">
        <a href="#home">HOME</a><a href="#about">ABOUT</a>
        <a href="#programs">PROGRAMS</a><a href="#funding">FUNDING</a>
        <a href="#portfolio">PORTFOLIO</a><a href="#partners">PARTNERS</a>
        <a href="#login">LOGIN</a>
      </nav>
    </div>
    <div id="home"></div>
    <section class="site-hero">
      <div><div class="site-kicker" style="color:#8ee6e8">STARTUPSETU AI</div>
        <h1>Transforming startup ideas into scalable ventures.</h1>
        <p>Connect with incubators, discover funding opportunities and build the support network your startup needs.</p>
      </div><div class="site-hero-mark">🚀</div>
    </section>
    """, unsafe_allow_html=True)

    st.markdown('<div id="about" class="site-section"></div>', unsafe_allow_html=True)
    st.markdown('<div class="site-kicker">ABOUT US</div>', unsafe_allow_html=True)
    st.header("A connected ecosystem for startups")
    st.write("StartupSetu AI brings startups and incubators together through one platform, helping founders present their ideas and find relevant support.")
    st.markdown('<div id="programs" class="site-section"></div>', unsafe_allow_html=True)
    st.markdown('<div class="site-kicker">WHAT WE OFFER</div>', unsafe_allow_html=True)
    st.header("Explore the platform")
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown('<div class="site-card"><h3>🚀 Startup support</h3><p>Create your company profile, submit pitches and track incubator applications.</p></div>', unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="site-card"><h3>🏢 Incubation</h3><p>Discover programmes, connect with mentors and manage startup applications.</p></div>', unsafe_allow_html=True)
    with c3:
        st.markdown('<div class="site-card"><h3>🤝 Ecosystem</h3><p>Find investor connections, resources, partners and opportunities.</p></div>', unsafe_allow_html=True)

    st.markdown('<div id="funding" class="site-section"></div>', unsafe_allow_html=True)
    st.markdown('<div class="site-kicker">FUNDING OPPORTUNITIES</div>', unsafe_allow_html=True)
    st.header("Discover funding and support")
    with db() as s:
        grants = s.query(Grant).filter_by(grant_status="Active").order_by(Grant.created_at.desc()).limit(3).all()
        if grants:
            grant_cols = st.columns(min(3, len(grants)))
            for i, grant in enumerate(grants):
                with grant_cols[i]:
                    with st.container(border=True):
                        st.subheader(grant.grant_name)
                        st.caption(grant.department or "Funding programme")
                        st.write((grant.description or "Details will be shared by the programme administrator.")[:220])
                        if grant.application_link:
                            st.link_button("View programme", grant.application_link)
        else:
            st.info("Funding opportunities will appear here when verified grant details are added.")

    st.markdown('<div id="portfolio" class="site-section"></div>', unsafe_allow_html=True)
    st.markdown('<div class="site-kicker">STARTUP PORTFOLIO</div>', unsafe_allow_html=True)
    st.header("Startups and incubators")
    with db() as s:
        startup_count = s.query(StartupProfile).count()
        incubator_count = s.query(Incubator).count()
        program_count = s.query(IncubatorProgram).count()
    m1, m2, m3 = st.columns(3)
    m1.metric("Registered startups", startup_count)
    m2.metric("Incubators", incubator_count)
    m3.metric("Programmes", program_count)

    st.markdown('<div id="partners" class="site-section"></div>', unsafe_allow_html=True)
    st.markdown('<div class="site-kicker">ECOSYSTEM</div>', unsafe_allow_html=True)
    st.header("Built for founders and ecosystem partners")
    p1, p2 = st.columns(2)
    with p1:
        with st.container(border=True):
            st.subheader("For startups")
            st.write("Create a profile, share your pitch, apply to incubators and follow your application progress.")
    with p2:
        with st.container(border=True):
            st.subheader("For incubators")
            st.write("Publish programmes, review applications, onboard mentors and support startup growth.")

    st.markdown('<div id="login" class="site-section"></div>', unsafe_allow_html=True)
    st.markdown('<div class="site-kicker">GET STARTED</div>', unsafe_allow_html=True)
    st.header("Login or create your account")
    tab1, tab2 = st.tabs(["Login", "Create account"])
    with tab1:
        with st.form("login"):
            email = st.text_input("Email")
            password = st.text_input("Password", type="password")
            go = st.form_submit_button("Login", use_container_width=True)
        if go:
            with db() as s:
                u = s.query(User).filter_by(email=email.strip().lower()).first()
                if u and verify_password(password, u.password_hash):
                    st.session_state.user = {"id":u.user_id,"name":u.full_name,"email":u.email,"role":u.user_role}
                    st.rerun()
                st.error("Incorrect email or password.")
    with tab2:
        with st.form("register"):
            name = st.text_input("Full name")
            new_email = st.text_input("Email address")
            role = st.selectbox("Account type", ["Startup", "Incubator"])
            p1 = st.text_input("Password", type="password")
            p2 = st.text_input("Confirm password", type="password")
            create = st.form_submit_button("Register", use_container_width=True)
        if create:
            if not name.strip() or not new_email.strip() or len(p1) < 8:
                st.error("Enter your name and email. Password must be at least 8 characters.")
            elif p1 != p2:
                st.error("Passwords do not match.")
            else:
                with db() as s:
                    if s.query(User).filter_by(email=new_email.strip().lower()).first():
                        st.error("This email is already registered.")
                    else:
                        u = User(full_name=name.strip(), email=new_email.strip().lower(),
                                 password_hash=hash_password(p1), user_role=role.lower())
                        s.add(u)
                        s.commit()
                        st.success("Account created. Please log in.")

def startup_dashboard(s, u):
    profile = get_startup(s, u["id"])
    applications = s.query(Application).filter_by(startup_id=profile.startup_id).all() if profile else []
    docs = s.query(OnboardingDocument).filter_by(startup_id=profile.startup_id).all() if profile else []
    active_grants = s.query(Grant).filter_by(grant_status="Active").count()
    page_header("Founder dashboard", "A clear view of your startup profile, incubation applications and next steps.")
    company = profile.company_name if profile else "Your startup"
    st.markdown(f'<div class="hero"><div class="eyebrow">FOUNDER WORKSPACE</div><h2>Welcome back, {u["name"].split()[0]}.</h2><p>{company} · Keep your company information current and move your next opportunity forward.</p></div>', unsafe_allow_html=True)
    c1,c2,c3,c4=st.columns(4)
    c1.metric("Profile status","Ready" if profile else "Start here")
    c2.metric("Applications",len(applications))
    c3.metric("Shortlisted",sum(1 for a in applications if (a.application_status or "").lower()=="selected"))
    c4.metric("Active grant listings",active_grants)
    st.markdown("## Your progress")
    left,right=st.columns([1.2,.8],gap="large")
    with left:
        with st.container(border=True):
            st.subheader("Startup readiness checklist")
            checks=[("Company profile",bool(profile)),("Short pitch",bool(profile and s.query(ShortPitch).filter_by(startup_id=profile.startup_id).first())),("Detailed pitch",bool(profile and s.query(DetailedPitch).filter_by(startup_id=profile.startup_id).first())),("Supporting documents",bool(docs))]
            done=sum(1 for _,v in checks if v)
            st.progress(done/len(checks),text=f"{done} of {len(checks)} key sections completed")
            for label,ok in checks:
                st.write(("✅ " if ok else "○  ")+label)
    with right:
        with st.container(border=True):
            st.subheader("Application overview")
            if applications:
                counts={}
                for a in applications: counts[a.application_status or "Pending"]=counts.get(a.application_status or "Pending",0)+1
                df=pd.DataFrame({"Status":list(counts.keys()),"Applications":list(counts.values())})
                st.plotly_chart(px.pie(df,names="Status",values="Applications",hole=.68),use_container_width=True,config={"displayModeBar":False})
            else:
                st.info("Your applications will appear here after you apply to an incubator.")
    st.markdown("## Recent application activity")
    if applications:
        inc_map={i.incubator_id:i.incubator_name for i in s.query(Incubator).all()}
        st.dataframe([{"Incubator":inc_map.get(a.incubator_id,"Incubator"),"Submitted":a.application_date.strftime("%d %b %Y") if a.application_date else "—","Status":a.application_status or "Pending","Remarks":a.remarks or "No remarks"} for a in sorted(applications,key=lambda x:x.application_date or datetime.min,reverse=True)],use_container_width=True,hide_index=True)
    else:
        st.info("No applications yet. Visit Incubator Discovery to explore available programs.")
    st.markdown("## Continue your journey")
    a,b,c=st.columns(3)
    with a:
        with st.container(border=True):
            st.markdown("### 🏢 Company profile")
            st.caption("Add your company story, team and business model.")
            st.button("Open profile",key="dash_profile",on_click=lambda:st.session_state.update({"startup_nav":"Company Details"}))
    with b:
        with st.container(border=True):
            st.markdown("### 🎯 Incubator discovery")
            st.caption("Find an incubator aligned with your focus domain.")
            st.button("Explore incubators",key="dash_incubators",on_click=lambda:st.session_state.update({"startup_nav":"Incubator Directory"}))
    with c:
        with st.container(border=True):
            st.markdown("### 📄 Documents")
            st.caption(f"{len(docs)} documents currently uploaded.")
            st.button("Manage documents",key="dash_docs",on_click=lambda:st.session_state.update({"startup_nav":"Onboarding Documents"}))

def startup_profile_page(s, u):
    st.title("Company Details")
    p = get_startup(s,u["id"])
    with st.form("profile"):
        company = st.text_input("Company name", p.company_name if p else "")
        about = st.text_area("About the company", p.about if p else "")
        vision = st.text_area("Vision", p.vision if p else "")
        mission = st.text_area("Mission", p.mission if p else "")
        website = st.text_input("Website URL", p.website if p else "")
        team = st.text_area("Founding and other team", p.founding_team if p else "")
        domain = st.text_input("Domain (e.g. AgriTech, AI)", p.domain if p else "")
        model = st.selectbox("Business model", ["B2B","B2C","B2B2C","B2G"], index=["B2B","B2C","B2B2C","B2G"].index(p.business_model) if p and p.business_model in ["B2B","B2C","B2B2C","B2G"] else 0)
        save = st.form_submit_button("Save company profile")
    if save:
        if not company.strip():
            st.error("Company name is required.")
        elif p:
            p.company_name=company; p.about=about; p.vision=vision; p.mission=mission
            p.website=website; p.founding_team=team; p.domain=domain; p.business_model=model
            s.commit(); st.success("Company profile updated.")
        else:
            s.add(StartupProfile(user_id=u["id"],company_name=company,about=about,vision=vision,
                mission=mission,website=website,founding_team=team,domain=domain,business_model=model))
            s.commit(); st.success("Company profile saved.")

def pitch_page(s,u):
    st.title("Startup Pitch")
    p=get_startup(s,u["id"])
    if not p:
        st.warning("Save your company profile first."); return
    short=s.query(ShortPitch).filter_by(startup_id=p.startup_id).first()
    detail=s.query(DetailedPitch).filter_by(startup_id=p.startup_id).first()
    a,b=st.tabs(["Short Pitch","Detailed Pitch"])
    with a:
        with st.form("shortpitch"):
            video=st.text_input("1-minute pitch video URL",short.video_url if short else "")
            summary=st.text_area("One-paragraph company brief",short.pitch_summary if short else "")
            history=st.text_area("Company history",short.company_history if short else "")
            achievements=st.text_area("Achievements",short.achievements if short else "")
            save=st.form_submit_button("Save short pitch")
        if save:
            if short:
                short.video_url=video; short.pitch_summary=summary; short.company_history=history; short.achievements=achievements
            else:
                s.add(ShortPitch(startup_id=p.startup_id,video_url=video,pitch_summary=summary,company_history=history,achievements=achievements))
            s.commit(); st.success("Short pitch saved.")
    with b:
        with st.form("detailedpitch"):
            deck=st.text_input("Pitch deck URL",detail.pitch_deck_url if detail else "")
            teamv=st.text_input("Team video URL",detail.team_video_url if detail else "")
            productv=st.text_input("Product/service video URL",detail.product_video_url if detail else "")
            investv=st.text_input("Investor pitch video URL",detail.investor_video_url if detail else "")
            customerv=st.text_input("Customer pitch video URL",detail.customer_video_url if detail else "")
            traction=st.text_area("Traction: growth, revenue and profit",detail.traction_details if detail else "")
            ask=st.number_input("Investment ask (₹)",min_value=0.0,value=float(detail.investment_ask or 0) if detail and detail.investment_ask else 0.0)
            use=st.text_area("How will the investment be used?",detail.investment_utilization if detail else "")
            rnd=st.selectbox("Funding round",["Bootstrapped","Angel funding","VC funding"],index=["Bootstrapped","Angel funding","VC funding"].index(detail.funding_round) if detail and detail.funding_round in ["Bootstrapped","Angel funding","VC funding"] else 0)
            save2=st.form_submit_button("Save detailed pitch")
        if save2:
            vals=dict(pitch_deck_url=deck,team_video_url=teamv,product_video_url=productv,investor_video_url=investv,customer_video_url=customerv,traction_details=traction,investment_ask=Decimal(str(ask)),investment_utilization=use,funding_round=rnd)
            if detail:
                for k,v in vals.items(): setattr(detail,k,v)
            else: s.add(DetailedPitch(startup_id=p.startup_id,**vals))
            s.commit(); st.success("Detailed pitch saved.")

def incubator_directory(s,u):
    page_header("Incubator discovery","Explore registered incubators and find the right ecosystem for your startup.")
    p=get_startup(s,u["id"])
    for inc in s.query(Incubator).all():
        with st.container(border=True):
            st.subheader(inc.incubator_name)
            st.write(inc.about or "No description provided.")
            st.caption(f"Domains: {inc.key_domains or 'Not specified'} | Location: {inc.location or 'Not specified'}")
            if inc.website: st.write(inc.website)
            if p:
                if st.button(f"Apply to {inc.incubator_name}",key=f"apply{inc.incubator_id}"):
                    exists=s.query(Application).filter_by(startup_id=p.startup_id,incubator_id=inc.incubator_id).first()
                    if exists: st.warning("You have already applied.")
                    else:
                        s.add(Application(startup_id=p.startup_id,incubator_id=inc.incubator_id))
                        s.commit(); st.success("Application submitted.")
    if not s.query(Incubator).count(): st.info("No incubators have registered yet.")

def applications_page(s,u):
    st.title("Incubator Applications")
    p=get_startup(s,u["id"])
    if not p: st.warning("Create your company profile first."); return
    rows=s.query(Application,Incubator).join(Incubator,Application.incubator_id==Incubator.incubator_id).filter(Application.startup_id==p.startup_id).all()
    if rows:
        st.dataframe([{"Incubator":i.incubator_name,"Applied":a.application_date,"Status":a.application_status,"Remarks":a.remarks} for a,i in rows],use_container_width=True)
    else: st.info("You have not applied to an incubator yet.")

def documents_page(s,u):
    st.title("Incubator Onboarding Documents")
    p=get_startup(s,u["id"])
    if not p: st.warning("Create your company profile first."); return
    incs=s.query(Incubator).all()
    if not incs: st.info("No incubators available yet."); return
    chosen=st.selectbox("Incubator",incs,format_func=lambda x:x.incubator_name)
    name=st.text_input("Document name")
    file=st.file_uploader("Upload document")
    if st.button("Upload document"):
        if not name.strip() or not file: st.error("Enter a document name and choose a file.")
        else:
            folder=os.path.join("uploads",str(p.startup_id)); os.makedirs(folder,exist_ok=True)
            safe=os.path.basename(file.name).replace(" ","_")
            path=os.path.join(folder,f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{safe}")
            with open(path,"wb") as f: f.write(file.getbuffer())
            s.add(OnboardingDocument(startup_id=p.startup_id,incubator_id=chosen.incubator_id,document_name=name,document_url=path,document_status="Uploaded"))
            s.commit(); st.success("Document uploaded.")
    docs=s.query(OnboardingDocument).filter_by(startup_id=p.startup_id).all()
    if docs: st.dataframe([{"Document":d.document_name,"Status":d.document_status,"Uploaded":d.uploaded_at} for d in docs],use_container_width=True)

def grants_page(s):
    st.title("Government Grants")
    grants=s.query(Grant).filter_by(grant_status="Active").all()
    if not grants: st.info("No grant records are available yet. Incubator/admin users can add verified scheme details to the database.")
    for g in grants:
        with st.container(border=True):
            st.subheader(g.grant_name)
            st.write(g.description or "")
            st.caption(f"Department: {g.department or 'Not specified'} | Amount: {g.grant_amount or 'Not specified'} | Deadline: {g.application_deadline or 'Not specified'}")
            st.write(g.eligibility_criteria or "")
            if g.application_link: st.link_button("Application details",g.application_link)

def investor_jobs_page(s,kind):
    if kind=="Investors":
        st.title("VC and Angel Investor Directory")
        rows=s.query(Investor).all()
        for x in rows:
            with st.container(border=True):
                st.subheader(x.investor_name); st.caption(x.investor_type)
                st.write(x.investment_themes or "")
                if x.contact_email: st.write(x.contact_email)
                if x.website: st.write(x.website)
        if not rows: st.info("No verified investor records have been added yet.")
    else:
        st.title("Job Openings")
        rows=s.query(Job).all()
        for x in rows:
            with st.container(border=True):
                st.subheader(x.role_title); st.caption(f"{x.company_name or ''} | {x.role_type or ''}")
                st.write(x.description or "")
                if x.application_link: st.link_button("Apply",x.application_link)
        if not rows: st.info("No job openings have been added yet.")

def incubator_profile_page(s,u):
    st.title("Incubator Information")
    p=get_incubator(s,u["id"])
    with st.form("incprofile"):
        name=st.text_input("Incubator name",p.incubator_name if p else "")
        about=st.text_area("About / brief history",p.about if p else "")
        domains=st.text_area("Key domains",p.key_domains if p else "")
        programs=st.text_area("Programs",p.programs if p else "")
        location=st.text_input("Location",p.location if p else "")
        website=st.text_input("Website",p.website if p else "")
        contact=st.text_input("Contact email",p.contact_email if p else u["email"])
        save=st.form_submit_button("Save incubator information")
    if save:
        if not name.strip(): st.error("Incubator name is required.")
        elif p:
            p.incubator_name=name; p.about=about; p.key_domains=domains; p.programs=programs
            p.location=location; p.website=website; p.contact_email=contact
            s.commit(); st.success("Incubator information updated.")
        else:
            s.add(Incubator(user_id=u["id"],incubator_name=name,about=about,key_domains=domains,
                programs=programs,location=location,website=website,contact_email=contact))
            s.commit(); st.success("Incubator profile created.")

def incubator_programs_page(s,inc):
    st.title("Programs and Cohorts")
    with st.form("newprogram"):
        name=st.text_input("Program name")
        cohort=st.text_input("Cohort")
        desc=st.text_area("Program description")
        opened=st.selectbox("Applications open?",["Yes","No"])
        add=st.form_submit_button("Add program")
    if add and name.strip():
        s.add(IncubatorProgram(incubator_id=inc.incubator_id,program_name=name,cohort=cohort,description=desc,application_open=opened))
        s.commit(); st.success("Program added.")
    rows=s.query(IncubatorProgram).filter_by(incubator_id=inc.incubator_id).all()
    if rows: st.dataframe([{"Program":x.program_name,"Cohort":x.cohort,"Applications open":x.application_open,"Description":x.description} for x in rows],use_container_width=True)

def incubator_applications_page(s,inc):
    st.title("Startup Applications")
    rows=s.query(Application,StartupProfile).join(StartupProfile,Application.startup_id==StartupProfile.startup_id).filter(Application.incubator_id==inc.incubator_id).all()
    for a,p in rows:
        with st.container(border=True):
            st.subheader(p.company_name)
            st.write(f"Applied: {a.application_date}")
            status=st.selectbox("Application status",["Pending","Under Review","Selected","Rejected"],index=["Pending","Under Review","Selected","Rejected"].index(a.application_status) if a.application_status in ["Pending","Under Review","Selected","Rejected"] else 0,key=f"status{a.application_id}")
            remarks=st.text_area("Review remarks",a.remarks or "",key=f"remarks{a.application_id}")
            if st.button("Update application",key=f"update{a.application_id}"):
                a.application_status=status; a.remarks=remarks; s.commit(); st.success("Application updated.")
    if not rows: st.info("No startup applications received yet.")

def incubator_mentor_page(s,inc):
    st.title("Mentor Onboarding and Connect Tracker")
    with st.form("mentoradd"):
        name=st.text_input("Mentor name"); domain=st.text_input("Mentor domain"); email=st.text_input("Mentor email")
        add=st.form_submit_button("Add mentor")
    if add and name.strip():
        s.add(Mentor(incubator_id=inc.incubator_id,mentor_name=name,domain=domain,email=email)); s.commit(); st.success("Mentor added.")
    mentors=s.query(Mentor).filter_by(incubator_id=inc.incubator_id).all()
    if mentors: st.dataframe([{"Mentor":m.mentor_name,"Domain":m.domain,"Email":m.email} for m in mentors],use_container_width=True)
    startups=s.query(StartupProfile).all()
    if mentors and startups:
        with st.form("mentormeeting"):
            startup=st.selectbox("Startup",startups,format_func=lambda x:x.company_name)
            mentor=st.selectbox("Mentor",mentors,format_func=lambda x:x.mentor_name)
            meetdate=st.date_input("Meeting date")
            link=st.text_input("Meeting link")
            discussion=st.text_area("Discussion summary")
            action=st.text_area("Action plan")
            save=st.form_submit_button("Save mentor meeting")
        if save:
            s.add(MentorMeeting(incubator_id=inc.incubator_id,startup_id=startup.startup_id,mentor_id=mentor.mentor_id,
                meeting_date=meetdate,meeting_link=link,discussion=discussion,action_plan=action)); s.commit(); st.success("Mentor meeting saved.")
    meetings=s.query(MentorMeeting).filter_by(incubator_id=inc.incubator_id).all()
    if meetings: st.dataframe([{"Date":m.meeting_date,"Startup ID":m.startup_id,"Mentor ID":m.mentor_id,"Status":m.status,"Action plan":m.action_plan} for m in meetings],use_container_width=True)

def incubator_investor_page(s,inc):
    st.title("Investor Connect and Tracker")
    startups=s.query(StartupProfile).all()
    if startups:
        with st.form("investmeeting"):
            startup=st.selectbox("Startup",startups,format_func=lambda x:x.company_name)
            investor=st.text_input("Investor name")
            d=st.date_input("Meeting date")
            link=st.text_input("Meeting link")
            discussion=st.text_area("Discussion summary")
            action=st.text_area("Follow-up action plan")
            save=st.form_submit_button("Save investor meeting")
        if save and investor.strip():
            s.add(InvestorMeeting(incubator_id=inc.incubator_id,startup_id=startup.startup_id,investor_name=investor,
                meeting_date=d,meeting_link=link,discussion=discussion,action_plan=action)); s.commit(); st.success("Investor meeting saved.")
    rows=s.query(InvestorMeeting).filter_by(incubator_id=inc.incubator_id).all()
    if rows: st.dataframe([{"Startup ID":x.startup_id,"Investor":x.investor_name,"Date":x.meeting_date,"Status":x.status,"Action plan":x.action_plan} for x in rows],use_container_width=True)

def incubator_resources_page(s,inc):
    st.title("Partners, Resources and Onboarding Documents")
    with st.form("resource"):
        name=st.text_input("Resource / partner name")
        typ=st.selectbox("Type",["Guideline","Template","Partner","Collaboration","Other"])
        url=st.text_input("Document or website URL")
        save=st.form_submit_button("Add resource")
    if save and name.strip():
        s.add(IncubatorResource(incubator_id=inc.incubator_id,resource_name=name,resource_type=typ,resource_url=url)); s.commit(); st.success("Resource added.")
    rows=s.query(IncubatorResource).filter_by(incubator_id=inc.incubator_id).all()
    if rows: st.dataframe([{"Name":x.resource_name,"Type":x.resource_type,"Link":x.resource_url} for x in rows],use_container_width=True)
    docs=s.query(OnboardingDocument).filter_by(incubator_id=inc.incubator_id).all()
    if docs: st.subheader("Startup submitted documents"); st.dataframe([{"Startup ID":d.startup_id,"Document":d.document_name,"Status":d.document_status,"Remarks":d.remarks} for d in docs],use_container_width=True)

def incubator_funding_page(s,inc):
    st.title("Funding and Traction Tracking")
    startups=s.query(StartupProfile).all()
    if startups:
        with st.form("traction"):
            startup=st.selectbox("Startup",startups,format_func=lambda x:x.company_name)
            funding=st.number_input("Funding received (₹)",min_value=0.0)
            revenue=st.number_input("Revenue (₹)",min_value=0.0)
            notes=st.text_area("Business growth notes")
            save=st.form_submit_button("Save tracking record")
        if save:
            s.add(FundingTraction(incubator_id=inc.incubator_id,startup_id=startup.startup_id,
                funding_amount=Decimal(str(funding)),revenue=Decimal(str(revenue)),growth_notes=notes)); s.commit(); st.success("Tracking record saved.")
    rows=s.query(FundingTraction).filter_by(incubator_id=inc.incubator_id).all()
    if rows: st.dataframe([{"Startup ID":x.startup_id,"Funding":x.funding_amount,"Revenue":x.revenue,"Growth":x.growth_notes} for x in rows],use_container_width=True)

def incubator_dashboard(s, u, inc):
    page_header("Incubator overview","Manage your startup pipeline, programmes and ecosystem relationships.")
    if not inc:
        st.markdown('<div class="hero"><div class="eyebrow">INCUBATOR WORKSPACE</div><h2>Your ecosystem starts here.</h2><p>Create your incubator profile to manage programmes, applications and startup support.</p></div>',unsafe_allow_html=True)
        st.info("Complete your incubator profile to activate the workspace.")
        return
    applications=s.query(Application).filter_by(incubator_id=inc.incubator_id).all()
    programs=s.query(IncubatorProgram).filter_by(incubator_id=inc.incubator_id).all()
    mentors=s.query(Mentor).filter_by(incubator_id=inc.incubator_id).all()
    docs=s.query(OnboardingDocument).filter_by(incubator_id=inc.incubator_id).all()
    startups=s.query(StartupProfile).all()
    st.markdown(f'<div class="hero"><div class="eyebrow">INCUBATOR WORKSPACE</div><h2>Welcome, {inc.incubator_name}.</h2><p>Track the pipeline, support founders and keep every programme moving.</p></div>',unsafe_allow_html=True)
    c1,c2,c3,c4=st.columns(4)
    c1.metric("Applications",len(applications))
    c2.metric("Programmes",len(programs))
    c3.metric("Mentors",len(mentors))
    c4.metric("Documents",len(docs))
    left,right=st.columns([1.15,.85],gap="large")
    with left:
        with st.container(border=True):
            st.subheader("Application pipeline")
            if applications:
                counts={}
                for a in applications: counts[a.application_status or "Pending"]=counts.get(a.application_status or "Pending",0)+1
                df=pd.DataFrame({"Stage":list(counts.keys()),"Startups":list(counts.values())})
                st.plotly_chart(px.bar(df,x="Stage",y="Startups",color="Stage",text="Startups"),use_container_width=True,config={"displayModeBar":False})
            else: st.info("New applications will appear here when startups apply to your programmes.")
    with right:
        with st.container(border=True):
            st.subheader("Portfolio snapshot")
            selected=[a for a in applications if (a.application_status or "").lower()=="selected"]
            st.metric("Selected startups",len(selected))
            st.metric("Registered startup profiles",len(startups))
            st.metric("Onboarding documents pending",sum(1 for d in docs if (d.document_status or "").lower() in ["pending","uploaded","under review"]))
    st.markdown("## Recent applications")
    if applications:
        startup_map={p.startup_id:p.company_name for p in startups}
        st.dataframe([{"Startup":startup_map.get(a.startup_id,"Startup"),"Applied":a.application_date.strftime("%d %b %Y") if a.application_date else "—","Status":a.application_status or "Pending","Remarks":a.remarks or "—"} for a in sorted(applications,key=lambda x:x.application_date or datetime.min,reverse=True)],use_container_width=True,hide_index=True)
    else: st.info("No applications received yet.")
    st.markdown("## Ecosystem operations")
    a,b,c=st.columns(3)
    with a:
        with st.container(border=True):
            st.markdown("### 📚 Programmes")
            st.caption(f"{len(programs)} programmes configured.")
            st.button("Manage programmes",key="inc_dash_programs",on_click=lambda:st.session_state.update({"incubator_nav":"Programs & Cohorts"}))
    with b:
        with st.container(border=True):
            st.markdown("### 🧑‍🏫 Mentors")
            st.caption(f"{len(mentors)} mentors onboarded.")
            st.button("Open mentor tracker",key="inc_dash_mentors",on_click=lambda:st.session_state.update({"incubator_nav":"Mentor Connect"}))
    with c:
        with st.container(border=True):
            st.markdown("### 📂 Applications")
            st.caption("Review founder submissions and update decisions.")
            st.button("Review applications",key="inc_dash_apps",on_click=lambda:st.session_state.update({"incubator_nav":"Startup Applications"}))

def main():
    u=current_user()
    if not u:
        login_page(); return
    role=u["role"].lower()
    with st.sidebar:
        st.markdown("<div class='brand-mark'><span class='brand-icon'>S</span><span>StartupSetu AI</span></div>", unsafe_allow_html=True)
        st.caption("STATE STARTUP ECOSYSTEM")
        st.markdown("---")
        st.caption("SIGNED IN AS")
        st.markdown(f"**{u['name']}**")
        st.markdown(f"<span class='status'>{role.title()} workspace</span>",unsafe_allow_html=True)
        if role=="startup":
            pages=["Dashboard","Company Details","Startup Pitch","Incubator Directory","My Applications","Onboarding Documents","Government Grants","Investors","Job Openings"]
            default="Dashboard"
            if "startup_nav" not in st.session_state: st.session_state.startup_nav=default
            if st.session_state.startup_nav not in pages: st.session_state.startup_nav=default
            choice=st.radio("NAVIGATION",pages,key="startup_nav")
        elif role=="incubator":
            pages=["Dashboard","Incubator Information","Programs & Cohorts","Startup Applications","Mentor Connect","Investor Connect","Partners & Documents","Funding & Traction"]
            default="Dashboard"
            if "incubator_nav" not in st.session_state: st.session_state.incubator_nav=default
            if st.session_state.incubator_nav not in pages: st.session_state.incubator_nav=default
            choice=st.radio("NAVIGATION",pages,key="incubator_nav")
        else:
            st.error("Unknown account role. Contact the system administrator.")
            return
        st.markdown("---")
        if st.button("↩  Sign out",use_container_width=True):
            st.session_state.clear(); st.rerun()
    try:
        with db() as s:
            if role=="startup":
                if choice=="Dashboard": startup_dashboard(s,u)
                elif choice=="Company Details": startup_profile_page(s,u)
                elif choice=="Startup Pitch": pitch_page(s,u)
                elif choice=="Incubator Directory": incubator_directory(s,u)
                elif choice=="My Applications": applications_page(s,u)
                elif choice=="Onboarding Documents": documents_page(s,u)
                elif choice=="Government Grants": grants_page(s)
                elif choice=="Investors": investor_jobs_page(s,"Investors")
                elif choice=="Job Openings": investor_jobs_page(s,"Jobs")
            else:
                inc=get_incubator(s,u["id"])
                if choice=="Dashboard": incubator_dashboard(s,u,inc)
                elif choice=="Incubator Information": incubator_profile_page(s,u)
                elif not inc: st.warning("Please create your incubator profile first.")
                elif choice=="Programs & Cohorts": incubator_programs_page(s,inc)
                elif choice=="Startup Applications": incubator_applications_page(s,inc)
                elif choice=="Mentor Connect": incubator_mentor_page(s,inc)
                elif choice=="Investor Connect": incubator_investor_page(s,inc)
                elif choice=="Partners & Documents": incubator_resources_page(s,inc)
                elif choice=="Funding & Traction": incubator_funding_page(s,inc)
    except Exception as e:
        st.error("A database operation failed. Check the database connection and table permissions.")
        st.exception(e)

if __name__=="__main__":
    main()