import os
import json
import re
import time
import secrets
import string
import smtplib
from email.message import EmailMessage
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from datetime import datetime, date
from decimal import Decimal
from textwrap import dedent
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
                   initial_sidebar_state="collapsed")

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
.stButton>button,.stFormSubmitButton>button{border-radius:9px!important;border:1px solid #1d56c7!important;background:#2463eb!important;color:#fff!important;font-weight:800!important;padding:.55rem 1rem}
.stButton>button *, .stFormSubmitButton>button *{color:#fff!important;opacity:1!important}
.stButton>button:hover,.stFormSubmitButton>button:hover{background:#164cbe!important;color:#fff!important;border:1px solid #164cbe!important}
.stButton>button:focus,.stFormSubmitButton>button:focus{color:#fff!important;box-shadow:0 0 0 .2rem #2463eb35!important}
/* Workspace selection: keep both action labels clearly readable on every theme. */
[data-testid="stMain"] [data-testid="stButton"] button,
[data-testid="stMain"] [data-testid="stButton"] button p,
[data-testid="stMain"] [data-testid="stButton"] button span{color:#fff!important;opacity:1!important}
[data-testid="stMain"] [data-testid="stButton"] button{background:linear-gradient(110deg,#1768d8,#174b91)!important;border:1px solid #347ce0!important;min-height:44px!important}
[data-testid="stMain"] [data-testid="stButton"] button:hover{background:linear-gradient(110deg,#0f55b8,#123b70)!important}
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

/* Role-branded sidebar and true button-style page controls */
[data-testid="stSidebar"]{background:linear-gradient(165deg,#07162f 0%,#0d2a54 62%,#12447d 100%)!important}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p{color:#dceaff!important}
[data-testid="stSidebar"] [data-testid="stButton"] button{
 width:100%;min-height:43px!important;margin:3px 0!important;padding:9px 12px!important;
 border:1px solid #ffffff22!important;border-radius:11px!important;
 background:#ffffff0b!important;color:#eaf2ff!important;text-align:left!important;
 font-weight:650!important;box-shadow:none!important;transition:all .18s ease!important
}
[data-testid="stSidebar"] [data-testid="stButton"] button:hover{
 background:#ffffff1c!important;border-color:#8abaff!important;transform:translateX(2px)!important
}
[data-testid="stSidebar"] [data-testid="stButton"] button[kind="primary"]{
 background:linear-gradient(100deg,#0875ed,#20a0f4)!important;
 border-color:#8bc8ff!important;color:#fff!important;box-shadow:0 7px 18px #061a3d55!important
}
.sidebar-brand{display:flex;align-items:center;gap:11px;padding:9px 4px 15px;border-bottom:1px solid #ffffff2a;margin-bottom:13px}
.sidebar-logo{width:46px;height:46px;display:grid;place-items:center;border-radius:14px;background:linear-gradient(145deg,#168bff,#55d4f2);font-size:25px;box-shadow:0 8px 20px #0003}
.sidebar-brand-name{font-size:1.02rem;font-weight:850;color:#fff;line-height:1.2}
.sidebar-brand-sub{font-size:.68rem;letter-spacing:.18em;color:#8fe5ee;font-weight:800;margin-top:4px}
.sidebar-role{padding:11px 12px;border:1px solid #ffffff24;background:#ffffff0d;border-radius:13px;margin:8px 0 14px;color:#e9f4ff;font-weight:750}
.sidebar-section{font-size:.68rem;letter-spacing:.14em;color:#9dbce2;font-weight:850;margin:12px 2px 7px}
.profile-guidance{padding:13px 16px;background:#eaf3ff;border:1px solid #c9ddf8;border-radius:12px;margin:10px 0 18px;color:#29476e;line-height:1.55}
.profile-guidance strong{display:block;color:#174b91;margin-bottom:3px}
.profile-section{padding:17px 18px;background:#fff;border:1px solid #dce6f2;border-radius:15px;margin:12px 0;box-shadow:0 5px 16px #17365d0a}
.profile-section h3{margin-top:0!important}
[data-testid="stSidebar"] [data-testid="stRadio"]{display:none!important}
.workspace-page-heading{padding:4px 0 18px;margin-bottom:18px;border-bottom:1px solid #dce5f0}
.workspace-page-kicker{font-size:.7rem;letter-spacing:.14em;font-weight:850;color:#2670c9;margin-bottom:7px}
.workspace-page-heading h1{margin:0 0 5px!important;color:#142b4c!important;font-size:2rem!important}
.workspace-page-heading p{margin:0;color:#52647d!important;font-size:1rem!important;line-height:1.55}
@media(max-width:700px){.workspace-page-heading h1{font-size:1.55rem!important}}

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
.account-top{max-width:760px;margin:4.5rem auto 1.5rem;padding:30px 34px;background:linear-gradient(120deg,#102a56,#174b83);border-radius:20px;color:#fff;box-shadow:0 18px 42px #102a5625}
.account-top h1{color:#fff!important;font-size:2rem!important;margin:12px 0 8px}
.account-top p{color:#e5efff!important;font-size:1rem}
.account-top .site-kicker{color:#8ce4dc!important}
.account-nav{display:flex;align-items:center;justify-content:space-between;gap:18px;width:100%;margin-bottom:24px}
.account-back{display:inline-flex;align-items:center;color:#fff!important;text-decoration:none!important;font-weight:800;margin:0;padding:9px 13px;border:1px solid #ffffff55;border-radius:10px;background:#ffffff12;transition:background .2s,transform .2s}
.account-back:hover{color:#fff!important;background:#ffffff25;transform:translateY(-2px)}
@media(max-width:520px){.account-nav{gap:8px}.account-back{font-size:.82rem;padding:8px 9px}}
[data-testid="stMain"] [data-testid="stTabs"]{max-width:760px;margin:0 auto}
[data-testid="stMain"] [data-testid="stTabs"] [data-testid="stForm"]{max-width:760px;margin:0 auto}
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


/* Final high-specificity override for Streamlit form submit labels. */
[data-testid="stMain"] [data-testid="stFormSubmitButton"] button,
[data-testid="stMain"] [data-testid="stFormSubmitButton"] button *,
[data-testid="stMain"] .stFormSubmitButton button,
[data-testid="stMain"] .stFormSubmitButton button *,
[data-testid="stMain"] button[kind="primary"],
[data-testid="stMain"] button[kind="primary"] *{
    background-color:#174f9b!important;
    color:#ffffff!important;
    -webkit-text-fill-color:#ffffff!important;
    opacity:1!important;
    font-weight:800!important;
}
[data-testid="stMain"] [data-testid="stFormSubmitButton"] button,
[data-testid="stMain"] .stFormSubmitButton button,
[data-testid="stMain"] button[kind="primary"]{
    border:1px solid #174f9b!important;
    border-radius:10px!important;
    min-height:46px!important;
}
[data-testid="stMain"] [data-testid="stFormSubmitButton"] button:hover,
[data-testid="stMain"] .stFormSubmitButton button:hover,
[data-testid="stMain"] button[kind="primary"]:hover{
    background:#103d79!important;
    border-color:#103d79!important;
}

/* Dashboard consistency, accessible contrast and tidy profile form */
[data-testid="stMain"] .stAlert,[data-testid="stMain"] [data-testid="stAlert"]{
 background:#eef5ff!important;border:1px solid #c9dcf8!important;border-radius:12px!important;color:#19375f!important
}
[data-testid="stMain"] .stAlert p,[data-testid="stMain"] [data-testid="stAlert"] p,
[data-testid="stMain"] .stAlert span,[data-testid="stMain"] [data-testid="stAlert"] span{
 color:#19375f!important;opacity:1!important;font-weight:550!important
}
[data-testid="stMain"] [data-testid="stMetric"]{background:linear-gradient(180deg,#fff,#f8fbff)!important;border:1px solid #dce7f5!important;border-radius:16px!important;box-shadow:0 7px 20px #17345d0b!important}
[data-testid="stMain"] [data-testid="stVerticalBlockBorderWrapper"]{background:#fff!important;border:1px solid #dce6f2!important;box-shadow:0 6px 18px #17345d0a!important}
[data-testid="stMain"] [data-testid="stProgressBar"]>div{background:#e5edf8!important;border-radius:20px!important}
[data-testid="stMain"] [data-testid="stProgressBar"]>div>div{background:#2463eb!important;border-radius:20px!important}
[data-testid="stMain"] [data-testid="stDataFrame"]{background:#fff!important}
.profile-guidance{display:flex;flex-direction:column;gap:5px;padding:15px 18px;margin:0 0 18px;background:#eaf3ff;border:1px solid #cbdff8;border-left:4px solid #2463eb;border-radius:12px;color:#19375f}
.profile-guidance strong{color:#12366b;font-size:.95rem}
.profile-guidance span{color:#405a79;line-height:1.55}
[data-testid="stMain"] [data-testid="stForm"] h3{margin-top:10px;padding-bottom:8px;border-bottom:1px solid #e6edf6}
[data-testid="stSidebar"] [data-testid="stRadio"] label{min-height:46px!important;padding:10px 14px!important;border-radius:11px!important;font-size:.94rem!important}
[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked){background:linear-gradient(100deg,#1768dc,#2589ed)!important;border:1px solid #70b6ff!important;box-shadow:0 5px 14px #061a3d44!important}
[data-testid="stSidebar"] [data-testid="stRadio"] label p{color:#f3f7ff!important}

/* Dashboard visual system: bright cards, consistent contrast and clear hierarchy */
.dashboard-welcome{position:relative;display:flex;align-items:center;justify-content:space-between;gap:24px;overflow:hidden;min-height:150px;padding:25px 30px;margin:0 0 20px;border-radius:20px;background:#174b91;box-shadow:0 14px 32px #102a5625;color:#fff}

/* Startup dashboard: one consistent blue colour throughout */
body:has(.dashboard-welcome) .dashboard-welcome{background:#174b91!important}
body:has(.dashboard-welcome) .dashboard-kicker,
body:has(.dashboard-welcome) .welcome-next span{color:#d9eaff!important}
body:has(.dashboard-welcome) .stat-blue,
body:has(.dashboard-welcome) .stat-purple,
body:has(.dashboard-welcome) .stat-green,
body:has(.dashboard-welcome) .stat-amber{
 background:#fff!important;border-color:#c9dcf8!important
}
body:has(.dashboard-welcome) .stat-blue .stat-symbol,
body:has(.dashboard-welcome) .stat-purple .stat-symbol,
body:has(.dashboard-welcome) .stat-green .stat-symbol,
body:has(.dashboard-welcome) .stat-amber .stat-symbol,
body:has(.dashboard-welcome) .quick-blue,
body:has(.dashboard-welcome) .quick-purple,
body:has(.dashboard-welcome) .quick-green,
body:has(.dashboard-welcome) .empty-icon{
 background:#e6f1ff!important;color:#2463eb!important
}
body:has(.dashboard-welcome) .readiness-mark.done,
body:has(.dashboard-welcome) .readiness-mark.todo{
 background:#e6f1ff!important;color:#2463eb!important
}
body:has(.dashboard-welcome) [data-testid="stProgressBar"]>div>div{
 background:#2463eb!important
}
body:has(.dashboard-welcome) .dashboard-section-title>span,
body:has(.dashboard-welcome) .completion-number,
body:has(.dashboard-welcome) .portfolio-number{color:#2463eb!important}

.dashboard-welcome>div:first-child{position:relative;z-index:2;max-width:65%}
.dashboard-welcome h2{color:#fff!important;font-size:1.65rem!important;margin:3px 0 8px!important}
.dashboard-welcome p{color:#e7f1ff!important;line-height:1.55;margin:0!important;max-width:650px}
.dashboard-kicker{font-size:.68rem;letter-spacing:.16em;font-weight:850;color:#a9e8ff;margin-bottom:8px}
.welcome-next{z-index:2;display:flex;flex-direction:column;gap:7px;min-width:210px;padding:13px 17px;border-left:1px solid #ffffff55}
.welcome-next span{font-size:.65rem;letter-spacing:.13em;color:#b9dcff;font-weight:800;margin-bottom:3px}
.welcome-next b{font-size:.82rem;color:#fff;font-weight:650}
.welcome-orbit{position:absolute;right:26px;bottom:-27px;font-size:7.5rem;opacity:.15;transform:rotate(-13deg);pointer-events:none}
.dash-stat{position:relative;min-height:112px;padding:17px 18px;border:1px solid #dce7f5;border-radius:16px;background:#fff;box-shadow:0 7px 20px #17345d0b;overflow:hidden}
.dash-stat small{display:block;font-size:.66rem;letter-spacing:.1em;font-weight:850;color:#536781;margin:0 0 8px}
.dash-stat strong{display:block;font-family:'Manrope',sans-serif;font-size:1.55rem;line-height:1.2;font-weight:850;color:#142b4c}
.dash-stat em{display:block;font-size:.76rem;font-style:normal;color:#60728a;margin-top:5px}
.stat-symbol{float:right;display:flex;align-items:center;justify-content:center;width:38px;height:38px;border-radius:12px;font-size:1.2rem;font-weight:800}
.stat-blue,.stat-purple,.stat-green,.stat-amber{background:#fff;border-color:#c9dcf8}
.stat-blue .stat-symbol,.stat-purple .stat-symbol,.stat-green .stat-symbol,.stat-amber .stat-symbol{background:#e6f1ff;color:#2463eb}
.dashboard-section-title{display:flex;align-items:baseline;gap:10px;margin:25px 0 12px;flex-wrap:wrap}
.dashboard-section-title>span{font-size:.68rem;font-weight:850;color:#2463eb;letter-spacing:.1em}
.dashboard-section-title h3{font-size:1.12rem!important;margin:0!important;color:#142b4c!important}
.dashboard-section-title p{font-size:.82rem;margin:0 0 0 4px;color:#63748b!important}
[data-testid="stMain"] [data-testid="stVerticalBlockBorderWrapper"]{background:#fff!important;border:1px solid #dce6f2!important;border-radius:17px!important;box-shadow:0 7px 22px #18345b0a!important;padding:14px!important}
[data-testid="stMain"] [data-testid="stAlert"]{background:#edf5ff!important;border:1px solid #cbdff8!important;border-radius:12px!important}
[data-testid="stMain"] [data-testid="stAlert"] *{color:#19375f!important;opacity:1!important}
[data-testid="stMain"] [data-testid="stAlert"] svg{fill:#2463eb!important}
[data-testid="stMain"] [data-testid="stProgressBar"]{margin:8px 0 15px}
[data-testid="stMain"] [data-testid="stProgressBar"]>div{background:#e7eef8!important;border-radius:20px!important}
[data-testid="stMain"] [data-testid="stProgressBar"]>div>div{background:linear-gradient(90deg,#2463eb,#38a4dc)!important;border-radius:20px!important}
.completion-number{text-align:right;color:#2463eb;font-weight:850;font-size:.8rem;padding-top:6px}
.readiness-row{display:flex;align-items:center;gap:11px;padding:11px 2px;border-top:1px solid #edf1f6}
.readiness-mark{flex:0 0 25px;width:25px;height:25px;display:flex;align-items:center;justify-content:center;border-radius:50%;font-weight:850}
.readiness-mark.done{background:#dcf7e9;color:#11834f}.readiness-mark.todo{background:#eef3fa;color:#73839a}
.readiness-row b{display:block;color:#203653;font-size:.86rem}.readiness-row small{display:block;color:#687b94;font-size:.74rem;margin-top:2px}
.readiness-state{margin-left:auto;font-size:.7rem;font-weight:750;color:#718096}
.empty-state{display:flex;flex-direction:column;align-items:center;text-align:center;padding:24px 14px;color:#243b5a}
.empty-icon{display:flex;align-items:center;justify-content:center;width:48px;height:48px;border-radius:15px;background:#eaf2ff;color:#2463eb;font-size:1.5rem;margin-bottom:10px}
.empty-state b{font-size:.95rem;color:#203653}.empty-state p{font-size:.78rem;color:#687b94!important;max-width:260px;margin:6px 0 12px}
.dashboard-note{padding:15px 18px;border:1px solid #dce7f5;border-radius:13px;background:#f8fbff;color:#526781;font-size:.86rem}
.dashboard-note b{color:#18365f}
.quick-icon{display:flex;align-items:center;justify-content:center;width:44px;height:44px;border-radius:13px;font-size:1.35rem;font-weight:800;margin-bottom:10px}
.quick-blue{background:#e6f1ff;color:#2463eb}.quick-purple{background:#f0eaff;color:#7545d6}.quick-green{background:#e3f8ed;color:#15945d}
[data-testid="stMain"] h4{font-family:'Manrope',sans-serif;color:#18365f!important;font-size:.98rem!important;margin:0 0 5px!important}
[data-testid="stMain"] .stDataFrame{background:#fff!important}
.portfolio-number{font-family:'Manrope',sans-serif;font-size:3rem;font-weight:850;color:#2463eb;line-height:1.1;padding:15px 0 4px}
.portfolio-number small{display:block;font-family:'DM Sans',sans-serif;font-size:.8rem;font-weight:650;color:#62748c}
.portfolio-line{height:1px;background:#e7edf5;margin:13px 0}
.portfolio-facts{display:flex;flex-direction:column;gap:10px;color:#60728a;font-size:.8rem}
.portfolio-facts span{display:flex;justify-content:space-between;gap:10px}
.portfolio-facts b{color:#1d3657}
@media(max-width:900px){.dashboard-welcome{align-items:flex-start;flex-direction:column;padding:22px}.dashboard-welcome>div:first-child{max-width:100%}.welcome-next{border-left:0;border-top:1px solid #ffffff55;padding:12px 0 0;width:100%}.welcome-orbit{font-size:5rem;right:15px}.dashboard-section-title p{width:100%;margin-left:0}}

/* FINAL ACCESSIBILITY PASS: prevent dark alert bars and low-contrast text. */
[data-testid="stMain"] [data-testid="stAlert"],
[data-testid="stMain"] [data-testid="stAlertContent"],
[data-testid="stMain"] [role="alert"],
[data-testid="stMain"] .stAlert,
[data-testid="stMain"] .stAlertContainer {
    background:#eef5ff!important;
    background-color:#eef5ff!important;
    color:#19375f!important;
    border:1px solid #c9dcf4!important;
    border-radius:12px!important;
    opacity:1!important;
    filter:none!important;
}
[data-testid="stMain"] [data-testid="stAlert"] *,
[data-testid="stMain"] [data-testid="stAlertContent"] *,
[data-testid="stMain"] [role="alert"] *,
[data-testid="stMain"] .stAlert *,
[data-testid="stMain"] .stAlertContainer * {
    color:#19375f!important;
    -webkit-text-fill-color:#19375f!important;
    opacity:1!important;
    text-shadow:none!important;
    filter:none!important;
}
[data-testid="stMain"] [data-testid="stAlert"] svg,
[data-testid="stMain"] [role="alert"] svg {color:#2463eb!important;fill:#2463eb!important}
[data-testid="stMain"] [data-testid="stMarkdownContainer"] p,
[data-testid="stMain"] [data-testid="stMarkdownContainer"] li,
[data-testid="stMain"] [data-testid="stMarkdownContainer"] span {
    color:#40536d;
    opacity:1!important;
}
[data-testid="stMain"] .workspace-page-heading h1,
[data-testid="stMain"] .workspace-page-heading p,
[data-testid="stMain"] .workspace-page-heading .workspace-page-kicker {
    opacity:1!important;
    text-shadow:none!important;
}
[data-testid="stMain"] .profile-guidance,
[data-testid="stMain"] .profile-guidance *,
[data-testid="stMain"] .dashboard-note,
[data-testid="stMain"] .dashboard-note * {
    opacity:1!important;
    -webkit-text-fill-color:currentColor!important;
}
[data-testid="stMain"] [data-testid="stNotification"] {
    background:#eef5ff!important;
    color:#19375f!important;
}
[data-testid="stMain"] [data-testid="stNotification"] * {
    color:#19375f!important;
    opacity:1!important;
}


/* PRAGYAN AI BRAND SYSTEM: shared by Startup and Incubator workspaces */
:root{
 --brand-purple:#160b3d;--brand-purple-2:#28105c;--brand-orange:#ff4b12;
 --brand-orange-2:#ff762e;--brand-cream:#fffaf4;--brand-ink:#211747;
 --brand-muted:#655d78;--brand-line:#eadfd8;--brand-panel:#ffffff;
}
html,body,[class*="css"],.stApp{font-family:'DM Sans',sans-serif!important}
.stApp,[data-testid="stAppViewContainer"],[data-testid="stMain"]{
 background:var(--brand-cream)!important;color:var(--brand-ink)!important
}
[data-testid="stMain"] .block-container{background:transparent!important}
[data-testid="stMain"] h1,[data-testid="stMain"] h2,[data-testid="stMain"] h3,
[data-testid="stMain"] h4,[data-testid="stMain"] [data-testid="stMarkdownContainer"] strong{
 color:var(--brand-purple)!important
}
[data-testid="stMain"] p,[data-testid="stMain"] li,[data-testid="stMain"] label,
[data-testid="stMain"] .stCaption,[data-testid="stMain"] small{
 color:var(--brand-muted)!important;opacity:1!important
}
[data-testid="stMain"] [data-testid="stAlert"],
[data-testid="stMain"] [data-testid="stNotification"],
[data-testid="stMain"] [data-testid="stExpander"],
[data-testid="stMain"] [data-testid="stVerticalBlockBorderWrapper"],
[data-testid="stMain"] [data-testid="stForm"],
[data-testid="stMain"] [data-testid="stMetric"]{
 background:#fff!important;color:var(--brand-ink)!important;
 border:1px solid var(--brand-line)!important;border-radius:15px!important;
 box-shadow:0 5px 18px #160b3d0c!important
}
[data-testid="stMain"] [data-testid="stAlert"] *,
[data-testid="stMain"] [data-testid="stNotification"] *{
 color:var(--brand-ink)!important;opacity:1!important
}
[data-testid="stMain"] [data-testid="stMetricLabel"] *,
[data-testid="stMain"] [data-testid="stMetricValue"] *{opacity:1!important}
[data-testid="stMain"] [data-testid="stMetricValue"] *{color:var(--brand-purple)!important}
[data-testid="stMain"] input,[data-testid="stMain"] textarea,
[data-testid="stMain"] [data-baseweb="select"]>div,
[data-testid="stMain"] [data-baseweb="input"]>div{
 background:#fff!important;color:var(--brand-ink)!important;
 border:1px solid #d8cbdc!important;border-radius:10px!important
}
[data-testid="stMain"] input::placeholder,[data-testid="stMain"] textarea::placeholder{
 color:#81788f!important;opacity:1!important
}
[data-testid="stSidebar"]{
 background:linear-gradient(180deg,#10072e 0%,#1c0d49 65%,#2a1058 100%)!important;
 border-right:1px solid #3b2866!important
}
[data-testid="stSidebar"] *{color:#fff!important;opacity:1!important}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p{color:#f7efff!important}
[data-testid="stSidebar"] [data-testid="stButton"] button{
 background:#ffffff0c!important;color:#fff!important;border:1px solid #ffffff35!important;
 border-radius:11px!important;min-height:43px!important;font-weight:700!important
}
[data-testid="stSidebar"] [data-testid="stButton"] button:hover{
 background:#ffffff20!important;border-color:var(--brand-orange)!important
}
[data-testid="stSidebar"] [data-testid="stButton"] button[kind="primary"]{
 background:linear-gradient(100deg,var(--brand-orange),#ff762e)!important;
 color:#fff!important;border-color:#ff9a69!important;box-shadow:0 7px 18px #08021f66!important
}
[data-testid="stMain"] .stButton>button,[data-testid="stMain"] .stFormSubmitButton>button{
 background:linear-gradient(105deg,var(--brand-orange),#ff762e)!important;
 border:1px solid var(--brand-orange)!important;color:#fff!important;
 border-radius:10px!important;font-weight:800!important
}
[data-testid="stMain"] .stButton>button *,[data-testid="stMain"] .stFormSubmitButton>button *{
 color:#fff!important;opacity:1!important
}
[data-testid="stMain"] .stButton>button:hover,[data-testid="stMain"] .stFormSubmitButton>button:hover{
 background:var(--brand-purple)!important;border-color:var(--brand-purple)!important
}
.hero,[data-testid="stMain"] .hero{
 background:linear-gradient(112deg,#160b3d 0%,#28105c 68%,#4b1b75 100%)!important;
 border:1px solid #4c327a!important;box-shadow:0 12px 30px #160b3d20!important
}
[data-testid="stMain"] .hero h1,[data-testid="stMain"] .hero h2,
[data-testid="stMain"] .hero h3,[data-testid="stMain"] .hero p,
[data-testid="stMain"] .hero .eyebrow{color:#fff!important;opacity:1!important}
[data-testid="stMain"] .hero strong,.hero strong{color:#ff7a42!important}
.workspace-page-heading{border-bottom:1px solid var(--brand-line)!important}
.workspace-page-kicker,.section-kicker{color:#d94a1b!important}
.status{background:#fff0e8!important;color:#a8330b!important;border:1px solid #ffd0ba!important}
hr{border-color:var(--brand-line)!important}

/* Authentication screen: align with the navy/blue/cyan profile design. */
[data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel){gap:24px!important;align-items:stretch!important;max-width:1380px!important;margin:0 auto!important}
[data-testid="stMain"] .auth-brand-panel{
 min-height:650px!important;padding:clamp(28px,4vw,54px)!important;
 background:radial-gradient(circle at 90% 8%,#2789e8 0,transparent 32%),radial-gradient(circle at 10% 95%,#087f9d 0,transparent 34%),linear-gradient(145deg,#082653 0%,#124b91 58%,#087f9d 100%)!important;
 border:1px solid #2b78bd!important;border-radius:24px!important;box-shadow:0 20px 48px #08265330!important
}
[data-testid="stMain"] .auth-brand-copy h2{color:#fff!important;-webkit-text-fill-color:#fff!important}
[data-testid="stMain"] .auth-brand-copy h2 em{color:#79e4f4!important;-webkit-text-fill-color:#79e4f4!important}
[data-testid="stMain"] .auth-brand-panel .auth-brand-copy p,
[data-testid="stMain"] .auth-brand-panel .auth-feature strong,
[data-testid="stMain"] .auth-brand-panel .auth-feature small,
[data-testid="stMain"] .auth-brand-panel .auth-brand-foot{opacity:1!important;visibility:visible!important}
[data-testid="stMain"] .auth-feature-icon{background:#ffffff18!important;border:1px solid #ffffff50!important;color:#fff!important}
[data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel)>[data-testid="column"]:nth-child(2){
 background:linear-gradient(155deg,#fff,#f3f8ff)!important;border:1px solid #cbdcf1!important;border-radius:24px!important;
 padding:clamp(20px,3vw,38px)!important;box-shadow:0 18px 44px #102a5618!important
}
[data-testid="stMain"] .auth-nav a{color:#155da5!important;background:#f2f7ff!important;border:1px solid #c7dcf5!important;box-shadow:0 5px 14px #123b7010!important}
[data-testid="stMain"] .auth-nav a:hover{color:#fff!important;background:#155da5!important;border-color:#55c8e8!important}
[data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) h1,
[data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) h2,
[data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) h3,
[data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) h4,
[data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) label,
[data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) label p{
 color:#173b69!important;-webkit-text-fill-color:#173b69!important;opacity:1!important
}
[data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) p,
[data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) small{color:#425b78!important;-webkit-text-fill-color:#425b78!important;opacity:1!important}
[data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) input{
 background:#fff!important;color:#173b69!important;-webkit-text-fill-color:#173b69!important;border:1.5px solid #b8cde6!important;border-radius:10px!important;min-height:48px!important
}
[data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) input::placeholder{color:#7188a4!important;-webkit-text-fill-color:#7188a4!important;opacity:1!important}
[data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) [data-testid="stTabs"] button{color:#244c7b!important;-webkit-text-fill-color:#244c7b!important;font-weight:800!important}
[data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) [data-testid="stTabs"] button[aria-selected="true"],
[data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) [data-testid="stTabs"] button[aria-selected="true"] *{color:#087fba!important;-webkit-text-fill-color:#087fba!important;border-bottom-color:#087fba!important}
[data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) .stButton>button,
[data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) .stFormSubmitButton>button{
 background:linear-gradient(105deg,#124b91,#087f9d)!important;color:#fff!important;border:1px solid #087fba!important;border-radius:11px!important;
 min-height:48px!important;font-weight:850!important;box-shadow:0 7px 16px #124b9128!important
}
[data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) .stButton>button *,
[data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) .stFormSubmitButton>button *{color:#fff!important;-webkit-text-fill-color:#fff!important}
[data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) .stButton>button:hover,
[data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) .stFormSubmitButton>button:hover{background:linear-gradient(105deg,#087f9d,#124b91)!important;border-color:#55c8e8!important}
[data-testid="stMain"] .captcha-code{color:#123b70!important;-webkit-text-fill-color:#123b70!important;background:#eaf4ff!important;border:1px dashed #7aa6d5!important}
[data-testid="stMain"] .auth-rule{color:#244c7b!important;background:#eef6ff!important;border-color:#cbdff5!important}
@media(max-width:900px){[data-testid="stMain"] .auth-brand-panel{min-height:360px!important}[data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel)>[data-testid="column"]:nth-child(2){padding:20px!important}}


/* FINAL DASHBOARD READABILITY FIX: apply to both Startup and Incubator views. */
[data-testid="stMain"] .workspace-page-heading h1{
 color:#142b4c!important;-webkit-text-fill-color:#142b4c!important;opacity:1!important
}
[data-testid="stMain"] .workspace-page-heading p{
 color:#52647d!important;-webkit-text-fill-color:#52647d!important;opacity:1!important
}
[data-testid="stMain"] .dashboard-welcome,
[data-testid="stMain"] .dashboard-welcome *{
 opacity:1!important;visibility:visible!important
}
[data-testid="stMain"] .dashboard-welcome .dashboard-kicker,
[data-testid="stMain"] .dashboard-welcome .welcome-next span{
 color:#d9f2ff!important;-webkit-text-fill-color:#d9f2ff!important;font-weight:850!important
}
[data-testid="stMain"] .dashboard-welcome h2,
[data-testid="stMain"] .dashboard-welcome h2 *,
[data-testid="stMain"] .dashboard-welcome p,
[data-testid="stMain"] .dashboard-welcome p *,
[data-testid="stMain"] .dashboard-welcome .welcome-next b{
 color:#ffffff!important;-webkit-text-fill-color:#ffffff!important;opacity:1!important
}
[data-testid="stMain"] .dashboard-welcome h2{font-weight:850!important;text-shadow:none!important}
[data-testid="stMain"] .dashboard-welcome p{font-weight:550!important;line-height:1.65!important}
[data-testid="stMain"] .dash-stat,
[data-testid="stMain"] .dash-stat *{
 opacity:1!important;visibility:visible!important
}
[data-testid="stMain"] .dash-stat small{
 color:#405675!important;-webkit-text-fill-color:#405675!important;font-weight:850!important
}
[data-testid="stMain"] .dash-stat strong{
 color:#142b4c!important;-webkit-text-fill-color:#142b4c!important;font-weight:850!important
}
[data-testid="stMain"] .dash-stat em{
 color:#52647d!important;-webkit-text-fill-color:#52647d!important;font-style:normal!important
}



/* Role-based top navigation. The old sidebar is no longer used. */
section[data-testid="stSidebar"], [data-testid="collapsedControl"]{display:none!important}
[data-testid="stAppViewContainer"] [data-testid="stMain"]{margin-left:0!important}
.workspace-topbar{
 display:flex;align-items:center;justify-content:space-between;gap:16px;
 padding:14px 18px;margin:0 0 12px;border:1px solid #dbe6f3;border-radius:15px;
 background:linear-gradient(110deg,#102a56 0%,#174b91 65%,#087eae 100%);
 box-shadow:0 8px 22px #102a5618;color:#fff
}
.workspace-topbar-brand{display:flex;align-items:center;gap:12px}
.workspace-topbar-logo{display:grid;place-items:center;width:42px;height:42px;border-radius:12px;background:linear-gradient(145deg,#168bff,#55d4f2);font-size:23px}
.workspace-topbar-name{font-size:1.05rem;font-weight:850;color:#fff;line-height:1.2}
.workspace-topbar-sub{font-size:.65rem;letter-spacing:.16em;color:#bcecff;font-weight:800;margin-top:3px}
.workspace-topbar-account{text-align:right;color:#fff;font-size:.86rem}
.workspace-topbar-account strong{color:#fff}
[data-testid="stMain"] [data-testid="stRadio"] [role="radiogroup"]{
 display:flex;flex-wrap:wrap;gap:7px;padding:10px 12px;margin:0 0 20px;
 border:1px solid #dce6f2;border-radius:13px;background:#fff;
 box-shadow:0 4px 14px #17365d0a
}
[data-testid="stMain"] [data-testid="stRadio"] [role="radiogroup"] label{
 display:flex;align-items:center;min-height:38px;padding:7px 12px!important;
 border:1px solid #dce6f2;border-radius:9px!important;background:#f7faff;
 color:#29476e!important;font-weight:700!important
}
[data-testid="stMain"] [data-testid="stRadio"] [role="radiogroup"] label:has(input:checked){
 background:linear-gradient(100deg,#1768dc,#2589ed)!important;
 border-color:#70b6ff!important;color:#fff!important;box-shadow:0 4px 10px #1768dc24
}
[data-testid="stMain"] [data-testid="stRadio"] [role="radiogroup"] label p{color:inherit!important}
@media(max-width:700px){
 .workspace-topbar{align-items:flex-start;padding:12px;gap:8px}
 .workspace-topbar-account{font-size:.76rem}
 [data-testid="stMain"] [data-testid="stRadio"] [role="radiogroup"]{gap:5px;padding:8px}
 [data-testid="stMain"] [data-testid="stRadio"] [role="radiogroup"] label{padding:6px 9px!important}
}

.st-key-workspace_navigation [data-testid="stButton"] > button, .st-key-workspace_navigation [data-testid="stButton"] > button:hover, .st-key-workspace_navigation [data-testid="stButton"] > button:focus, .st-key-workspace_navigation [data-testid="stButton"] > button:active { background:#1768dc!important; background-image:none!important; background-color:#1768dc!important; border-color:#1768dc!important; color:#fff!important; }
.st-key-workspace_navigation [data-testid="stButton"] > button *, .st-key-workspace_navigation [data-testid="stButton"] > button p, .st-key-workspace_navigation [data-testid="stButton"] > button span, .st-key-workspace_navigation [data-testid="stButton"] > button div { background:transparent!important; background-image:none!important; background-color:transparent!important; color:#fff!important; -webkit-text-fill-color:#fff!important; opacity:1!important; }
/* Consistent single-colour workspace navigation buttons */
.st-key-workspace_navigation [data-testid="stButton"] > button{
 min-height:44px;border-radius:10px!important;font-size:.84rem!important;
 font-weight:700!important;padding:.45rem .55rem!important;
 white-space:normal!important;line-height:1.2!important;
 background:#1768dc!important;border:1px solid #1768dc!important;
 color:#fff!important;box-shadow:none!important;
 transition:filter .15s ease,transform .15s ease;
}
.st-key-workspace_navigation [data-testid="stButton"] > button:hover{
 background:#1768dc!important;border-color:#1768dc!important;
 color:#fff!important;filter:brightness(.94);transform:translateY(-1px);
}
@media(max-width:700px){
 .st-key-workspace_navigation [data-testid="stButton"] > button{
  min-height:48px;font-size:.76rem!important;padding:.35rem!important;
 }
}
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
    phone = Column(String(20), unique=True)
    password_hash = Column(Text, nullable=False)
    user_role = Column(String(20), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class StartupProfile(Base):
    __tablename__ = "startup_profiles"
    startup_id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), unique=True)
    company_name = Column(String(200), nullable=False)  # Backward-compatible display name (startup name)
    registered_company = Column(String(200))
    startup_name = Column(String(200))
    year_registered = Column(Integer)
    brief_about = Column(Text)
    solution_brief = Column(Text); solution_type = Column(String(30)); solution_problem_scope = Column(String(30))
    about = Column(Text); vision = Column(Text); mission = Column(Text); goals = Column(Text)
    primary_problem = Column(Text); secondary_problem = Column(Text)
    solution = Column(Text); market = Column(Text)
    tam = Column(Text); sam = Column(Text); som = Column(Text)
    problem_list = Column(Text)
    website = Column(String(255))
    linkedin_url = Column(String(255))
    social_media_url = Column(String(255))
    contact_person_name = Column(String(150))
    contact_email = Column(String(255))
    contact_phone = Column(String(30))
    founding_team = Column(Text)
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
    conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS phone VARCHAR(20)"))
    conn.execute(text("CREATE UNIQUE INDEX IF NOT EXISTS ix_users_phone_unique ON users(phone) WHERE phone IS NOT NULL"))
    conn.execute(text("ALTER TABLE startup_profiles ADD COLUMN IF NOT EXISTS registered_company VARCHAR(200)"))
    conn.execute(text("ALTER TABLE startup_profiles ADD COLUMN IF NOT EXISTS startup_name VARCHAR(200)"))
    conn.execute(text("ALTER TABLE startup_profiles ADD COLUMN IF NOT EXISTS year_registered INTEGER"))
    conn.execute(text("ALTER TABLE startup_profiles ADD COLUMN IF NOT EXISTS brief_about TEXT"))
    conn.execute(text("ALTER TABLE startup_profiles ADD COLUMN IF NOT EXISTS solution_brief TEXT"))
    conn.execute(text("ALTER TABLE startup_profiles ADD COLUMN IF NOT EXISTS solution_type VARCHAR(30)"))
    conn.execute(text("ALTER TABLE startup_profiles ADD COLUMN IF NOT EXISTS solution_problem_scope VARCHAR(30)"))
    conn.execute(text("ALTER TABLE startup_profiles ADD COLUMN IF NOT EXISTS linkedin_url VARCHAR(255)"))
    conn.execute(text("ALTER TABLE startup_profiles ADD COLUMN IF NOT EXISTS social_media_url VARCHAR(255)"))
    conn.execute(text("ALTER TABLE startup_profiles ADD COLUMN IF NOT EXISTS contact_person_name VARCHAR(150)"))
    conn.execute(text("ALTER TABLE startup_profiles ADD COLUMN IF NOT EXISTS contact_email VARCHAR(255)"))
    conn.execute(text("ALTER TABLE startup_profiles ADD COLUMN IF NOT EXISTS contact_phone VARCHAR(30)"))
    conn.execute(text("ALTER TABLE startup_profiles ADD COLUMN IF NOT EXISTS primary_problem TEXT"))
    conn.execute(text("ALTER TABLE startup_profiles ADD COLUMN IF NOT EXISTS secondary_problem TEXT"))
    conn.execute(text("ALTER TABLE startup_profiles ADD COLUMN IF NOT EXISTS problem_list TEXT"))
    conn.execute(text("ALTER TABLE startup_profiles ADD COLUMN IF NOT EXISTS solution TEXT"))
    conn.execute(text("ALTER TABLE startup_profiles ADD COLUMN IF NOT EXISTS market TEXT"))
    conn.execute(text("ALTER TABLE startup_profiles ADD COLUMN IF NOT EXISTS tam TEXT"))
    conn.execute(text("ALTER TABLE startup_profiles ADD COLUMN IF NOT EXISTS sam TEXT"))
    conn.execute(text("ALTER TABLE startup_profiles ADD COLUMN IF NOT EXISTS som TEXT"))
    conn.execute(text("ALTER TABLE startup_profiles ADD COLUMN IF NOT EXISTS goals TEXT"))
    conn.execute(text("UPDATE startup_profiles SET startup_name = company_name WHERE startup_name IS NULL"))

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

def role_selection_page():
    st.markdown(dedent("""
    <style>
    .block-container{max-width:100%!important;padding:1.6rem 3vw 3rem!important}
    .workspace-shell{width:100%;max-width:1380px;margin:0 auto;perspective:1500px}
    .workspace-topbar{display:flex;justify-content:flex-end;align-items:center;margin:0 auto 14px;max-width:1380px}
    .workspace-home{display:inline-flex;align-items:center;gap:9px;padding:12px 21px;border:1px solid #9bbcff;
      border-radius:999px;color:#fff!important;text-decoration:none!important;font-weight:800;
      background:linear-gradient(135deg,#142d63,#071632);box-shadow:0 5px 0 #030c20,0 12px 25px #06163855;
      transition:transform .25s,box-shadow .25s}
    .workspace-home:hover{transform:translateY(-4px);box-shadow:0 9px 0 #030c20,0 18px 30px #06163877}
    .workspace-hero{box-sizing:border-box;width:100%;min-height:210px;padding:40px 28px;display:flex;flex-direction:column;
      align-items:center;justify-content:center;text-align:center;border-radius:30px;color:#fff;
      background:radial-gradient(circle at 12% 15%,#285ce8 0,transparent 32%),
      radial-gradient(circle at 88% 85%,#08a6a0 0,transparent 30%),linear-gradient(125deg,#081b3d,#123d7b 55%,#092b54);
      border:1px solid #ffffff35;box-shadow:0 13px 0 #06152f,0 28px 55px #071b3d35;margin-bottom:42px}
    .workspace-hero .eyebrow{font-size:.78rem;letter-spacing:.2em;font-weight:900;color:#9ff5ef}
    .workspace-hero h1{color:#fff!important;font-size:clamp(2.3rem,5vw,4rem)!important;line-height:1.08;
      margin:17px 0 12px!important;text-shadow:0 5px 22px #0005}
    .workspace-hero p{color:#e6f1ff!important;font-size:1.08rem;margin:0}
    .workspace-card{box-sizing:border-box;width:100%;height:440px;padding:28px 28px 25px;border-radius:28px;
      border:1px solid #ffffffa8;display:flex;flex-direction:column;align-items:center;text-align:center;
      transform-style:preserve-3d;backface-visibility:hidden;transition:transform .4s cubic-bezier(.2,.8,.2,1),box-shadow .4s;
      position:relative;overflow:hidden}
    .workspace-card:before{content:"";position:absolute;inset:0;pointer-events:none;
      background:linear-gradient(130deg,#ffffff28,transparent 35%,transparent 68%,#ffffff12)}
    .workspace-card.startup{background:linear-gradient(145deg,#102e68,#176bd0 62%,#08a8d8);
      box-shadow:0 13px 0 #0b285b,0 28px 45px #155ac044;animation:startupFloat 5s ease-in-out infinite}
    .workspace-card.incubator{background:linear-gradient(145deg,#073f48,#087e79 62%,#13b99b);
      box-shadow:0 13px 0 #06383d,0 28px 45px #078d8044;animation:incubatorFloat 5s ease-in-out infinite}
    .workspace-card.startup:hover{transform:translateY(-12px) rotateX(5deg) rotateY(-2deg);
      box-shadow:0 20px 0 #0b285b,0 42px 55px #155ac066}
    .workspace-card.incubator:hover{transform:translateY(-12px) rotateX(5deg) rotateY(2deg);
      box-shadow:0 20px 0 #06383d,0 42px 55px #078d8066}
    .workspace-card .step{font-size:.72rem;letter-spacing:.16em;font-weight:900;color:#c6f7f5;position:relative}
    .workspace-card .workspace-icon{font-size:4rem;display:block;margin:22px 0 12px;position:relative;
      filter:drop-shadow(0 12px 10px #001b3c88);animation:iconFloat 3.2s ease-in-out infinite}
    .workspace-card h2,.workspace-card h2 *{font-size:1.85rem!important;margin:5px 0 14px!important;color:#fff!important;-webkit-text-fill-color:#fff!important;position:relative}
    .workspace-card p,.workspace-card p *{font-size:1rem;line-height:1.7;color:#edf7ff!important;-webkit-text-fill-color:#edf7ff!important;margin:0 auto;max-width:450px;position:relative}
    .workspace-login{display:flex;align-items:center;justify-content:center;gap:12px;width:min(100%,390px);
      min-height:58px;margin:auto auto 0;padding:12px 20px;border-radius:999px;color:#fff!important;
      text-decoration:none!important;font-size:1.04rem;font-weight:900;position:relative;
      border:1px solid #ffffffa8;transform:translateZ(35px);transition:transform .25s,filter .25s,box-shadow .25s}
    .startup .workspace-login{background:linear-gradient(110deg,#04bafa,#0754dd);
      box-shadow:0 7px 0 #06317e,0 13px 25px #001b3c66}
    .incubator .workspace-login{background:linear-gradient(110deg,#00d4a6,#078c78);
      box-shadow:0 7px 0 #07564d,0 13px 25px #001b3c66}
    .workspace-login:hover{transform:translateY(-5px) translateZ(40px);filter:brightness(1.12);
      box-shadow:0 11px 0 #052b62,0 19px 30px #001b3c77}
    @keyframes startupFloat{0%,100%{transform:translateY(0) rotateX(0)}50%{transform:translateY(-7px) rotateX(1deg)}}
    @keyframes incubatorFloat{0%,100%{transform:translateY(-4px) rotateX(0)}50%{transform:translateY(3px) rotateX(-1deg)}}
    @keyframes iconFloat{0%,100%{transform:translateY(0) rotate(-3deg)}50%{transform:translateY(-10px) rotate(3deg)}}
    @media(max-width:760px){.block-container{padding:1rem!important}.workspace-hero{min-height:180px;padding:28px 18px;margin-bottom:28px}
      .workspace-card{height:400px;padding:24px 18px}.workspace-home{padding:10px 16px}}
    @media(prefers-reduced-motion:reduce){.workspace-card,.workspace-icon,.workspace-login{animation:none!important;transition:none!important}}
    
/* PRAGYAN AI BRAND SYSTEM: shared by Startup and Incubator workspaces */
:root{
 --brand-purple:#160b3d;--brand-purple-2:#28105c;--brand-orange:#ff4b12;
 --brand-orange-2:#ff762e;--brand-cream:#fffaf4;--brand-ink:#211747;
 --brand-muted:#655d78;--brand-line:#eadfd8;--brand-panel:#ffffff;
}
html,body,[class*="css"],.stApp{font-family:'DM Sans',sans-serif!important}
.stApp,[data-testid="stAppViewContainer"],[data-testid="stMain"]{
 background:var(--brand-cream)!important;color:var(--brand-ink)!important
}
[data-testid="stMain"] .block-container{background:transparent!important}
[data-testid="stMain"] h1,[data-testid="stMain"] h2,[data-testid="stMain"] h3,
[data-testid="stMain"] h4,[data-testid="stMain"] [data-testid="stMarkdownContainer"] strong{
 color:var(--brand-purple)!important
}
[data-testid="stMain"] p,[data-testid="stMain"] li,[data-testid="stMain"] label,
[data-testid="stMain"] .stCaption,[data-testid="stMain"] small{
 color:var(--brand-muted)!important;opacity:1!important
}
[data-testid="stMain"] [data-testid="stAlert"],
[data-testid="stMain"] [data-testid="stNotification"],
[data-testid="stMain"] [data-testid="stExpander"],
[data-testid="stMain"] [data-testid="stVerticalBlockBorderWrapper"],
[data-testid="stMain"] [data-testid="stForm"],
[data-testid="stMain"] [data-testid="stMetric"]{
 background:#fff!important;color:var(--brand-ink)!important;
 border:1px solid var(--brand-line)!important;border-radius:15px!important;
 box-shadow:0 5px 18px #160b3d0c!important
}
[data-testid="stMain"] [data-testid="stAlert"] *,
[data-testid="stMain"] [data-testid="stNotification"] *{
 color:var(--brand-ink)!important;opacity:1!important
}
[data-testid="stMain"] [data-testid="stMetricLabel"] *,
[data-testid="stMain"] [data-testid="stMetricValue"] *{opacity:1!important}
[data-testid="stMain"] [data-testid="stMetricValue"] *{color:var(--brand-purple)!important}
[data-testid="stMain"] input,[data-testid="stMain"] textarea,
[data-testid="stMain"] [data-baseweb="select"]>div,
[data-testid="stMain"] [data-baseweb="input"]>div{
 background:#fff!important;color:var(--brand-ink)!important;
 border:1px solid #d8cbdc!important;border-radius:10px!important
}
[data-testid="stMain"] input::placeholder,[data-testid="stMain"] textarea::placeholder{
 color:#81788f!important;opacity:1!important
}
[data-testid="stSidebar"]{
 background:linear-gradient(180deg,#10072e 0%,#1c0d49 65%,#2a1058 100%)!important;
 border-right:1px solid #3b2866!important
}
[data-testid="stSidebar"] *{color:#fff!important;opacity:1!important}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p{color:#f7efff!important}
[data-testid="stSidebar"] [data-testid="stButton"] button{
 background:#ffffff0c!important;color:#fff!important;border:1px solid #ffffff35!important;
 border-radius:11px!important;min-height:43px!important;font-weight:700!important
}
[data-testid="stSidebar"] [data-testid="stButton"] button:hover{
 background:#ffffff20!important;border-color:var(--brand-orange)!important
}
[data-testid="stSidebar"] [data-testid="stButton"] button[kind="primary"]{
 background:linear-gradient(100deg,var(--brand-orange),#ff762e)!important;
 color:#fff!important;border-color:#ff9a69!important;box-shadow:0 7px 18px #08021f66!important
}
[data-testid="stMain"] .stButton>button,[data-testid="stMain"] .stFormSubmitButton>button{
 background:linear-gradient(105deg,var(--brand-orange),#ff762e)!important;
 border:1px solid var(--brand-orange)!important;color:#fff!important;
 border-radius:10px!important;font-weight:800!important
}
[data-testid="stMain"] .stButton>button *,[data-testid="stMain"] .stFormSubmitButton>button *{
 color:#fff!important;opacity:1!important
}
[data-testid="stMain"] .stButton>button:hover,[data-testid="stMain"] .stFormSubmitButton>button:hover{
 background:var(--brand-purple)!important;border-color:var(--brand-purple)!important
}
.hero,[data-testid="stMain"] .hero{
 background:linear-gradient(112deg,#160b3d 0%,#28105c 68%,#4b1b75 100%)!important;
 border:1px solid #4c327a!important;box-shadow:0 12px 30px #160b3d20!important
}
[data-testid="stMain"] .hero h1,[data-testid="stMain"] .hero h2,
[data-testid="stMain"] .hero h3,[data-testid="stMain"] .hero p,
[data-testid="stMain"] .hero .eyebrow{color:#fff!important;opacity:1!important}
[data-testid="stMain"] .hero strong,.hero strong{color:#ff7a42!important}
.workspace-page-heading{border-bottom:1px solid var(--brand-line)!important}
.workspace-page-kicker,.section-kicker{color:#d94a1b!important}
.status{background:#fff0e8!important;color:#a8330b!important;border:1px solid #ffd0ba!important}
hr{border-color:var(--brand-line)!important}


/* Button hierarchy: distinct visual treatments by action, with readable labels. */
[data-testid="stMain"] .stButton>button{
  background:linear-gradient(135deg,#2463eb,#174b91)!important;
  background-image:linear-gradient(135deg,#2463eb,#174b91)!important;
  border:1px solid #1d56c7!important;border-radius:12px!important;
  color:#fff!important;-webkit-text-fill-color:#fff!important;
  min-height:44px!important;padding:10px 17px!important;
  font-weight:750!important;box-shadow:0 4px 10px #174b911c!important;
  transition:transform .16s ease,box-shadow .16s ease,background .16s ease!important
}
[data-testid="stMain"] .stButton>button *{
  background:transparent!important;color:inherit!important;
  -webkit-text-fill-color:inherit!important;opacity:1!important
}
[data-testid="stMain"] .stButton>button:hover{
  background:linear-gradient(135deg,#174bba,#10386f)!important;
  border-color:#174bba!important;transform:translateY(-1px)!important;
  box-shadow:0 7px 15px #174b912b!important
}
/* Low-priority utility actions: light surface and blue outline. */
[data-testid="stMain"] .st-key-startup_login_refresh [data-testid="stButton"]>button,
[data-testid="stMain"] .st-key-incubator_login_refresh [data-testid="stButton"]>button,
[data-testid="stMain"] .st-key-startup_register_refresh [data-testid="stButton"]>button,
[data-testid="stMain"] .st-key-incubator_register_refresh [data-testid="stButton"]>button{
  background:#fff!important;background-image:none!important;color:#2457a6!important;
  -webkit-text-fill-color:#2457a6!important;border:1px solid #b8cbea!important;
  box-shadow:none!important
}
[data-testid="stMain"] .st-key-startup_login_refresh [data-testid="stButton"]>button *,
[data-testid="stMain"] .st-key-incubator_login_refresh [data-testid="stButton"]>button *,
[data-testid="stMain"] .st-key-startup_register_refresh [data-testid="stButton"]>button *,
[data-testid="stMain"] .st-key-incubator_register_refresh [data-testid="stButton"]>button *{
  color:#2457a6!important;-webkit-text-fill-color:#2457a6!important
}
/* Dashboard shortcuts use a quieter, card-like button treatment. */
[data-testid="stMain"] .st-key-dash_profile [data-testid="stButton"]>button,
[data-testid="stMain"] .st-key-dash_incubators [data-testid="stButton"]>button,
[data-testid="stMain"] .st-key-dash_docs [data-testid="stButton"]>button,
[data-testid="stMain"] .st-key-dash_empty_explore [data-testid="stButton"]>button,
[data-testid="stMain"] .st-key-inc_dash_programs [data-testid="stButton"]>button,
[data-testid="stMain"] .st-key-inc_dash_mentors [data-testid="stButton"]>button,
[data-testid="stMain"] .st-key-inc_dash_apps [data-testid="stButton"]>button{
  background:#fff!important;background-image:none!important;color:#174b91!important;
  -webkit-text-fill-color:#174b91!important;border:1px solid #c9d8ee!important;
  border-radius:12px!important;box-shadow:0 3px 10px #17345d0b!important;
  text-align:left!important
}
[data-testid="stMain"] .st-key-dash_profile [data-testid="stButton"]>button *,
[data-testid="stMain"] .st-key-dash_incubators [data-testid="stButton"]>button *,
[data-testid="stMain"] .st-key-dash_docs [data-testid="stButton"]>button *,
[data-testid="stMain"] .st-key-dash_empty_explore [data-testid="stButton"]>button *,
[data-testid="stMain"] .st-key-inc_dash_programs [data-testid="stButton"]>button *,
[data-testid="stMain"] .st-key-inc_dash_mentors [data-testid="stButton"]>button *,
[data-testid="stMain"] .st-key-inc_dash_apps [data-testid="stButton"]>button *{
  color:#174b91!important;-webkit-text-fill-color:#174b91!important
}
[data-testid="stMain"] .st-key-topbar_signout [data-testid="stButton"]>button{
  background:#fff!important;background-image:none!important;color:#b42318!important;
  -webkit-text-fill-color:#b42318!important;border:1px solid #f0b8b4!important;
  box-shadow:none!important
}
[data-testid="stMain"] .st-key-topbar_signout [data-testid="stButton"]>button *{
  color:#b42318!important;-webkit-text-fill-color:#b42318!important
}
[data-testid="stMain"] [data-testid="stFormSubmitButton"]>button{
  background:linear-gradient(135deg,#1768d8,#174b91)!important;
  background-image:linear-gradient(135deg,#1768d8,#174b91)!important;
  color:#fff!important;-webkit-text-fill-color:#fff!important;
  border:1px solid #174b91!important;border-radius:12px!important;
  min-height:46px!important;font-weight:800!important;box-shadow:0 5px 13px #174b9126!important
}
[data-testid="stMain"] [data-testid="stFormSubmitButton"]>button *{
  background:transparent!important;color:#fff!important;
  -webkit-text-fill-color:#fff!important;opacity:1!important
}

</style>
    """), unsafe_allow_html=True)

    st.markdown("""
    <div class="workspace-topbar"><a class="workspace-home" href="/" target="_self">⌂&nbsp; Back to Home</a></div>
    <main class="workspace-shell">
      <section class="workspace-hero">
        <div class="eyebrow">STARTUPSETU AI · PRAGYAN AI</div>
        <h1>Choose Your Workspace</h1>
        <p>One platform. Two workspaces. Choose where you want to get started.</p>
      </section>
    </main>
    """, unsafe_allow_html=True)

    startup_col, incubator_col = st.columns(2, gap="large")
    with startup_col:
        st.markdown("""
        <section class="workspace-card startup">
          <div class="step">01 · STARTUP ECOSYSTEM</div>
          <span class="workspace-icon">🚀</span>
          <h2>Startup Workspace</h2>
          <p>Create and manage your startup profile, pitch, incubator applications, funding opportunities and growth updates.</p>
          <a class="workspace-login" href="?auth=startup" target="_self">♙&nbsp; Login to Startup &nbsp; →</a>
        </section>
        """, unsafe_allow_html=True)

    with incubator_col:
        st.markdown("""
        <section class="workspace-card incubator">
          <div class="step">02 · INCUBATION ECOSYSTEM</div>
          <span class="workspace-icon">🏢</span>
          <h2>Incubator Workspace</h2>
          <p>Manage programs, review startup applications, build cohorts, connect mentors and investors, and track outcomes.</p>
          <a class="workspace-login" href="?auth=incubator" target="_self">♙&nbsp; Login to Incubator &nbsp; →</a>
        </section>
        """, unsafe_allow_html=True)

def password_is_valid(value):
    return (
        8 <= len(value) <= 32
        and re.fullmatch(r"[A-Za-z0-9\-_#@&]+", value) is not None
    )

def make_captcha():
    return "".join(secrets.choice("ABCDEFGHJKLMNPQRSTUVWXYZ23456789") for _ in range(6))

def config_value(key, default=None):
    try:
        value = st.secrets.get(key, None)
        if value not in (None, ""):
            return value
    except Exception:
        pass
    return os.getenv(key, default)

def deliver_otp(destination, code, channel):
    if channel == "Email":
        host = config_value("SMTP_HOST")
        port = int(config_value("SMTP_PORT", "587"))
        username = config_value("SMTP_USERNAME")
        password = config_value("SMTP_PASSWORD")
        sender = config_value("SMTP_FROM", username or "")
        if not all([host, username, password, sender]):
            return False, "Email OTP is not configured. Add SMTP_HOST, SMTP_PORT, SMTP_USERNAME, SMTP_PASSWORD and SMTP_FROM in Streamlit secrets."
        msg = EmailMessage()
        msg["Subject"] = "Your StartupSetu AI verification code"
        msg["From"] = sender
        msg["To"] = destination
        msg.set_content(f"Your StartupSetu AI OTP is {code}. It expires in 5 minutes. Do not share it.")
        with smtplib.SMTP(host, port, timeout=20) as server:
            server.starttls()
            server.login(username, password)
            server.send_message(msg)
        return True, "OTP sent to your email address."
    sid = config_value("TWILIO_ACCOUNT_SID")
    token = config_value("TWILIO_AUTH_TOKEN")
    from_number = config_value("TWILIO_PHONE_NUMBER")
    if not all([sid, token, from_number]):
        return False, "SMS OTP is not configured. Add TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN and TWILIO_PHONE_NUMBER in Streamlit secrets."
    import base64
    body = urlencode({"To": destination, "From": from_number, "Body": f"Your StartupSetu AI OTP is {code}. It expires in 5 minutes."}).encode()
    auth = base64.b64encode(f"{sid}:{token}".encode()).decode()
    req = Request(
        f"https://api.twilio.com/2010-04-01/Accounts/{sid}/Messages.json",
        data=body, headers={"Authorization": f"Basic {auth}", "Content-Type": "application/x-www-form-urlencoded"}
    )
    with urlopen(req, timeout=20) as response:
        if response.status not in (200, 201):
            return False, "SMS provider could not send the OTP."
    return True, "OTP sent to your mobile number."

def issue_otp(destination, channel, state_key):
    normalized = destination.strip()
    if channel == "Email" and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", normalized):
        st.error("Enter a valid email address first.")
        return
    if channel == "Mobile" and not re.fullmatch(r"\+[1-9]\d{7,14}", normalized):
        st.error("Enter a mobile number with country code, for example +919876543210.")
        return
    code = f"{secrets.randbelow(1000000):06d}"
    try:
        ok, message = deliver_otp(normalized, code, "Email" if channel == "Email" else "Mobile")
        if ok:
            st.session_state[state_key] = {
                "destination": normalized.lower() if channel == "Email" else normalized,
                "code": code, "expires": time.time() + 300, "verified": False
            }
            st.success(message + " It is valid for 5 minutes.")
        else:
            st.error(message)
    except Exception:
        st.error("OTP delivery failed. Check your email/SMS provider settings and try again.")

def account_access_page(account_role):
    role_title = account_role.title()
    st.markdown(dedent("""
    <style>
    [data-testid="stMain"] .block-container{max-width:1440px!important;padding:1.5rem clamp(1rem,3vw,3rem) 3rem!important}
    .auth-nav{display:flex;justify-content:space-between;align-items:center;gap:12px;margin:0 auto 22px;max-width:1380px}
    .auth-nav a{display:inline-flex;align-items:center;gap:8px;padding:10px 15px;border:1px solid #d9e2f0;border-radius:12px;background:#fff;color:#164b9b!important;text-decoration:none!important;font-weight:750;box-shadow:0 4px 14px #142b5010}
    .auth-layout{display:grid;grid-template-columns:minmax(300px,.9fr) minmax(420px,1.1fr);gap:26px;align-items:stretch;max-width:1380px;margin:0 auto}
    .auth-brand-panel{position:relative;overflow:hidden;min-height:700px;padding:clamp(28px,4vw,58px);border-radius:28px;color:#fff;background:radial-gradient(circle at 90% 8%,#315ee9 0,transparent 30%),radial-gradient(circle at 80% 88%,#7b36db 0,transparent 28%),linear-gradient(145deg,#081735,#102e66 58%,#071b42);box-shadow:0 20px 48px #071b4233;display:flex;flex-direction:column;justify-content:space-between}
    .auth-brand-panel:before{content:"";position:absolute;width:330px;height:330px;right:-110px;top:-100px;border:1px solid #ffffff35;border-radius:50%;box-shadow:0 0 0 35px #ffffff08,0 0 0 75px #ffffff06}
    .auth-brand-logo{font-size:1.05rem;letter-spacing:.08em;font-weight:900;color:#fff;position:relative}
    .auth-brand-logo span{display:block;color:#80dff1;font-size:.72rem;letter-spacing:.28em;margin-top:5px}
    .auth-brand-copy{position:relative;margin:65px 0 40px}
    .auth-brand-copy h2{font-size:clamp(2.2rem,4vw,3.5rem)!important;line-height:1.08!important;color:#fff!important;letter-spacing:-.045em;margin:0 0 20px}
    .auth-brand-copy h2 em{font-style:normal;color:#55c8ff}
    .auth-brand-copy p{font-size:1.04rem;line-height:1.8;color:#d9e7ff!important;max-width:520px}
    .auth-feature{display:flex;align-items:center;gap:15px;margin:22px 0;position:relative}
    .auth-feature-icon{width:48px;height:48px;display:grid;place-items:center;border:1px solid #ffffff35;border-radius:15px;background:#ffffff13;font-size:1.35rem}
    .auth-feature strong{display:block;color:#fff;font-size:.98rem}
    .auth-feature small{display:block;color:#c6d7f4;font-size:.86rem;margin-top:4px}
    .auth-brand-foot{position:relative;color:#9db4d8;font-size:.78rem;letter-spacing:.04em;margin-top:30px}
    .auth-form-shell{box-sizing:border-box;min-width:0;min-height:700px;padding:clamp(22px,3.4vw,48px);border:1px solid #e3eaf4;border-radius:28px;background:linear-gradient(155deg,#fff,#f9fbff);box-shadow:0 20px 48px #102a5612;display:flex;flex-direction:column;justify-content:center}
    .auth-form-shell [data-testid="stTabs"]{width:100%;margin:12px auto 0}
    .auth-form-shell [data-testid="stForm"]{background:#fff;border:1px solid #e4eaf3;border-radius:18px;padding:20px;box-shadow:0 8px 22px #142b5009}
    .auth-form-shell [data-testid="stTabs"] button{font-weight:800!important;font-size:1rem!important}
    .auth-form-shell input{min-height:48px!important;border-radius:11px!important}
    .auth-form-shell [data-testid="stButton"] button,.auth-form-shell [data-testid="stFormSubmitButton"] button{min-height:48px;border-radius:11px;font-weight:800}
    .auth-rule{padding:12px 14px;border-radius:12px;background:#eff5ff;border:1px solid #dce8fb;color:#29476f;font-size:.84rem;margin:10px 0 14px}
    .captcha-code{display:inline-block;padding:10px 18px;border:1px dashed #7795c2;border-radius:10px;background:repeating-linear-gradient(135deg,#e8f1ff,#e8f1ff 7px,#f7faff 7px,#f7faff 14px);font:900 1.35rem 'Manrope',sans-serif;letter-spacing:.22em;color:#183b70;text-decoration:line-through}
    @media(max-width:900px){.auth-layout{grid-template-columns:1fr}.auth-brand-panel{min-height:340px;padding:28px}.auth-brand-copy{margin:38px 0 22px}.auth-form-shell{min-height:0;padding:22px}}
    @media(max-width:560px){.auth-nav a{font-size:.8rem;padding:9px 11px}.auth-brand-panel{min-height:300px}.auth-brand-copy h2{font-size:2.1rem!important}}
    /* Auth page visibility and responsive layout fixes */
    [data-testid="stMain"] .block-container{overflow:visible!important}
    [data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel){align-items:stretch!important;gap:clamp(16px,2.4vw,30px)!important}
    [data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel)>[data-testid="column"]{min-width:0!important}
    [data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel)>[data-testid="column"]:nth-child(2){
      background:#ffffff!important;border:1px solid #dce5f1!important;border-radius:24px!important;
      padding:clamp(18px,2.5vw,34px)!important;box-shadow:0 18px 44px #102a5614!important;
    }
    .auth-brand-panel{min-height:600px!important;height:auto!important}
    /* Keep all text on the dark brand panel bright and readable. */
    .auth-brand-panel .auth-brand-logo,
    .auth-brand-panel .auth-brand-copy h2,
    .auth-brand-panel .auth-feature strong{color:#ffffff!important;opacity:1!important}
    .auth-brand-panel .auth-brand-copy p{color:#e4efff!important;opacity:1!important;line-height:1.8!important}
    .auth-brand-panel .auth-feature small{color:#d6e5ff!important;opacity:1!important}
    .auth-brand-panel .auth-brand-foot{color:#c0d2ef!important;opacity:1!important}
    /* Apply dark text styles only to the white form column. */
    [data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel)>[data-testid="column"]:nth-child(2) [data-testid="stMarkdownContainer"] p{
      color:#40536d!important;opacity:1!important;line-height:1.65!important
    }
    [data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel)>[data-testid="column"]:nth-child(2) h1,
    [data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel)>[data-testid="column"]:nth-child(2) h2,
    [data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel)>[data-testid="column"]:nth-child(2) h3,
    [data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel)>[data-testid="column"]:nth-child(2) h4{
      color:#142b4c!important;opacity:1!important
    }
    [data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel)>[data-testid="column"]:nth-child(2) label,
    [data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel)>[data-testid="column"]:nth-child(2) label p{
      color:#263b58!important;opacity:1!important;font-weight:700!important
    }
    [data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel)>[data-testid="column"]:nth-child(2) input{
      min-height:48px!important;background:#fff!important;color:#172b4d!important;
      -webkit-text-fill-color:#172b4d!important;border:1.5px solid #b9c8dc!important;
      opacity:1!important;font-size:1rem!important
    }
    [data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel)>[data-testid="column"]:nth-child(2) input::placeholder{
      color:#718096!important;-webkit-text-fill-color:#718096!important;opacity:1!important
    }
    [data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel)>[data-testid="column"]:nth-child(2) [data-testid="stForm"]{
      padding:clamp(14px,2vw,22px)!important;margin-top:10px!important;background:#fff!important
    }
    [data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel)>[data-testid="column"]:nth-child(2) [data-testid="stTabs"] button{
      color:#24466f!important;opacity:1!important;font-weight:800!important
    }
    [data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel)>[data-testid="column"]:nth-child(2) [data-testid="stTabs"] button[aria-selected="true"]{
      color:#1558bd!important;border-bottom:3px solid #2463eb!important
    }
    .captcha-code{color:#12366b!important;background-color:#edf4ff!important;font-size:1.25rem!important}
    @media(max-width:900px){
      [data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel){flex-direction:column!important}
      [data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel)>[data-testid="column"]:nth-child(2){padding:18px!important}
      .auth-brand-panel{min-height:360px!important}
    }
    @media(max-width:560px){
      .auth-nav{align-items:stretch!important;flex-direction:column!important}
      .auth-nav a{justify-content:center!important}
      [data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel)>[data-testid="column"]:nth-child(2){padding:14px!important}
    }
    /* Final contrast pass: authentication copy, tabs and helper text. */
    [data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) > [data-testid="column"]:nth-child(2) *{
      opacity:1!important;
    }
    [data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) > [data-testid="column"]:nth-child(2) [data-testid="stMarkdownContainer"] p{
      color:#334967!important;-webkit-text-fill-color:#334967!important;font-size:1rem!important;line-height:1.65!important;
    }
    [data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) > [data-testid="column"]:nth-child(2) [data-testid="stCaptionContainer"],
    [data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) > [data-testid="column"]:nth-child(2) [data-testid="stCaptionContainer"] p{
      color:#435875!important;-webkit-text-fill-color:#435875!important;font-size:.96rem!important;line-height:1.6!important;font-weight:500!important;
    }
    [data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) > [data-testid="column"]:nth-child(2) [data-testid="stTabs"] button,
    [data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) > [data-testid="column"]:nth-child(2) [data-testid="stTabs"] button p{
      color:#193b67!important;-webkit-text-fill-color:#193b67!important;opacity:1!important;font-size:1rem!important;font-weight:800!important;
    }
    [data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) > [data-testid="column"]:nth-child(2) [data-testid="stTabs"] button[aria-selected="true"],
    [data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) > [data-testid="column"]:nth-child(2) [data-testid="stTabs"] button[aria-selected="true"] p{
      color:#0758c7!important;-webkit-text-fill-color:#0758c7!important;border-bottom-color:#0758c7!important;
    }
    [data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) > [data-testid="column"]:nth-child(2) h1,
    [data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) > [data-testid="column"]:nth-child(2) h2,
    [data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) > [data-testid="column"]:nth-child(2) h3,
    [data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) > [data-testid="column"]:nth-child(2) h4{
      color:#102b50!important;-webkit-text-fill-color:#102b50!important;opacity:1!important;
    }
    [data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) > [data-testid="column"]:nth-child(2) label,
    [data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) > [data-testid="column"]:nth-child(2) label p{
      color:#263e5e!important;-webkit-text-fill-color:#263e5e!important;opacity:1!important;font-weight:750!important;
    }
    /* High-contrast auth text: target Streamlit's rendered elements directly. */
    [data-testid="stTabs"] button,
    [data-testid="stTabs"] button *,
    [data-testid="stTabs"] [role="tab"],
    [data-testid="stTabs"] [role="tab"] *{
      color:#173b69!important;-webkit-text-fill-color:#173b69!important;
      opacity:1!important;font-weight:800!important;font-size:1rem!important;
    }
    [data-testid="stTabs"] [aria-selected="true"],
    [data-testid="stTabs"] [aria-selected="true"] *{
      color:#075bd1!important;-webkit-text-fill-color:#075bd1!important;
    }
    [data-testid="stCaptionContainer"],[data-testid="stCaptionContainer"] *,
    [data-testid="stMarkdownContainer"] p{
      opacity:1!important;
    }
    
/* PRAGYAN AI BRAND SYSTEM: shared by Startup and Incubator workspaces */
:root{
 --brand-purple:#160b3d;--brand-purple-2:#28105c;--brand-orange:#ff4b12;
 --brand-orange-2:#ff762e;--brand-cream:#fffaf4;--brand-ink:#211747;
 --brand-muted:#655d78;--brand-line:#eadfd8;--brand-panel:#ffffff;
}
html,body,[class*="css"],.stApp{font-family:'DM Sans',sans-serif!important}
.stApp,[data-testid="stAppViewContainer"],[data-testid="stMain"]{
 background:var(--brand-cream)!important;color:var(--brand-ink)!important
}
[data-testid="stMain"] .block-container{background:transparent!important}
[data-testid="stMain"] h1,[data-testid="stMain"] h2,[data-testid="stMain"] h3,
[data-testid="stMain"] h4,[data-testid="stMain"] [data-testid="stMarkdownContainer"] strong{
 color:var(--brand-purple)!important
}
[data-testid="stMain"] p,[data-testid="stMain"] li,[data-testid="stMain"] label,
[data-testid="stMain"] .stCaption,[data-testid="stMain"] small{
 color:var(--brand-muted)!important;opacity:1!important
}
[data-testid="stMain"] [data-testid="stAlert"],
[data-testid="stMain"] [data-testid="stNotification"],
[data-testid="stMain"] [data-testid="stExpander"],
[data-testid="stMain"] [data-testid="stVerticalBlockBorderWrapper"],
[data-testid="stMain"] [data-testid="stForm"],
[data-testid="stMain"] [data-testid="stMetric"]{
 background:#fff!important;color:var(--brand-ink)!important;
 border:1px solid var(--brand-line)!important;border-radius:15px!important;
 box-shadow:0 5px 18px #160b3d0c!important
}
[data-testid="stMain"] [data-testid="stAlert"] *,
[data-testid="stMain"] [data-testid="stNotification"] *{
 color:var(--brand-ink)!important;opacity:1!important
}
[data-testid="stMain"] [data-testid="stMetricLabel"] *,
[data-testid="stMain"] [data-testid="stMetricValue"] *{opacity:1!important}
[data-testid="stMain"] [data-testid="stMetricValue"] *{color:var(--brand-purple)!important}
[data-testid="stMain"] input,[data-testid="stMain"] textarea,
[data-testid="stMain"] [data-baseweb="select"]>div,
[data-testid="stMain"] [data-baseweb="input"]>div{
 background:#fff!important;color:var(--brand-ink)!important;
 border:1px solid #d8cbdc!important;border-radius:10px!important
}
[data-testid="stMain"] input::placeholder,[data-testid="stMain"] textarea::placeholder{
 color:#81788f!important;opacity:1!important
}
[data-testid="stSidebar"]{
 background:linear-gradient(180deg,#10072e 0%,#1c0d49 65%,#2a1058 100%)!important;
 border-right:1px solid #3b2866!important
}
[data-testid="stSidebar"] *{color:#fff!important;opacity:1!important}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p{color:#f7efff!important}
[data-testid="stSidebar"] [data-testid="stButton"] button{
 background:#ffffff0c!important;color:#fff!important;border:1px solid #ffffff35!important;
 border-radius:11px!important;min-height:43px!important;font-weight:700!important
}
[data-testid="stSidebar"] [data-testid="stButton"] button:hover{
 background:#ffffff20!important;border-color:var(--brand-orange)!important
}
[data-testid="stSidebar"] [data-testid="stButton"] button[kind="primary"]{
 background:linear-gradient(100deg,var(--brand-orange),#ff762e)!important;
 color:#fff!important;border-color:#ff9a69!important;box-shadow:0 7px 18px #08021f66!important
}
[data-testid="stMain"] .stButton>button,[data-testid="stMain"] .stFormSubmitButton>button{
 background:linear-gradient(105deg,var(--brand-orange),#ff762e)!important;
 border:1px solid var(--brand-orange)!important;color:#fff!important;
 border-radius:10px!important;font-weight:800!important
}
[data-testid="stMain"] .stButton>button *,[data-testid="stMain"] .stFormSubmitButton>button *{
 color:#fff!important;opacity:1!important
}
[data-testid="stMain"] .stButton>button:hover,[data-testid="stMain"] .stFormSubmitButton>button:hover{
 background:var(--brand-purple)!important;border-color:var(--brand-purple)!important
}
.hero,[data-testid="stMain"] .hero{
 background:linear-gradient(112deg,#160b3d 0%,#28105c 68%,#4b1b75 100%)!important;
 border:1px solid #4c327a!important;box-shadow:0 12px 30px #160b3d20!important
}
[data-testid="stMain"] .hero h1,[data-testid="stMain"] .hero h2,
[data-testid="stMain"] .hero h3,[data-testid="stMain"] .hero p,
[data-testid="stMain"] .hero .eyebrow{color:#fff!important;opacity:1!important}
[data-testid="stMain"] .hero strong,.hero strong{color:#ff7a42!important}
.workspace-page-heading{border-bottom:1px solid var(--brand-line)!important}
.workspace-page-kicker,.section-kicker{color:#d94a1b!important}
.status{background:#fff0e8!important;color:#a8330b!important;border:1px solid #ffd0ba!important}
/* Final auth-page overrides: match the blue dashboard and keep every label readable. */
[data-testid="stMain"] .auth-brand-panel,[data-testid="stMain"] .auth-brand-panel *{opacity:1!important;visibility:visible!important}
[data-testid="stMain"] .auth-brand-panel .auth-brand-copy h2,[data-testid="stMain"] .auth-brand-panel .auth-brand-copy h2 *,
[data-testid="stMain"] .auth-brand-panel .auth-brand-logo,[data-testid="stMain"] .auth-brand-panel .auth-feature strong{color:#fff!important;-webkit-text-fill-color:#fff!important}
[data-testid="stMain"] .auth-brand-panel .auth-brand-copy h2 em{color:#79e4f4!important;-webkit-text-fill-color:#79e4f4!important}
[data-testid="stMain"] .auth-brand-panel .auth-brand-copy p,[data-testid="stMain"] .auth-brand-panel .auth-feature small,[data-testid="stMain"] .auth-brand-panel .auth-brand-foot{color:#e5f0ff!important;-webkit-text-fill-color:#e5f0ff!important}
[data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) [data-testid="stFormSubmitButton"] button{background:#124b91!important;background-image:none!important;color:#fff!important;-webkit-text-fill-color:#fff!important;border:1px solid #124b91!important;box-shadow:none!important;border-radius:11px!important}
[data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) [data-testid="stFormSubmitButton"] button:hover{background:#0d3d78!important;background-image:none!important;border-color:#0d3d78!important}
[data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) [data-testid="stFormSubmitButton"] button *,
[data-testid="stMain"] [data-testid="stButton"] button *{color:#fff!important;-webkit-text-fill-color:#fff!important}
[data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) input,[data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) textarea{color:#173b69!important;-webkit-text-fill-color:#173b69!important;background:#fff!important}
[data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) label,[data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) label p{color:#263e5e!important;-webkit-text-fill-color:#263e5e!important;opacity:1!important}
[data-testid="stMain"] .auth-nav a{color:#124b91!important;background:#fff!important;border:1px solid #c7d9ef!important}
[data-testid="stMain"] .auth-nav a:hover{color:#fff!important;background:#124b91!important;border-color:#124b91!important}
[data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) input[type="radio"]{accent-color:#124b91!important}
hr{border-color:var(--brand-line)!important}


/* Final login field and button correction: one clean blue button, white inputs. */
[data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) > [data-testid="column"]:nth-child(2) [data-baseweb="input"] > div,
[data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) > [data-testid="column"]:nth-child(2) [data-baseweb="base-input"]{
  background:#ffffff!important;background-color:#ffffff!important;background-image:none!important;
  border:1px solid #b8cbe2!important;box-shadow:none!important;border-radius:10px!important;
}
[data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) > [data-testid="column"]:nth-child(2) [data-baseweb="input"] input,
[data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) > [data-testid="column"]:nth-child(2) input:not([type="radio"]){
  background:transparent!important;background-color:transparent!important;background-image:none!important;
  color:#173b69!important;-webkit-text-fill-color:#173b69!important;caret-color:#173b69!important;
  opacity:1!important;box-shadow:none!important;
}
[data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) > [data-testid="column"]:nth-child(2) input::placeholder{
  color:#71839b!important;-webkit-text-fill-color:#71839b!important;opacity:1!important;
}
[data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) [data-testid="stFormSubmitButton"] button,
[data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) [data-testid="stFormSubmitButton"] button:hover{
  background:#124b91!important;background-color:#124b91!important;background-image:none!important;
  border:1px solid #124b91!important;color:#ffffff!important;-webkit-text-fill-color:#ffffff!important;
  box-shadow:none!important;filter:none!important;border-radius:11px!important;
}
[data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) [data-testid="stFormSubmitButton"] button *,
[data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.auth-brand-panel) [data-testid="stFormSubmitButton"] button:hover *{
  background:transparent!important;background-color:transparent!important;background-image:none!important;
  color:#ffffff!important;-webkit-text-fill-color:#ffffff!important;box-shadow:none!important;filter:none!important;
}
</style>
    """), unsafe_allow_html=True)

    st.markdown("""
    <nav class="auth-nav">
      <a href="?auth=start" target="_self">← Back to Workspace</a>
      <a href="/" target="_self">⌂ Back to Home</a>
    </nav>
    """, unsafe_allow_html=True)

    left_auth, right_auth = st.columns([0.92, 1.08], gap="large")
    with left_auth:
        st.markdown("""
        <section class="auth-brand-panel">
          <div class="auth-brand-logo">🚀 STARTUPSETU AI <span>PRAGYAN AI</span></div>
          <div class="auth-brand-copy">
            <h2>Build. Connect. <em>Grow.</em></h2>
            <p>A connected platform for startups and incubators to discover opportunities, manage programmes, connect with mentors and unlock funding.</p>
            <div class="auth-feature"><div class="auth-feature-icon">🚀</div><div><strong>Startup Discovery</strong><small>Showcase your idea, pitch and get noticed.</small></div></div>
            <div class="auth-feature"><div class="auth-feature-icon">🏢</div><div><strong>Incubation Programmes</strong><small>Manage applications, cohorts and founder support.</small></div></div>
            <div class="auth-feature"><div class="auth-feature-icon">📈</div><div><strong>Funding & Growth</strong><small>Connect with investors and track progress.</small></div></div>
          </div>
          <div class="auth-brand-foot">ONE PLATFORM · TWO WORKSPACES · MORE POSSIBILITIES</div>
        </section>
        """, unsafe_allow_html=True)
    with right_auth:
        st.markdown(f"""
        <section style="margin:0 0 14px">
          <div style="font-size:.72rem;letter-spacing:.16em;font-weight:900;color:#087f91">SECURE ACCOUNT ACCESS</div>
          <h1 style="font-size:2.15rem;font-weight:850;letter-spacing:-.04em;color:#102347;margin:.45rem 0">{role_title} Workspace</h1>
          <p style="color:#263e5e!important;-webkit-text-fill-color:#263e5e!important;opacity:1!important;margin:0;font-size:1.05rem;line-height:1.6">Sign in or create your StartupSetu AI account.</p>
        </section>
        """, unsafe_allow_html=True)
        tab_login, tab_register = st.tabs(["Login", "Create Account"])

        with tab_login:
            st.markdown("#### Welcome back")
            st.markdown('<p style="color:#344b69!important;-webkit-text-fill-color:#344b69!important;opacity:1!important;font-size:1rem!important;font-weight:600!important;line-height:1.65!important;margin:.25rem 0 1rem">Use your password or request a one-time verification code.</p>', unsafe_allow_html=True)
            identifier = st.text_input("Email / Mobile Number", key=f"{account_role}_login_identifier",
                                       placeholder="name@example.com or +919876543210")
            method = st.radio("Sign in using", ["Password", "Email OTP", "Mobile OTP"],
                              horizontal=True, key=f"{account_role}_login_method")
            if method != "Password":
                send_channel = "Email" if method == "Email OTP" else "Mobile"
                if st.button("✉ Send OTP", key=f"{account_role}_login_send_otp", use_container_width=True):
                    issue_otp(identifier, send_channel, f"{account_role}_login_otp")
            with st.form(f"{account_role}_login_form"):
                secret_value = st.text_input(
                    "Password" if method == "Password" else "Email OTP" if method == "Email OTP" else "Mobile OTP",
                    type="password" if method == "Password" else "default",
                    placeholder="Enter your password or 6-digit OTP"
                )
                captcha_key = f"{account_role}_login_captcha"
                if captcha_key not in st.session_state:
                    st.session_state[captcha_key] = make_captcha()
                c1, c2 = st.columns([1, 2])
                with c1:
                    st.markdown(f'<div class="captcha-code">{st.session_state[captcha_key]}</div>', unsafe_allow_html=True)
                with c2:
                    captcha_answer = st.text_input("Confirmation CAPTCHA", placeholder="Type the code shown")
                login_submit = st.form_submit_button("Login securely", use_container_width=True)
            if st.button("↻ Refresh CAPTCHA", key=f"{account_role}_login_refresh"):
                st.session_state[captcha_key] = make_captcha()
                st.rerun()
            if login_submit:
                if captcha_answer.strip().upper() != st.session_state[captcha_key]:
                    st.error("CAPTCHA does not match. Please try again.")
                elif not identifier.strip():
                    st.error("Enter your email address or mobile number.")
                else:
                    with db() as s:
                        user = None
                        if method == "Password":
                            if not secret_value:
                                st.error("Enter your password.")
                            else:
                                # Apply password complexity rules at registration/change time,
                                # not during sign-in. Existing valid passwords must still verify.
                                query = s.query(User).filter(User.user_role == account_role)
                                user = (query.filter(User.email == identifier.strip().lower()).first()
                                        if "@" in identifier else query.filter(User.phone == identifier.strip()).first())
                                if user and verify_password(secret_value, user.password_hash):
                                    st.session_state.user = {"id":user.user_id,"name":user.full_name,"email":user.email,"role":user.user_role}
                                    st.query_params.clear()
                                    st.rerun()
                                st.error(f"Incorrect {account_role} login details.")
                        else:
                            channel = "Email" if method == "Email OTP" else "Mobile"
                            pending = st.session_state.get(f"{account_role}_login_otp", {})
                            normalized = identifier.strip().lower() if channel == "Email" else identifier.strip()
                            if not pending or pending.get("destination") != normalized or time.time() > pending.get("expires", 0):
                                st.error("Request a new OTP. The previous code is missing or expired.")
                            elif not secrets.compare_digest(secret_value.strip(), pending["code"]):
                                st.error("Incorrect OTP.")
                            else:
                                user_query = s.query(User).filter(User.user_role == account_role)
                                user = (user_query.filter(User.email == normalized).first() if channel == "Email"
                                        else user_query.filter(User.phone == normalized).first())
                                if user:
                                    st.session_state.user = {"id":user.user_id,"name":user.full_name,"email":user.email,"role":user.user_role}
                                    st.session_state.pop(f"{account_role}_login_otp", None)
                                    st.query_params.clear()
                                    st.rerun()
                                st.error("No account found for this email/mobile number.")

        with tab_register:
            st.markdown("#### Create your account")
            st.caption("Register with your details, verify your contact, and set a secure password.")
            name = st.text_input("Full Name", key=f"{account_role}_register_name", placeholder="Enter your full name")
            new_email = st.text_input("Email Address", key=f"{account_role}_register_email", placeholder="name@example.com")
            new_phone = st.text_input("Mobile Number", key=f"{account_role}_register_phone", placeholder="+919876543210")
            otp_channel = st.radio("Verify contact using", ["Email", "Mobile"], horizontal=True,
                                   key=f"{account_role}_register_channel")
            if st.button("✉ Send Verification OTP", key=f"{account_role}_register_send_otp", use_container_width=True):
                destination = new_email if otp_channel == "Email" else new_phone
                issue_otp(destination, otp_channel, f"{account_role}_register_otp")
            with st.form(f"{account_role}_register_form"):
                otp_value = st.text_input("Verification OTP", placeholder="Enter 6-digit OTP")
                p1 = st.text_input("Create Password", type="password")
                p2 = st.text_input("Confirm Password", type="password")
                reg_captcha_key = f"{account_role}_register_captcha"
                if reg_captcha_key not in st.session_state:
                    st.session_state[reg_captcha_key] = make_captcha()
                rc1, rc2 = st.columns([1, 2])
                with rc1:
                    st.markdown(f'<div class="captcha-code">{st.session_state[reg_captcha_key]}</div>', unsafe_allow_html=True)
                with rc2:
                    reg_captcha = st.text_input("Confirmation CAPTCHA", placeholder="Type the code shown")
                create = st.form_submit_button("Create Account", use_container_width=True)
            if st.button("↻ Refresh CAPTCHA", key=f"{account_role}_register_refresh"):
                st.session_state[reg_captcha_key] = make_captcha()
                st.rerun()
            st.markdown('<div class="auth-rule">Password rules: 8-32 characters, using only A-Z, a-z, 0-9, hyphen (-), underscore (_), #, @ or &.</div>', unsafe_allow_html=True)
            if create:
                if reg_captcha.strip().upper() != st.session_state[reg_captcha_key]:
                    st.error("CAPTCHA does not match.")
                elif not name.strip() or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", new_email.strip()):
                    st.error("Enter your full name and a valid email address.")
                elif not re.fullmatch(r"\+[1-9]\d{7,14}", new_phone.strip()):
                    st.error("Enter a valid mobile number with country code, e.g. +919876543210.")
                elif not password_is_valid(p1):
                    st.error("Password must be 8-32 characters and use only A-Z, a-z, 0-9, - _ # @ &.")
                elif p1 != p2:
                    st.error("Passwords do not match.")
                else:
                    pending = st.session_state.get(f"{account_role}_register_otp", {})
                    destination = new_email.strip().lower() if otp_channel == "Email" else new_phone.strip()
                    if not pending or pending.get("destination") != destination or time.time() > pending.get("expires", 0):
                        st.error("Send a new OTP to your selected contact method first.")
                    elif not secrets.compare_digest(otp_value.strip(), pending["code"]):
                        st.error("Incorrect verification OTP.")
                    else:
                        with db() as s:
                            exists = s.query(User).filter(
                                (User.email == new_email.strip().lower()) | (User.phone == new_phone.strip())
                            ).first()
                            if exists:
                                st.error("This email address or mobile number is already registered.")
                            else:
                                user = User(full_name=name.strip(), email=new_email.strip().lower(),
                                            phone=new_phone.strip(), password_hash=hash_password(p1),
                                            user_role=account_role)
                                s.add(user)
                                s.commit()
                                st.session_state.pop(f"{account_role}_register_otp", None)
                                st.success("Account created successfully. You can now log in.")


def login_page():
    auth_page = st.query_params.get("auth")
    if auth_page == "start":
        role_selection_page()
        return
    if auth_page in ("startup", "incubator"):
        account_access_page(auth_page)
        return
    # Public landing page inspired by DERBI Foundation's section flow, with original StartupSetu AI content.
    st.html(dedent("""
    <style>
    .site-nav{position:sticky;top:0;z-index:999;display:flex;align-items:center;justify-content:space-between;gap:22px;padding:10px 20px;background:rgba(255,255,255,.94);backdrop-filter:blur(18px);border:1px solid #ffffff;border-radius:18px;box-shadow:0 12px 30px #091c3d18,0 3px 7px #091c3d0b;margin-bottom:22px}
    .site-logo{display:flex;align-items:center;min-width:0;flex:0 0 200px}
    .site-logo img{width:200px;height:auto;max-height:68px;object-fit:contain;display:block}
    .site-links{display:flex;align-items:center;justify-content:center;flex:1;flex-wrap:nowrap;gap:clamp(15px,1.35vw,21px);min-width:0}
    .site-links a{white-space:nowrap;font-size:15px;font-weight:800;letter-spacing:.015em;color:#26364b!important;text-decoration:none;transition:color .2s,transform .2s;padding:10px 2px}
    .site-links a:hover{color:#ef4b16!important;transform:translateY(-2px)}
    .site-links a:last-child{background:linear-gradient(135deg,#ff7a24,#f04416);color:#fff!important;font-size:14px;padding:12px 23px;border-radius:11px;box-shadow:0 7px 16px #f0441640;font-weight:900}
    .site-links a:last-child:hover{color:#fff!important;transform:translateY(-2px);box-shadow:0 10px 20px #f0441655}
    @media(max-width:1050px){.site-nav{gap:12px;padding:10px 14px}.site-logo{flex-basis:155px}.site-logo img{width:155px}.site-links{gap:9px}.site-links a{font-size:14px}.site-links a:last-child{font-size:13px;padding:10px 17px}}
    @media(max-width:760px){.site-nav{align-items:flex-start;flex-direction:column}.site-links{width:100%;overflow-x:auto;padding:6px 2px 10px;justify-content:flex-start;gap:16px}.site-links a{font-size:14px}}
    .site-hero{position:relative;isolation:isolate;overflow:hidden;min-height:480px;padding:66px 5.5%;border-radius:26px;margin:12px 0 34px;color:#fff;background:radial-gradient(circle at 78% 20%,#ff5a24 0,transparent 19%),radial-gradient(circle at 85% 85%,#0bb6c5 0,transparent 25%),linear-gradient(120deg,#10072f 0%,#142d61 54%,#087b91 100%);display:flex;align-items:center;box-shadow:0 30px 65px #101d4933,inset 0 1px 0 #ffffff55;transform-style:preserve-3d}
    .site-hero:before{content:"";position:absolute;z-index:-1;width:390px;height:390px;right:8%;top:30px;border-radius:50%;background:linear-gradient(145deg,#ffffff38,#ffffff05);border:1px solid #ffffff45;box-shadow:inset -25px -30px 55px #050d3c55,0 35px 80px #020a2b66;transform:rotateX(58deg) rotateZ(-28deg);filter:blur(.2px)}
    .site-hero:after{content:"";position:absolute;z-index:-1;width:230px;height:230px;right:19%;top:105px;border-radius:35%;background:linear-gradient(135deg,#ff6b35,#ff3d16 55%,#b6255d);box-shadow:18px 24px 0 #07183a55,0 28px 55px #0008,inset 8px 8px 18px #ffffff55;transform:rotate(28deg) rotateX(18deg)}
    .site-hero-inner{position:relative;max-width:760px;z-index:2;text-shadow:0 2px 20px #06102b55}
    .site-kicker{font-size:.72rem;font-weight:900;letter-spacing:.16em;text-transform:uppercase;color:#078a91;margin-bottom:13px}
    .site-hero .site-kicker{color:#72e0d8}
    .site-hero h1{font-size:2.9rem!important;line-height:1.12;color:#fff!important;max-width:760px;margin:0 0 18px;text-shadow:0 5px 18px #0005}
    .site-hero p{font-size:1.08rem;line-height:1.75;color:#e7f2ff!important;max-width:650px}
    /* High-contrast landing hero text: protect it from global Streamlit theme rules. */
    [data-testid="stMain"] section.site-hero .site-hero-inner h1,
    section.site-hero .site-hero-inner h1{
      color:#fff!important;-webkit-text-fill-color:#fff!important;
      opacity:1!important;visibility:visible!important;mix-blend-mode:normal!important;
      text-shadow:0 4px 18px rgba(0,0,0,.68)!important;font-weight:850!important;
    }
    [data-testid="stMain"] section.site-hero .site-hero-inner p,
    section.site-hero .site-hero-inner p{
      color:#f3f7ff!important;-webkit-text-fill-color:#f3f7ff!important;
      opacity:1!important;visibility:visible!important;
      text-shadow:0 2px 10px rgba(0,0,0,.6)!important;
    }
    [data-testid="stMain"] section.site-hero .site-hero-inner .site-kicker,
    section.site-hero .site-hero-inner .site-kicker{
      color:#8ff4ec!important;-webkit-text-fill-color:#8ff4ec!important;opacity:1!important;
    }
    .site-section{padding:30px 0 22px;scroll-margin-top:100px}
    .site-section h2{font-size:1.8rem!important;margin:4px 0 15px}
    .site-lead{font-size:1rem;line-height:1.8;max-width:950px}
    .site-card{height:100%;min-height:190px;position:relative;display:flow-root;box-sizing:border-box;margin-bottom:30px;background:linear-gradient(145deg,#ffffff,#f5f8ff);border:1px solid #ffffff;border-radius:19px;padding:23px;box-shadow:0 16px 30px #102a5614,0 5px 10px #102a560b,inset 0 1px 0 #fff;transform:perspective(900px) rotateX(2deg);transition:transform .25s ease,box-shadow .25s ease}
    .site-card:hover{transform:perspective(900px) translateY(-5px) rotateX(3deg) rotateY(-1deg);box-shadow:0 25px 45px #102a5626,0 8px 15px #102a5612}
    .stAlert{background:#eef4ff!important;border:1px solid #d5e2f5!important;border-radius:14px!important;box-shadow:0 8px 20px #102a560c!important}
    .stAlert p,.stAlert div{color:#233957!important}
    [data-testid="stAlert"]{background:#eef4ff!important}
    /* About section navigation and content panels */
    .about-page{display:none}
    .about-page:target{display:block}
    body:has(#about-company:target) .about-page,
    body:has(#about-vision:target) .about-page,
    body:has(#about-team:target) .about-page,
    body:has(#about-members:target) .about-page,
    body:has(#about-links:target) .about-page{display:block}
    body:has(#about:target) .site-hero,
    body:has(#about-company:target) .site-hero,
    body:has(#about-vision:target) .site-hero,
    body:has(#about-team:target) .site-hero,
    body:has(#about-members:target) .site-hero,
    body:has(#about-links:target) .site-hero,
    body:has(#about:target) .home-intro,
    body:has(#about-company:target) .home-intro,
    body:has(#about-vision:target) .home-intro,
    body:has(#about-team:target) .home-intro,
    body:has(#about-members:target) .home-intro,
    body:has(#about-links:target) .home-intro{display:none}
    .about-subnav{display:flex;flex-wrap:wrap;gap:12px;justify-content:flex-start;padding:18px;background:#fff;border:1px solid #e3eaf3;border-radius:16px;margin:18px 0 26px}
    .about-subnav a{display:inline-flex;align-items:center;justify-content:center;padding:12px 17px;border-radius:10px;background:#edf3fb;color:#19365d!important;text-decoration:none;font-weight:800;font-size:.92rem}
    .about-subnav a:hover{background:#173d78;color:#fff!important}
    .about-content{display:none;padding:26px 28px;margin:18px 0;background:#fff;border:1px solid #e3eaf3;border-radius:18px;box-shadow:0 12px 28px #102a560d}
    .about-content:target{display:block}
    .about-content h2{font-size:1.65rem!important;color:#17365d!important;margin:0 0 14px}
    .about-content h3{font-size:1.12rem!important;color:#17365d!important;margin:18px 0 8px}
    .about-content p,.about-content li{color:#526780;line-height:1.75}
    .about-content .about-back{display:inline-block;margin-top:12px;color:#ef4b16!important;font-weight:800;text-decoration:none}
    .about-team-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;margin-top:18px}
    .about-team-card{padding:20px;border:1px solid #e4ebf5;border-radius:14px;background:#f7faff}
    .about-team-card strong{display:block;color:#17365d;margin-bottom:6px}
    @media(max-width:800px){.about-team-grid{grid-template-columns:1fr}.about-content{padding:20px}}
    /* About opens as a submenu; content appears only after a submenu item is selected */
    .about-page{display:none;padding:18px 2% 42px}
    .about-page:target{display:block}
    .about-subnav{display:flex;align-items:center;justify-content:space-around;gap:10px;flex-wrap:wrap;padding:22px 16px;margin:0 0 26px;background:#fff;border:1px solid #e3eaf3;border-radius:16px;box-shadow:0 10px 26px #102a5612}
    .about-subnav a{color:#26364b!important;text-decoration:none;font-weight:850;font-size:1rem;padding:13px 18px;border-radius:9px;white-space:nowrap}
    .about-subnav a:hover{background:#eaf2ff;color:#ef4b16!important}
    .about-content{display:none;scroll-margin-top:110px;margin:0;padding:26px 10px;background:transparent;border:0;box-shadow:none}
    .about-content:target{display:block}
    body:has(#about:target) .site-hero{display:none}
    .about-page{padding:34px 2% 48px;margin:30px 0 36px;background:linear-gradient(145deg,#f8fbff,#edf3fa);border:1px solid #e4ebf5;border-radius:24px;box-shadow:0 18px 38px #102a5612}
    .about-hero{position:relative;isolation:isolate;display:flex;align-items:center;min-height:330px;overflow:hidden;margin:0 0 28px;padding:56px 6%;border-radius:20px;background:linear-gradient(90deg,rgba(7,20,43,.82),rgba(7,20,43,.42),rgba(7,20,43,.12)),url("https://images.unsplash.com/photo-1521737711867-e3b97375f902?auto=format&fit=crop&w=2000&q=85") center 42%/cover no-repeat;box-shadow:0 18px 38px #102a5628}
    .about-hero-copy{position:relative;z-index:1;max-width:700px;color:#fff}
    .about-hero-kicker{font-size:.82rem;font-weight:800;letter-spacing:.18em;text-transform:uppercase;color:#79e4e4;margin:0 0 14px}
    .about-hero h1{font-size:clamp(2.8rem,5vw,4.6rem)!important;line-height:1.05!important;font-weight:850!important;color:#fff!important;margin:0 0 14px;text-shadow:0 3px 18px #0007}
    .about-hero h1{position:relative!important;display:block!important;width:fit-content;max-width:100%;left:0;animation:about-title-left-right 2.6s ease-in-out infinite alternate!important}
    @keyframes about-title-left-right{from{left:0}to{left:64px}}
    @media(max-width:700px){.about-hero h1{animation-name:about-title-mobile!important}}
    @keyframes about-title-mobile{from{left:0}to{left:24px}}
    @media(prefers-reduced-motion:reduce){.about-hero h1{animation:none!important;left:0}}
    .about-hero p{font-size:1.08rem;line-height:1.7;color:#f2f7ff!important;max-width:650px;margin:0}
    @media(max-width:700px){.about-hero{min-height:260px;padding:38px 7%;background-position:center}.about-hero h1{font-size:2.5rem!important}.about-hero p{font-size:.98rem}}

    .about-heading{padding:12px 14px 24px}
    .about-heading .site-kicker{color:#087f91}
    .about-heading h2{font-size:2rem!important;color:#172e50;margin:8px 0}
    .about-heading p{color:#526780;max-width:820px;line-height:1.7}
    .about-subnav{display:flex;align-items:center;justify-content:space-around;gap:12px;flex-wrap:wrap;padding:18px 14px;margin:4px 0 28px;background:#fff;border:1px solid #e3eaf3;border-radius:16px;box-shadow:0 9px 22px #102a5610}
    .about-subnav a{color:#26364b!important;text-decoration:none;font-weight:850;font-size:.9rem;padding:10px 14px;border-radius:9px;white-space:nowrap}
    .about-subnav a:hover{background:#eaf2ff;color:#ef4b16!important}
    .about-us-page{padding:8px 10px 28px}
    .about-us-hero{position:relative;overflow:hidden;display:flex;align-items:center;justify-content:space-between;gap:28px;min-height:300px;padding:48px 5%;border-radius:22px;background:radial-gradient(circle at 82% 20%,#ff7a32 0%,transparent 24%),linear-gradient(115deg,#101d3d 0%,#173d78 58%,#087f91 100%);box-shadow:0 22px 44px #102a5630;color:#fff}
    .about-us-hero-copy{position:relative;z-index:2;max-width:680px}.about-us-hero-copy span,.about-strategy>div>span,.about-purpose-card>span{font-size:.76rem;letter-spacing:.16em;font-weight:900;color:#71e0d5}
    .about-us-hero-copy h2{font-size:2.6rem!important;color:#fff!important;margin:12px 0}.about-us-hero-copy p{max-width:620px;color:#e5eefc;line-height:1.8;font-size:1.05rem}
    .about-us-orbit{position:relative;flex:0 0 190px;width:190px;height:190px;border:1px solid #ffffff44;border-radius:50%;display:grid;place-items:center;box-shadow:0 0 55px #35c9d855,inset 0 0 30px #ffffff18}
    .about-us-orbit-core{width:112px;height:112px;border-radius:28px;display:grid;place-items:center;background:linear-gradient(145deg,#ff8b42,#ef4b16);font-size:2.1rem;font-weight:900;color:#fff;box-shadow:0 18px 30px #07142e66;transform:rotate(-10deg)}
    .about-us-orbit i,.about-us-orbit b{position:absolute;width:13px;height:13px;border-radius:50%;background:#7ce5da;box-shadow:0 0 18px #7ce5da}.about-us-orbit i{top:15px;right:32px}.about-us-orbit b{bottom:18px;left:23px;background:#ffb36f}
    .about-ecosystem{max-width:1180px;margin:0 auto 34px;padding:30px 28px;border:1px solid #dce7f5;border-radius:22px;background:linear-gradient(145deg,#fff,#f2f7ff);box-shadow:0 14px 32px #102a5612}
    .about-ecosystem-heading{text-align:center;max-width:780px;margin:0 auto 24px}
    .about-ecosystem-heading>span{font-size:.74rem;letter-spacing:.15em;font-weight:900;color:#087f91}
    .about-ecosystem-heading h2{font-size:clamp(1.65rem,3vw,2.25rem)!important;color:#17365d!important;margin:9px 0}
    .about-ecosystem-heading p{color:#526780!important;line-height:1.7;margin:0}
    .about-ecosystem-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px}
    .about-ecosystem-grid article{padding:21px 18px;border:1px solid #dce7f5;border-radius:16px;background:#fff;box-shadow:0 7px 0 #e3ebf5,0 13px 22px #102a560c}
    .about-ecosystem-grid b{font-size:.68rem;letter-spacing:.08em;color:#087f91}
    .about-ecosystem-grid h3{font-size:1.08rem!important;color:#17365d!important;margin:11px 0 8px}
    .about-ecosystem-grid p{font-size:.9rem;line-height:1.65;color:#526780!important;margin:0}
    @media(max-width:900px){.about-ecosystem-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
    @media(max-width:560px){.about-ecosystem{padding:22px 16px}.about-ecosystem-grid{grid-template-columns:1fr}}
    .about-purpose-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:22px;margin:30px 0}
    .about-purpose-card{padding:30px;border-radius:18px;background:linear-gradient(145deg,#fff,#f0f5fc);border:1px solid #e1eaf5;box-shadow:0 15px 30px #102a5614;min-height:190px}
    .about-purpose-card>span{color:#087f91}.about-purpose-card h3{color:#17365d;font-size:1.35rem;margin:12px 0}.about-purpose-card p{color:#526780;line-height:1.75;margin:0}
    .about-strategy{display:grid;grid-template-columns:.8fr 1.2fr;gap:28px;align-items:center;padding:34px;border-radius:20px;background:linear-gradient(130deg,#101d3d,#183c70);box-shadow:0 18px 34px #102a5626;color:white;margin:26px 0}
    .about-strategy h3{font-size:1.8rem;color:white;margin:10px 0}.about-strategy p{color:#cbd9ee}
    .about-strategy ol{margin:0;padding-left:26px;color:#f0f5ff;line-height:2.1}.about-strategy li{padding-left:8px}
    @media(max-width:850px){.about-us-hero{padding:32px 24px;min-height:250px}.about-us-orbit{flex-basis:120px;width:120px;height:120px}.about-us-orbit-core{width:76px;height:76px;font-size:1.5rem}.about-purpose-grid,.about-strategy{grid-template-columns:1fr}.about-us-hero-copy h2{font-size:2rem!important}}
    .about-content{scroll-margin-top:100px;margin:20px 10px;padding:26px 28px;background:#fff;border:1px solid #e5ebf3;border-radius:18px;box-shadow:0 12px 28px #102a560d}
    .about-content h3{color:#17365d;margin:0 0 10px;font-size:1.25rem}
    .about-content p{color:#526780;line-height:1.75;margin:0}
    @media(max-width:850px){.about-page{padding:22px 10px}.about-subnav{justify-content:flex-start}.about-content{padding:20px;margin:16px 4px}}
    .site-section{clear:both;padding:38px 0 28px;scroll-margin-top:100px}
    @media(max-width:850px){.site-card{min-height:0;margin-bottom:22px}}
    .site-card h3{font-size:1.08rem;margin:0 0 9px;color:#172e50}
    .site-card p{line-height:1.65;margin-bottom:0}
    .impact-card{background:linear-gradient(145deg,#fff,#eaf1ff);border:1px solid #fff;border-radius:16px;padding:18px 12px;text-align:center;min-height:105px;box-shadow:0 12px 24px #102a5618,inset 0 1px 0 #fff;transform:perspective(700px) rotateX(5deg)}
    .impact-card strong{display:block;font-size:1.35rem;color:#153b70;font-family:'Manrope',sans-serif}
    .impact-card span{font-size:.76rem;font-weight:700;color:#64748b}
    .empty-state{display:flex;align-items:center;gap:18px;width:100%;box-sizing:border-box;padding:24px 26px;margin:18px 0 30px;border:1px solid #dce7f5;border-radius:18px;background:linear-gradient(135deg,#f7faff 0%,#edf4ff 55%,#f9fbff 100%);box-shadow:0 12px 28px #102a5614,inset 0 1px 0 #fff;color:#193454!important}
    .empty-state strong{display:block;color:#17365d!important;font-size:1rem;font-weight:800;margin-bottom:6px}
    .empty-state p{color:#526780!important;font-size:.92rem;line-height:1.6;margin:0}
    .empty-state-icon{display:flex;align-items:center;justify-content:center;flex:0 0 46px;width:46px;height:46px;border-radius:14px;background:linear-gradient(145deg,#173b70,#087f91);color:#fff;font-size:1.45rem;box-shadow:0 7px 16px #123b7040}
    .scheme-card{border-top:4px solid #ef4b16}
    .quote-card{background:#f0f5fb;border-radius:22px;padding:22px;height:100%;box-shadow:0 14px 28px #102a5618}
    .site-footer{background:linear-gradient(130deg,#0d1235,#123e70);color:#e8effa;padding:30px;border-radius:20px;margin-top:28px;box-shadow:0 20px 42px #102a562b,inset 0 1px 0 #ffffff35}
    .site-footer p{color:#d5dfef!important}
    @media(max-width:1050px){.site-nav{gap:18px;padding:12px 16px}.site-logo{flex-basis:170px;min-width:160px}.site-logo img{width:170px}.site-links{gap:12px}.site-links a{font-size:.82rem}}\n    @media(max-width:850px){.site-nav{align-items:flex-start;flex-direction:column}.site-logo img{width:180px}.site-links{justify-content:flex-start;flex-wrap:wrap;gap:14px}.site-links a{font-size:.9rem}.site-hero{padding:38px 25px;min-height:350px}.site-hero:before{right:-12%;top:55%;width:250px;height:250px}.site-hero:after{right:9%;top:58%;width:125px;height:125px}.site-hero h1{font-size:2.15rem!important}.site-section{padding-top:20px}}

    .home-intro{
      margin:26px 0 12px;
      padding:30px 38px;
      border:1px solid rgba(26,45,83,.08);
      border-radius:22px;
      background:linear-gradient(135deg,#ffffff 0%,#f1f6fb 100%);
      box-shadow:0 12px 32px rgba(18,35,75,.07);
    }
    .home-intro-copy{max-width:900px;margin:0 auto;text-align:center}
    .home-intro h2{font-size:clamp(25px,3vw,34px);line-height:1.2;color:#172554;margin:10px 0 12px;font-weight:800}
    .home-intro p{font-size:16px;line-height:1.75;color:#526176;margin:0 auto;max-width:780px}
    /* Final desktop navigation alignment: compact logo-to-menu spacing and no trailing blank area. */
    .site-nav{
      justify-content:flex-start!important;
      gap:18px!important;
      padding:12px 20px!important;
      min-height:76px;
      box-sizing:border-box;
    }
    .site-logo{
      flex:0 0 205px!important;
      width:205px;
      min-width:205px!important;
      margin:0!important;
    }
    .site-logo img{
      display:block;
      width:205px!important;
      max-width:100%;
      max-height:64px;
      object-fit:contain;
    }
    .site-links{
      flex:1 1 auto!important;
      width:auto;
      min-width:0;
      margin:0!important;
      display:flex;
      align-items:center;
      justify-content:space-between!important;
      gap:clamp(8px,1vw,16px)!important;
      flex-wrap:nowrap!important;
    }
    .site-links a{
      flex:0 0 auto;
      font-size:14px!important;
      line-height:1.2;
      font-weight:750!important;
      letter-spacing:.01em;
      padding:10px 1px!important;
    }
    .site-links a:last-child{
      font-size:14px!important;
      padding:12px 22px!important;
      margin-left:2px;
      border-radius:10px;
    }
    @media(max-width:1100px) and (min-width:851px){
      .site-nav{gap:12px!important;padding:10px 14px!important}
      .site-logo{flex-basis:165px!important;width:165px;min-width:165px!important}
      .site-logo img{width:165px!important}
      .site-links{gap:7px!important}
      .site-links a{font-size:12px!important}
      .site-links a:last-child{font-size:12px!important;padding:10px 15px!important}
    }
    @media(max-width:850px){
      .site-nav{align-items:flex-start!important;flex-direction:column!important;gap:8px!important}
      .site-logo{flex:0 0 auto!important;width:180px;min-width:0!important}
      .site-logo img{width:180px!important}
      .site-links{width:100%;flex:0 0 auto!important;justify-content:flex-start!important;flex-wrap:wrap!important;gap:8px 18px!important;margin:0!important}
      .site-links a{font-size:13px!important}
    }

    /* About navigation: vertical zigzag cards with a subtle 3D lift */
    .about-page{
      perspective:1400px;
      padding:34px 3% 48px;
      background:linear-gradient(145deg,#f8fbff 0%,#edf3fb 100%);
      border:1px solid #e1eaf5;
      border-radius:26px;
      box-shadow:0 22px 48px #102a5618,inset 0 1px 0 #fff;
    }
    .about-heading{max-width:900px;margin:0 auto 20px;text-align:center}
    .about-heading h2{font-size:clamp(1.8rem,3vw,2.35rem)!important;line-height:1.18}
    .about-heading p{margin:0 auto;font-size:1rem}
    .about-subnav{
      display:flex!important;
      flex-direction:column!important;
      align-items:stretch!important;
      justify-content:flex-start!important;
      gap:14px!important;
      max-width:900px;
      margin:24px auto 34px!important;
      padding:8px 0!important;
      background:transparent!important;
      border:0!important;
      box-shadow:none!important;
    }
    .about-subnav a{
      display:flex!important;
      align-items:center;
      width:min(78%,650px);
      min-height:62px;
      box-sizing:border-box;
      padding:16px 24px!important;
      border:1px solid #dce7f5;
      border-radius:15px!important;
      background:linear-gradient(145deg,#fff 0%,#edf4ff 100%)!important;
      color:#17365d!important;
      font-size:1rem!important;
      font-weight:850!important;
      text-decoration:none!important;
      white-space:normal!important;
      box-shadow:0 10px 0 #d8e3f2,0 16px 26px #102a5618,inset 0 1px 0 #fff;
      transform:perspective(900px) rotateX(3deg) translateZ(0);
      transition:transform .22s ease,box-shadow .22s ease,background .22s ease;
    }
    .about-subnav a:nth-child(odd){align-self:flex-start}
    .about-subnav a:nth-child(even){align-self:flex-end}
    .about-subnav a:hover{
      background:linear-gradient(135deg,#173d78,#087f91)!important;
      color:#fff!important;
      border-color:#2b6da0;
      transform:perspective(900px) translateY(-5px) rotateX(0) rotateY(-2deg);
      box-shadow:0 5px 0 #0d315d,0 22px 34px #102a5630;
    }
    .about-content{
      max-width:980px;
      margin:24px auto!important;
      padding:32px 36px!important;
      border:1px solid #e0e9f5!important;
      border-radius:22px!important;
      background:linear-gradient(145deg,#fff 0%,#f4f8ff 100%)!important;
      box-shadow:0 9px 0 #dce6f3,0 22px 42px #102a561a,inset 0 1px 0 #fff!important;
      transform:perspective(1200px) rotateX(1deg);
      animation:aboutPanelIn .35s ease both;
    }
    .about-content h2{font-size:1.8rem!important;margin-bottom:18px!important}
    .about-content h3{font-size:1.16rem!important}
    .about-content p,.about-content li{font-size:1rem;line-height:1.8}
    .about-team-grid{gap:18px}
    .about-team-card{
      min-height:115px;
      border:1px solid #dce7f5;
      border-radius:16px;
      background:linear-gradient(145deg,#fff,#eef4fc);
      box-shadow:0 7px 0 #dce6f3,0 13px 24px #102a5614;
      transition:transform .2s ease,box-shadow .2s ease;
    }
    .about-team-card:hover{
      transform:translateY(-5px) rotateY(-2deg);
      box-shadow:0 4px 0 #dce6f3,0 20px 30px #102a5620;
    }
    .about-back{
      padding:10px 15px;
      border-radius:9px;
      background:#fff2eb;
    }
    @keyframes aboutPanelIn{
      from{opacity:0;transform:perspective(1200px) translateY(12px) rotateX(3deg)}
      to{opacity:1;transform:perspective(1200px) translateY(0) rotateX(1deg)}
    }
    @media(max-width:700px){
      .about-subnav a{width:94%;min-height:54px;padding:14px 17px!important}
      .about-content{padding:22px 20px!important}
      .about-team-grid{grid-template-columns:1fr}
    }
    .about-main-kicker{font-size:1rem!important;letter-spacing:.2em!important;font-weight:900!important;color:#087f91!important;margin-bottom:18px!important}
    .about-heading h2{font-size:clamp(2.15rem,4vw,3rem)!important;font-weight:850!important;line-height:1.15!important}
    .about-heading p{font-size:1.12rem!important;line-height:1.8!important}
    .about-home-link,.about-home-nav{
      display:inline-flex!important;align-items:center;justify-content:center;
      margin:16px 8px 0;padding:12px 20px!important;border-radius:12px!important;
      color:#fff!important;background:linear-gradient(135deg,#ff7a24,#ef4b16)!important;
      font-size:1rem!important;font-weight:850!important;text-decoration:none!important;
      box-shadow:0 6px 0 #c83c12,0 12px 22px #ef4b1630!important;
      transition:transform .2s ease,box-shadow .2s ease;
    }
    .about-home-link:hover,.about-home-nav:hover{
      color:#fff!important;transform:translateY(-3px);
      box-shadow:0 3px 0 #c83c12,0 16px 26px #ef4b1640!important;
    }
    .about-actions{display:flex;flex-wrap:wrap;gap:10px;margin-top:22px}
    .about-actions .about-back{margin:0!important}
    .about-back-home{color:#fff!important;background:linear-gradient(135deg,#ff7a24,#ef4b16)!important;padding:11px 17px!important;border-radius:10px;text-decoration:none!important}
    .about-content:target{display:block!important;scroll-margin-top:28px}
    .about-content h2{font-size:clamp(1.7rem,3vw,2.2rem)!important;font-weight:850!important}
    .about-content h3{font-size:1.3rem!important;font-weight:800!important}
    .about-content p,.about-content li{font-size:1.06rem!important;line-height:1.85!important}
    @media(max-width:700px){
      .about-heading h2{font-size:2rem!important}
      .about-heading p{font-size:1rem!important}
      .about-home-link{font-size:.95rem!important}
      .about-actions{flex-direction:column;align-items:flex-start}
    }

    /* About page full-bleed layout: remove the outer white panel and side gutters. */
    [data-testid="stMain"] .block-container:has(#about:target),
    [data-testid="stMain"] .block-container:has(#about-company:target),
    [data-testid="stMain"] .block-container:has(#about-vision:target),
    [data-testid="stMain"] .block-container:has(#about-team:target),
    [data-testid="stMain"] .block-container:has(#about-members:target),
    [data-testid="stMain"] .block-container:has(#about-links:target){
      max-width:none!important;
      padding-left:0!important;
      padding-right:0!important;
    }
    .about-page{
      width:100%!important;
      box-sizing:border-box!important;
      margin:0!important;
      padding:0 0 42px!important;
      background:transparent!important;
      border:0!important;
      border-radius:0!important;
      box-shadow:none!important;
    }
    .about-hero{
      width:100vw!important;
      min-height:calc(100vh - 105px)!important;
      box-sizing:border-box!important;
      margin:0 0 28px calc(50% - 50vw)!important;
      padding:clamp(48px,8vh,100px) clamp(28px,8vw,120px)!important;
      border-radius:0!important;
      background-position:center!important;
    }
    .about-subnav,.about-content{
      margin-left:clamp(16px,4vw,64px)!important;
      margin-right:clamp(16px,4vw,64px)!important;
    }
    @media(max-width:700px){
      .about-hero{min-height:72vh!important;padding:42px 24px!important}
    }

    /* About navigation stays in one full-width row; content cards form the zigzag layout */
    .about-page{width:100%!important;max-width:none!important;box-sizing:border-box!important;background:transparent!important;border:0!important;box-shadow:none!important;padding:28px clamp(16px,3vw,48px) 54px!important}
    .about-subnav{width:100%!important;max-width:none!important;box-sizing:border-box!important;display:flex!important;flex-direction:row!important;flex-wrap:wrap!important;align-items:center!important;justify-content:space-between!important;gap:12px!important;margin:24px 0 34px!important;padding:18px!important;background:#fff!important;border:1px solid #e2eaf5!important;border-radius:18px!important;box-shadow:0 12px 30px #142b4c12!important}
    .about-subnav a{flex:1 1 175px!important;text-align:center!important;border-radius:12px!important;padding:15px 12px!important;background:#edf4ff!important;color:#18345b!important;font-weight:850!important}
    .about-subnav a:hover{background:#173d78!important;color:#fff!important}
    .about-content{display:none!important;position:relative;box-sizing:border-box!important;width:76%!important;max-width:none!important;padding:30px 34px!important;margin:28px 0!important;border:1px solid transparent!important;border-radius:22px!important;box-shadow:0 18px 36px #142b4c16,0 5px 12px #142b4c0b!important;transition:transform .25s ease,box-shadow .25s ease!important;scroll-margin-top:110px}
    .about-content:target{display:block!important}
    .about-content:hover{transform:translateY(-5px);box-shadow:0 24px 42px #142b4c22!important}
    #about-company{margin-left:0!important;margin-right:auto!important;background:linear-gradient(135deg,#e5f3ff,#f7fbff)!important;border-color:#b9dcff!important;border-left:7px solid #1688e8!important}
    #about-vision{margin-left:auto!important;margin-right:0!important;background:linear-gradient(135deg,#fff0e2,#fffaf5)!important;border-color:#ffd2a8!important;border-right:7px solid #f07824!important}
    #about-team{margin-left:0!important;margin-right:auto!important;background:linear-gradient(135deg,#e5f8ed,#f7fff9)!important;border-color:#b8e8ca!important;border-left:7px solid #19a45b!important}
    #about-members{margin-left:auto!important;margin-right:0!important;background:linear-gradient(135deg,#f2e9ff,#fcf9ff)!important;border-color:#ddc7ff!important;border-right:7px solid #8950dc!important}
    #about-links{margin-left:0!important;margin-right:auto!important;background:linear-gradient(135deg,#ffe8f1,#fff8fb)!important;border-color:#ffc5dc!important;border-left:7px solid #e83e86!important}
    .about-content h2{font-size:clamp(1.55rem,2.4vw,2rem)!important;font-weight:850!important;margin-bottom:18px!important}
    .about-content h3{font-size:1.15rem!important;font-weight:800!important}
    .about-content p,.about-content li{font-size:1.02rem!important;line-height:1.85!important;color:#354963!important}
    .about-team-card{background:#ffffffc9!important;border-radius:16px!important;box-shadow:0 8px 18px #142b4c0b!important}
    .about-home-wrap{display:flex!important;justify-content:center!important;align-items:center!important;margin:48px auto 10px!important}
    .about-home-button{display:inline-flex;align-items:center;justify-content:center;min-width:230px;padding:17px 32px;border-radius:999px;background:linear-gradient(110deg,#142e63,#5425a8)!important;color:#fff!important;text-decoration:none!important;font-size:1.05rem;font-weight:850;box-shadow:0 12px 26px #30206c40,0 4px 0 #f07824;transition:transform .2s ease,box-shadow .2s ease}
    .about-home-button:hover{transform:translateY(-4px);box-shadow:0 18px 32px #30206c55,0 4px 0 #f07824}
    .about-impact{margin:56px 0 0;padding:42px clamp(20px,4vw,56px);border-radius:24px;background:linear-gradient(125deg,#102b59,#164b78 58%,#087f91);color:#fff;box-shadow:0 20px 44px #102a5630}
    .about-impact .site-kicker,.about-impact h2{color:#fff!important}
    .about-impact h2{font-size:clamp(1.7rem,3vw,2.4rem)!important;margin:10px 0 24px!important}
    .about-impact-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:16px}
    .about-impact .impact-card{min-height:112px;display:flex;flex-direction:column;justify-content:center;align-items:center;gap:8px;padding:18px;background:#ffffff18;border:1px solid #ffffff35;border-radius:17px;color:#fff;text-align:center;backdrop-filter:blur(8px)}
    .about-impact .impact-card strong{font-size:2rem;color:#fff}
    .about-impact .impact-card span{font-size:.92rem;color:#e7f5ff}
    .about-impact .site-footer{margin-top:28px;padding:22px 0 0;border-top:1px solid #ffffff35;color:#e7f5ff}
    @media(max-width:760px){.about-impact-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
    @media(max-width:430px){.about-impact-grid{grid-template-columns:1fr}}
    @media(max-width:760px){.about-content{width:94%!important;padding:22px!important;margin:20px auto!important}.about-subnav{justify-content:center!important}.about-subnav a{flex:1 1 135px!important}}
    
/* PRAGYAN AI BRAND SYSTEM: shared by Startup and Incubator workspaces */
:root{
 --brand-purple:#160b3d;--brand-purple-2:#28105c;--brand-orange:#ff4b12;
 --brand-orange-2:#ff762e;--brand-cream:#fffaf4;--brand-ink:#211747;
 --brand-muted:#655d78;--brand-line:#eadfd8;--brand-panel:#ffffff;
}
html,body,[class*="css"],.stApp{font-family:'DM Sans',sans-serif!important}
.stApp,[data-testid="stAppViewContainer"],[data-testid="stMain"]{
 background:var(--brand-cream)!important;color:var(--brand-ink)!important
}
[data-testid="stMain"] .block-container{background:transparent!important}
[data-testid="stMain"] h1,[data-testid="stMain"] h2,[data-testid="stMain"] h3,
[data-testid="stMain"] h4,[data-testid="stMain"] [data-testid="stMarkdownContainer"] strong{
 color:var(--brand-purple)!important
}
[data-testid="stMain"] p,[data-testid="stMain"] li,[data-testid="stMain"] label,
[data-testid="stMain"] .stCaption,[data-testid="stMain"] small{
 color:var(--brand-muted)!important;opacity:1!important
}
[data-testid="stMain"] [data-testid="stAlert"],
[data-testid="stMain"] [data-testid="stNotification"],
[data-testid="stMain"] [data-testid="stExpander"],
[data-testid="stMain"] [data-testid="stVerticalBlockBorderWrapper"],
[data-testid="stMain"] [data-testid="stForm"],
[data-testid="stMain"] [data-testid="stMetric"]{
 background:#fff!important;color:var(--brand-ink)!important;
 border:1px solid var(--brand-line)!important;border-radius:15px!important;
 box-shadow:0 5px 18px #160b3d0c!important
}
[data-testid="stMain"] [data-testid="stAlert"] *,
[data-testid="stMain"] [data-testid="stNotification"] *{
 color:var(--brand-ink)!important;opacity:1!important
}
[data-testid="stMain"] [data-testid="stMetricLabel"] *,
[data-testid="stMain"] [data-testid="stMetricValue"] *{opacity:1!important}
[data-testid="stMain"] [data-testid="stMetricValue"] *{color:var(--brand-purple)!important}
[data-testid="stMain"] input,[data-testid="stMain"] textarea,
[data-testid="stMain"] [data-baseweb="select"]>div,
[data-testid="stMain"] [data-baseweb="input"]>div{
 background:#fff!important;color:var(--brand-ink)!important;
 border:1px solid #d8cbdc!important;border-radius:10px!important
}
[data-testid="stMain"] input::placeholder,[data-testid="stMain"] textarea::placeholder{
 color:#81788f!important;opacity:1!important
}
[data-testid="stSidebar"]{
 background:linear-gradient(180deg,#10072e 0%,#1c0d49 65%,#2a1058 100%)!important;
 border-right:1px solid #3b2866!important
}
[data-testid="stSidebar"] *{color:#fff!important;opacity:1!important}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p{color:#f7efff!important}
[data-testid="stSidebar"] [data-testid="stButton"] button{
 background:#ffffff0c!important;color:#fff!important;border:1px solid #ffffff35!important;
 border-radius:11px!important;min-height:43px!important;font-weight:700!important
}
[data-testid="stSidebar"] [data-testid="stButton"] button:hover{
 background:#ffffff20!important;border-color:var(--brand-orange)!important
}
[data-testid="stSidebar"] [data-testid="stButton"] button[kind="primary"]{
 background:linear-gradient(100deg,var(--brand-orange),#ff762e)!important;
 color:#fff!important;border-color:#ff9a69!important;box-shadow:0 7px 18px #08021f66!important
}
[data-testid="stMain"] .stButton>button,[data-testid="stMain"] .stFormSubmitButton>button{
 background:linear-gradient(105deg,var(--brand-orange),#ff762e)!important;
 border:1px solid var(--brand-orange)!important;color:#fff!important;
 border-radius:10px!important;font-weight:800!important
}
[data-testid="stMain"] .stButton>button *,[data-testid="stMain"] .stFormSubmitButton>button *{
 color:#fff!important;opacity:1!important
}
[data-testid="stMain"] .stButton>button:hover,[data-testid="stMain"] .stFormSubmitButton>button:hover{
 background:var(--brand-purple)!important;border-color:var(--brand-purple)!important
}
.hero,[data-testid="stMain"] .hero{
 background:linear-gradient(112deg,#160b3d 0%,#28105c 68%,#4b1b75 100%)!important;
 border:1px solid #4c327a!important;box-shadow:0 12px 30px #160b3d20!important
}
[data-testid="stMain"] .hero h1,[data-testid="stMain"] .hero h2,
[data-testid="stMain"] .hero h3,[data-testid="stMain"] .hero p,
[data-testid="stMain"] .hero .eyebrow{color:#fff!important;opacity:1!important}
[data-testid="stMain"] .hero strong,.hero strong{color:#ff7a42!important}
.workspace-page-heading{border-bottom:1px solid var(--brand-line)!important}
.workspace-page-kicker,.section-kicker{color:#d94a1b!important}
.status{background:#fff0e8!important;color:#a8330b!important;border:1px solid #ffd0ba!important}
hr{border-color:var(--brand-line)!important}

/* Final About-page readability and layout correction */
    [data-testid="stMain"] .about-hero{
      min-height:360px!important;
      height:auto!important;
      width:100%!important;
      margin:0 0 24px!important;
      padding:56px clamp(24px,6vw,88px)!important;
      border-radius:20px!important;
      background:linear-gradient(112deg,rgba(9,28,59,.96),rgba(18,67,119,.88),rgba(8,127,145,.72)),url("https://images.unsplash.com/photo-1521737711867-e3b97375f902?auto=format&fit=crop&w=2000&q=85") center 42%/cover no-repeat!important;
    }
    [data-testid="stMain"] .about-hero-copy{max-width:760px!important}
    [data-testid="stMain"] .about-hero h1{
      color:#fff!important;-webkit-text-fill-color:#fff!important;
      opacity:1!important;visibility:visible!important;mix-blend-mode:normal!important;
      position:static!important;left:auto!important;animation:none!important;
      font-size:clamp(2.3rem,4vw,3.8rem)!important;line-height:1.12!important;
      text-shadow:0 3px 16px rgba(0,0,0,.65)!important;
    }
    [data-testid="stMain"] .about-hero p{
      color:#fff!important;-webkit-text-fill-color:#fff!important;
      opacity:1!important;visibility:visible!important;
      font-size:1.08rem!important;line-height:1.8!important;
      text-shadow:0 2px 10px rgba(0,0,0,.65)!important;
    }
    [data-testid="stMain"] .about-hero-kicker{
      color:#8ff4ec!important;-webkit-text-fill-color:#8ff4ec!important;opacity:1!important;
    }
    [data-testid="stMain"] .about-ecosystem{
      display:block!important;visibility:visible!important;opacity:1!important;
      margin:0 auto 30px!important;max-width:1240px!important;
    }
    [data-testid="stMain"] .about-ecosystem-grid article,
    [data-testid="stMain"] .about-ecosystem-grid h3,
    [data-testid="stMain"] .about-ecosystem-grid p{
      visibility:visible!important;opacity:1!important;
    }
    @media(max-width:700px){
      [data-testid="stMain"] .about-hero{min-height:320px!important;padding:38px 24px!important}
      [data-testid="stMain"] .about-hero h1{font-size:2.25rem!important}
      [data-testid="stMain"] .about-hero p{font-size:1rem!important}
    }

    /* Match the profile page: navy, blue, cyan and white. No orange accents on About. */
    [data-testid="stMain"] .about-page,
    [data-testid="stMain"] .about-page *{box-sizing:border-box!important}
    [data-testid="stMain"] .about-hero{
      background:linear-gradient(112deg,rgba(8,30,68,.97),rgba(20,76,143,.93),rgba(5,132,157,.82))!important;
      border:1px solid #2b78bd!important;
    }
    [data-testid="stMain"] .about-hero h1,
    [data-testid="stMain"] .about-hero p,
    [data-testid="stMain"] .about-ecosystem-heading h2,
    [data-testid="stMain"] .about-impact h2{
      color:#fff!important;-webkit-text-fill-color:#fff!important;opacity:1!important;visibility:visible!important;
    }
    [data-testid="stMain"] .about-hero p{max-width:720px!important}
    [data-testid="stMain"] .about-ecosystem-heading{padding:10px 12px!important}
    [data-testid="stMain"] .about-ecosystem-heading>span,
    [data-testid="stMain"] .about-ecosystem-grid b,
    [data-testid="stMain"] .about-hero-kicker{color:#087fba!important;-webkit-text-fill-color:#087fba!important;opacity:1!important}
    [data-testid="stMain"] .about-ecosystem-grid article{
      background:#f4f9ff!important;border:1px solid #c8ddf5!important;
      border-bottom:4px solid #1688d4!important;box-shadow:0 10px 24px #0b2d5518!important;
    }
    [data-testid="stMain"] .about-ecosystem-grid h3{color:#123b70!important;-webkit-text-fill-color:#123b70!important;opacity:1!important}
    [data-testid="stMain"] .about-ecosystem-grid p,
    [data-testid="stMain"] .about-ecosystem-heading p,
    [data-testid="stMain"] .about-content p,
    [data-testid="stMain"] .about-content li,
    [data-testid="stMain"] .about-team-card span{
      color:#334e6e!important;-webkit-text-fill-color:#334e6e!important;opacity:1!important;visibility:visible!important;
    }
    [data-testid="stMain"] .about-subnav a{
      background:#eaf4ff!important;color:#123b70!important;border:1px solid #c5def8!important;
    }
    [data-testid="stMain"] .about-subnav a:hover{
      background:#155da5!important;color:#fff!important;border-color:#55c8e8!important;
    }
    [data-testid="stMain"] .about-content{
      background:linear-gradient(135deg,#f4f9ff,#e8f3ff)!important;
      border:1px solid #c5def8!important;border-left:6px solid #1688d4!important;
      border-right:1px solid #c5def8!important;
    }
    [data-testid="stMain"] #about-company,
    [data-testid="stMain"] #about-vision,
    [data-testid="stMain"] #about-team,
    [data-testid="stMain"] #about-members,
    [data-testid="stMain"] #about-links{
      background:linear-gradient(135deg,#f4f9ff,#e8f3ff)!important;
      border-color:#c5def8!important;border-left:6px solid #1688d4!important;border-right:1px solid #c5def8!important;
    }
    [data-testid="stMain"] .about-content h2,
    [data-testid="stMain"] .about-content h3,
    [data-testid="stMain"] .about-team-card strong{
      color:#123b70!important;-webkit-text-fill-color:#123b70!important;opacity:1!important;
    }
    [data-testid="stMain"] .about-team-card{
      background:#fff!important;border:1px solid #d4e5f7!important;box-shadow:0 6px 16px #123b7010!important;
    }
    [data-testid="stMain"] .about-home-button{
      background:linear-gradient(105deg,#123b70,#087f9d)!important;
      color:#fff!important;border:1px solid #39b9dc!important;
      box-shadow:0 10px 24px #123b7025!important;
    }
    [data-testid="stMain"] .about-home-button:hover{
      background:linear-gradient(105deg,#087f9d,#123b70)!important;box-shadow:0 14px 28px #123b7030!important;
    }
    [data-testid="stMain"] .about-impact{
      background:linear-gradient(120deg,#102e61,#155da5 62%,#087f9d)!important;
      border:1px solid #287bb8!important;
    }
    [data-testid="stMain"] .about-impact .impact-card{
      background:#ffffff18!important;border-color:#ffffff55!important;
    }
    [data-testid="stMain"] .about-impact .impact-card strong,
    [data-testid="stMain"] .about-impact .impact-card span{color:#fff!important;opacity:1!important}

    /* Keep workspace form actions a single solid dashboard-blue color. */
    [data-testid="stMain"] [data-testid="stForm"] [data-testid="stFormSubmitButton"] button,
    [data-testid="stMain"] [data-testid="stForm"] [data-testid="stFormSubmitButton"] button:hover,
    [data-testid="stMain"] [data-testid="stForm"] [data-testid="stFormSubmitButton"] button:focus{
      background:#174f9b!important;
      background-image:none!important;
      border:1px solid #174f9b!important;
      color:#fff!important;
      -webkit-text-fill-color:#fff!important;
      box-shadow:none!important;
      outline:none!important;
    }
    [data-testid="stMain"] [data-testid="stForm"] [data-testid="stFormSubmitButton"] button *,
    [data-testid="stMain"] [data-testid="stForm"] [data-testid="stFormSubmitButton"] button:hover *{
      background:transparent!important;
      background-image:none!important;
      color:#fff!important;
      -webkit-text-fill-color:#fff!important;
      opacity:1!important;
    }
    
/* Final navigation fix: prevent global primary-button rules from colouring inner labels. */
.st-key-workspace_navigation [data-testid="stButton"] > button,
.st-key-workspace_navigation [data-testid="stButton"] > button:hover,
.st-key-workspace_navigation [data-testid="stButton"] > button:focus,
.st-key-workspace_navigation [data-testid="stButton"] > button:active {
 background:#1768dc!important;
 background-color:#1768dc!important;
 border-color:#1768dc!important;
 color:#fff!important;
}
.st-key-workspace_navigation [data-testid="stButton"] > button *,
.st-key-workspace_navigation [data-testid="stButton"] > button p,
.st-key-workspace_navigation [data-testid="stButton"] > button span,
.st-key-workspace_navigation [data-testid="stButton"] > button div {
 background:transparent!important;
 background-color:transparent!important;
 color:#fff!important;
 -webkit-text-fill-color:#fff!important;
 opacity:1!important;
}
</style>
    <div class="site-nav">
      <div class="site-logo"><img src="data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAUAAAABiCAMAAAAWXfoRAAABCGlDQ1BJQ0MgUHJvZmlsZQAAeJxjYGA8wQAELAYMDLl5JUVB7k4KEZFRCuwPGBiBEAwSk4sLGHADoKpv1yBqL+viUYcLcKakFicD6Q9ArFIEtBxopAiQLZIOYWuA2EkQtg2IXV5SUAJkB4DYRSFBzkB2CpCtkY7ETkJiJxcUgdT3ANk2uTmlyQh3M/Ck5oUGA2kOIJZhKGYIYnBncAL5H6IkfxEDg8VXBgbmCQixpJkMDNtbGRgkbiHEVBYwMPC3MDBsO48QQ4RJQWJRIliIBYiZ0tIYGD4tZ2DgjWRgEL7AwMAVDQsIHG5TALvNnSEfCNMZchhSgSKeDHkMyQx6QJYRgwGDIYMZAKbWPz9HbOBQAAAASFBMVEX68ekXB0EPByPyUBemmausMxtfT3FXGBxHN1/uuKDGucisZUt3aIeGeJL1k2f5zbTsPgj0dke7sMKrSTB5SjsUBT4BAAH+SAjeS9y7AAAN/0lEQVR42u2dC3ejthKAmQE7jmsnzu6V9///0wtoNC+NADvJJm3MOT1tAIP0ad6SaIePY//7n7uP/3Xwo480Hbs/9x+7Lv30A9Kufy9AGokfC/CdEiiy/AB4D8Afzu/dAH82vQ8B+HAiDy/81V74jrfCN4Pw3QC2AJHFFMMJK5zh74xJ/GPY8tCPBEivm/9lYnV+l0qANgCC8S5Y7TrErwpO2l/oc7k5EVaIWcOnAESUpmVIppkw/n3IR74t39CkCAiH6ZEriPFpOjDZW8tghb+ZD1AKfDhgpNfjSYTGCKw6kf4tBNvPRwQQcP/c8XEchmE/IpOxAjx09hhOs4w1EAGexnv2CG3ZQ3za7Xo6dk+KF6Th19iCXwN6PRybOV0ZBuCmwTC2BbywjY/fT++vRnVu+7m0qyWB/WvXPffh6fFCALDmMyECJRbQBTccsG2A5jsgNe1petqpwRzHdsdylemPxwHtAJXHdkPiW8/z336kZn5dd0LHP3dzWAM4C9PLpQLYtQGeAkDduchgCHjuSEyI+jV1AEJ8OOHzzXsi5RsvZ3V4dhJeHtuBWLMuHCnAYxmCOwBmUK/9LQDPIaAjYrboeUCDGyDKp1lSuhjwyC9s9w5J5Mp47d0AFAFEHlhq17kaqSORNbZ1I8CX/Nu3P/12gEMMqCOP2ALYdZhqVyK3h1awHf/3pMbcHjMAfBbqdlcDdey6SrkjgA0LaEhtB/g8W+ijFjEDcDgP5/PZ3JItvWs+92uoAY4neNhHyzcdF1bnvgAkWdNGjE8qH8CmuRqp0kL7hE0S+FYe2t8MkKKEkQjbxPMMiADuORCE/VGa7uM4BCXBgf6yys4BDKJYxL53IhgLYAlaxfIMLYDaE20EyPHIy+0AS5w0Ihq0EjPAEsmON1Djn1MdbIhFPdX+kexff3niwBgnn0xQZ2UUf8u/B2UYWZiVrXEvEh1RqdMmgD3/8rW/AyCHGcUxT/ZZAVSe9MRN9yqsbIB1I+ML8FI8hr4wIiSCT2gdrgQ3A5s750IiN2KNzA0ALy/y0Le7Ac4Ez4wgADidHDhWgdCF1MZp/O8MauRXS+Z8/C54bPf5qXt+nXV9qQVQ4ulNTqS4kMCN3AgQUIxIAJC7NFQAdb+scRqf1LP8NZLtBAYYhXJASAbOxsBG986NaE8ICNsBvumH9u8DOPCQhwCpA0NywVZxls7k58eSAGKUnLiIUmyszU4SAaRTz0M1UsC4KZQog7JBhSmGz3L4cunvBsjUTisAjx7gmU4HbiQPef9nh6vlL62zknIYgabrUGUjDBCOOvDZApBcSJ8t4es7JPBegInBnYMYF1sC6B8y/VnCFhABlFIXe+Xii8+mRkMAQczQNoAFXB+4kW1hzHaAxQaavrPgsCqbH2UN3m0qlBZCJ/QuBZSFGbDADcIYBj9b1g0AyYW8sCrfGkgLwHUbSNfPaAGyScLaOOUgOocqqxVjFTm7uHpqXeLxSdFIFQlMqhEbnMgbO4+32o3cBFCcQcML68BWlb3Ur1gWxTBQFvIE2wCy3B2UPaVCjMidGinwAFl2p59ukECSu4vI4uUeFc7ZgQpc6c0nFBvE+VoyNV7q11HVmk4qkp1VeKMEqmhaBFAqWUdvYEw2UgDqi+sAexG7S+1Gbkjlphr7sZM4md5cJHCK1vYqWauDjzzgg3Mj0FRhPTsCVf1KhXo0WsqFSEp3wlRLoFL/dYAvKoXrKx1eB8hTEbAfpF6VBCB19CCXOzMBJv3KnrJzZU1KhCsVhjw5Mk+QGDNxMpWhFJlaJakK/lHZTHZAqwCN2lZu5J5yVha6VkW6BAgKoJijSXB/OTdSAHoJHKObnudHTEphXqXTFjU22vBWKqyNdVpxIlboXrwI3lNQPeNSSb/wBV+gO6Cpw0qRooQxYABSgseF6TCvzt12mTHNwzqHDxqgCiIl+YwlsMhcr3G+vAcgWZUmwGwUVcHtpMuwxgVqUj0uADRRYhHiUvUpdQRxISnVIyWZCM2xFL7LAL3Ve3Zu5HaAe1ycVDonBDPTKv1ypoFtE+5K1Q8aAEdlNiWGgy19g04pOlkrYUbKAhRntF+0gZXf9UBvBbhPCAvTnh3NhkNV8e0qn8LmC0sxwaxJmAFKOzGMpsnbW5V1dx1ToMJ68mlRAqvI79Wo9C0Aj8P5kFQtvMjBcTqU/4hTB2kgV0WQCs2UDP/Z2VUaOE+NRAAT9f2soiWoc49qpDRAaJXYrBOp4xbnRtYBHqjAPkd6UNfCZ5cidh3Qzcc6ZwhStsYSoeNOE+SoGJNMdfa2Vr2vpl7EhVTVXWbjVFhX/83KhCoIfK5SD3YjW1I5XQyp07b8ZkMwqC50amLAyQoAm7sdKlcMil8TYJCF1xFjafbRuX810dVY2lHqLwrgxbqRbblwtDCqvJ4iCbGIYOtbz3Z6YhZnZ62E1OWJhHCSH9Q9WQKowz5QGYx3+McqDd+vAHwJJpJsRWETwHDlGhefEVxjAOvcHwzAvbtRGj1Pa04zqRNUHQiuAjzraL3M7OnUJACozGAM8JnUtW/6lVsKqosALUFwqb+dI6nLndrw5Il1n9FHTkRPZqZqRlrS9eKtj8Es2SLAPpoFuRix/DiAjqBVor2rDwblTpZBO9z014oN1FGzAigOvwFQLM8pciIv4XIOYxjfAVBsYIug6peNkcNyZ2NZ3tNuE8C6/AfK4aeGCssdp0AC+3gxgqkofCTAiqCrI9QLZcysGT5dqtmcfgfpQkuMFgCafFsDtCMVANQ19grgW7wcxmj2xwLUBJOtXTmA+3oN37Q+1WgvLbDcLdlAuyDmaArh3o2EEsjrPmuHxqXoimAnbqS3qd77AGoZ/KUXcNXzk1TadolLXlKklvhOP/s9/4XB7OZeQvEhXDso5dJQhSkhOeQb6ojgOVrLkW3ja1HthSW+tIIcVlfU2/V6lLjQ6em/w8XxOunQycMEsawyz9zzn85/UdM45o6fJwvI8z95PXy1chUOEK5UtOvHq5Xla4vMk1v83t6PAcFeDFSXW3sT/CWgOhQSdmjseeBNA34KGRZeNYfmYYfmN37GNgdY2bjJ16G1Tai0/K6dNBYdRNMlK7tFlvczNObv/+JWr6Z4bLye7ge4bbvNv2iv3OfseDNI/tZ2vP8QwC8atsd21wfArwb4UOEHwH8rwP4B8H02kAH+6M8/3S+BYwLfPb49hrKo6fYDu+vjeNfxAPgA+AD4APgA6I/RM32DtuHHNQM/rUdd/DL8Dgin5Qr4Yfw+qUNd1Oy8m/qrCc7zLLgMZetAfF6PuupdMqnwxQhxsQ0ZyjZ8amrlkwHyRt1Pe9/9APGKFuA00lvk2E4nfSpATDJzRnNt30aF509T2KtpHUeeaZapMPhwtbIAi+qW747B1xJEUAIIdjw3AkzgZ0U/mGBnpR34BbRbKX2XMOYugDTfj4bmpwI0Rse8bY4p0A4gDar6yXRXFTpMJ6uBz8/DcidfV6qK/H4sH4lDdRFoYcOCO6ab0NhD1MGa6gk/mYTVWoz8JhbnEKCXcCcBU/unXtjoIC9bRBaTMt5ZQrAYosoYoL1Xi0kRLDlL3ynUjq18bqrsi9zghwyzvIC+XErcGJRFR6rJaD/aGQPMnyda9IkAuqepig9QXouiPKG2ZQtRABdjMQ8yA9TP5RUuVh+DLjkVxsXwprIP5psB6G1pjdYBTMsAZ3Gz4RU5OHQtKdvD2LbWAPk0Jn4EarvhAJZFuqpLst4GQoJqNBoOBr21Qt6coNWmhHfk0+FOgNkIGXsihsE+o8gnqWLdDQ1QdBO1NGl5q6xP8Qi8fKgBcMFnaIBmYHyvrDdP2o55gNjMiDNA/Td3ddZWVMKGdFm9EWPxmO8to4vFMKIYpsUwJhUTkRqSZkWfe6RkALBIHRpvgdaHkg0pY6me6iXQdE+bZ7LHqCJUMA1RJhjFv7BLC7pX3GrijSLW/a0CZLvf0h1nx8hUGEc+t0CbdloTlzUEUKcYGEQnTSeCLp1zHdDDgMaE5M/s0sJBSG1+V4YtiwDN4Bq5iuPAWwBeybKpeIUA6liH4l/a1AiG9XUVoLZxFUCt+agssLX8WNYvQiKYzYQGkaAlICGYFf/aBIhxIL0AMOkiDPtxVJ0AsqFotNXnzlnJa9vs40CtsryvXgCiK4YogPq+InUFTdMTIi9tzXo8A8TrDRK4ApCeqjpuHXb+obkpLj5sAxikclaF0RVD0PtTHd6k4h6h6Qn5S9/ZleYPmiwCxJsBinayrTCeEExw5IILawPxugpQfcQcfeBqBQmT/ti4Niz8zSO2Jikt5aqlfFE+RrQM0HqANYDX0jb7VXS0NbGk7Ab7kzZAbAPk75brr8DHACmQlZ6jzY/nE1iC3MVkXwC6gLgGmG4HqEYInFXSnrkeJ7xdhTl6M2ttFwEC7/9xNdn8NgKEK9UmVLliEyBno7cAvKJkD/KxikWA2f9i8onjJoCMRb0O46wIzb5s7Z9VyE1J2krVGVQ4rM2cjQNL0ngbwCtZGLMcC33BGl3ZQGrKWAVNywB1iSWhjgwrZ8oK7ystKsS9IsDyzJDoSakuWIDgRww0QFgHWBpKo5pse1zGJmWa2gtL9xcBXosDmbMZY7RTXZGifAqbGWhamZyiUNA79qCh/mE6eMf5/3uxWJhN+n+FYi5UURaqAD9424ITqZNgUz+ry5YYTyGbQuXy7KMr0blpD/fL1s3r89huOZs+mULB8D2r/liYF/4px1w1SI1Cx93zwj+JH++cfAC8c9K09skPgDdpcCnJPgDeO2f6EWuO/g9epmq7eh7ieAAAAABJRU5ErkJggg==" alt="PragyanAI logo"></div>
      <nav class="site-links">
        <a href="#home">HOME</a><a href="#about">ABOUT</a>
        <a href="#programs">PROGRAMS</a><a href="#funding">FUNDING</a>
        <a href="#portfolio">PORTFOLIO</a><a href="#partners">PARTNERS</a>
        <a href="#pitch">PITCH TO US</a><a href="?auth=start" target="_self">LOGIN</a>
      </nav>
    </div>
    <section id="about" class="about-page">
      <div class="about-hero">
        <div class="about-hero-copy">
          <div class="about-hero-kicker">STARTUPSETU AI · PRAGYAN AI</div>
          <h1>About StartupSetu AI</h1>
          <p>StartupSetu AI, powered by Pragyan AI, is a digital platform that helps founders discover incubators, connect with experienced mentors, explore funding opportunities, and find startup programmes and ecosystem partners. Our goal is to make the right support easier to discover and access at every stage of a startup journey.</p>
        </div>
      </div>
      <section class="about-ecosystem">
        <div class="about-ecosystem-heading">
          <span>HOW WE HELP STARTUPS GROW</span>
          <h2>A connected ecosystem for every stage</h2>
          <p>From shaping an early idea to building a scalable business, founders can discover the people, programmes and opportunities they need.</p>
        </div>
        <div class="about-ecosystem-grid">
          <article><b>01 · INCUBATION</b><h3>Structured incubation</h3><p>Discover incubators, startup programmes, cohorts and resources that help turn ideas into viable ventures.</p></article>
          <article><b>02 · EXPERT GUIDANCE</b><h3>Mentoring and expertise</h3><p>Connect with experienced mentors and domain experts for practical guidance, feedback and stronger decisions.</p></article>
          <article><b>03 · FUNDING ACCESS</b><h3>Funding opportunities</h3><p>Explore relevant grants, investor connections and funding pathways to support business growth.</p></article>
          <article><b>04 · ECOSYSTEM</b><h3>Partnerships and community</h3><p>Build relationships with incubators, investors, partners and fellow founders in one connected ecosystem.</p></article>
        </div>
      </section>
      <nav class="about-subnav" aria-label="About navigation">
        <a href="#about-company">Company Profile</a>
        <a href="#about-vision">Vision &amp; Mission</a>
        <a href="#about-team">Founding Team</a>
        <a href="#about-members">Other Team Members</a>
        <a href="#about-links">Website &amp; Social Media</a>
        
      </nav>
      <section id="about-company" class="about-content">
        <h2>Company Profile</h2>
        <h3>About StartupSetu AI</h3>
        <p>StartupSetu AI is an AI-enabled digital facilitation platform powered by Pragyan AI. It is designed to connect startups with incubators, programs, mentors, investors, funding opportunities and ecosystem support through one connected platform.</p>
      </section>
      <section id="about-vision" class="about-content">
        <h2>Vision &amp; Mission</h2>
        <h3>Our Vision</h3>
        <p>To build a connected and accessible startup ecosystem where every promising idea can find the guidance, opportunities and support needed to grow.</p>
        <h3>Our Mission</h3>
        <p>To simplify startup discovery and incubation by bringing founders, incubators, mentors, investors and support resources together on one digital platform.</p>
      </section>
      <section id="about-team" class="about-content">
        <h2>Founding Team</h2>
        <p>The founding team leads the platform's vision, strategy and development. Verified names, roles and biographies can be published here once the organization confirms the details.</p>
        <div class="about-team-grid">
          <div class="about-team-card"><strong>Founder</strong><span>Profile details to be added.</span></div>
          <div class="about-team-card"><strong>Co-Founder</strong><span>Profile details to be added.</span></div>
          <div class="about-team-card"><strong>Leadership</strong><span>Profile details to be added.</span></div>
        </div>
      </section>
      <section id="about-members" class="about-content">
        <h2>Other Team Members</h2>
        <p>Meet the people supporting platform operations, technology, startup engagement and ecosystem partnerships. Team names, designations and profile information can be added here after confirmation.</p>
        <div class="about-team-grid">
          <div class="about-team-card"><strong>Technology Team</strong><span>Team profiles to be added.</span></div>
          <div class="about-team-card"><strong>Startup Support Team</strong><span>Team profiles to be added.</span></div>
          <div class="about-team-card"><strong>Operations &amp; Partnerships</strong><span>Team profiles to be added.</span></div>
        </div>
      </section>
      <section id="about-links" class="about-content">
        <h2>Website &amp; Social Media Links</h2>
        <p>Official website and verified social media links will be displayed here. Add the organization's confirmed URLs before publishing this section.</p>
      </section>
      <div class="about-home-wrap"><a class="about-home-button" href="#home">⌂ &nbsp; Back to Home</a></div>
    </section>
    <div id="home"></div>
    <section class="site-hero"><div class="site-hero-inner">
      <div class="site-kicker">STARTUPSETU AI · PRAGYAN AI</div>
      <h1>Transforming startup ideas into scalable ventures.</h1>
      <p>Connect with the right incubators, discover funding opportunities, meet mentors and build the support network your startup needs, all in one place.</p>
    </div></section>
      <section class="home-intro">
        <div class="home-intro-copy">
          <div class="site-kicker">WELCOME TO STARTUPSETU AI</div>
          <h2>One platform. Every step of your startup journey.</h2>
          <p>StartupSetu AI connects founders with incubators, mentors and opportunities. Discover the right support, share your startup journey and track your progress in one place.</p>
        </div>
      </section>
    """))

    st.markdown('<div class="site-section"></div>', unsafe_allow_html=True)

def page_header(title, subtitle=""):
    """Consistent page heading used across both workspaces."""
    safe_title = str(title)
    safe_subtitle = str(subtitle)
    st.markdown(
        f'<div class="workspace-page-heading">'
        f'<div class="workspace-page-kicker">STARTUPSETU AI · WORKSPACE</div>'
        f'<h1>{safe_title}</h1>'
        f'<p>{safe_subtitle}</p></div>',
        unsafe_allow_html=True
    )

def startup_dashboard(s, u):
    profile = get_startup(s, u["id"])
    applications = s.query(Application).filter_by(startup_id=profile.startup_id).all() if profile else []
    docs = s.query(OnboardingDocument).filter_by(startup_id=profile.startup_id).all() if profile else []
    active_grants = s.query(Grant).filter_by(grant_status="Active").count()
    company = profile.company_name if profile else "your startup"
    first_name = (u.get("name") or "Founder").split()[0]
    checks = [
        ("Company profile", bool(profile), "Add your company and team details."),
        ("Short pitch", bool(profile and s.query(ShortPitch).filter_by(startup_id=profile.startup_id).first()), "Explain your idea and customer problem."),
        ("Detailed pitch", bool(profile and s.query(DetailedPitch).filter_by(startup_id=profile.startup_id).first()), "Share your product, team and traction."),
        ("Supporting documents", bool(docs), "Upload the documents requested by incubators.")
    ]
    done = sum(1 for _, complete, _ in checks if complete)
    selected = sum(1 for a in applications if (a.application_status or "").lower() in ("selected", "shortlisted"))
    page_header("Founder dashboard", "Your startup journey, applications and growth opportunities in one place.")
    st.markdown(
        f'<section class="dashboard-welcome"><div><div class="dashboard-kicker">STARTUP WORKSPACE</div>'
        f'<h2>Welcome back, {first_name}!</h2><p>{company} · Build your profile, connect with incubators and move your next opportunity forward.</p></div>'
        f'<div class="welcome-next"><span>YOUR NEXT STEPS</span><b>✓ Complete your profile</b><b>✓ Submit your pitch</b><b>✓ Explore incubators</b></div>'
        f'<div class="welcome-orbit">🚀</div></section>',
        unsafe_allow_html=True
    )
    k1,k2,k3,k4 = st.columns(4, gap="medium")
    with k1:
        st.markdown(f'<div class="dash-stat stat-blue"><span class="stat-symbol">◉</span><small>PROFILE STATUS</small><strong>{"Complete" if profile else "Start here"}</strong><em>{"Profile created" if profile else "Action required"}</em></div>', unsafe_allow_html=True)
    with k2:
        st.markdown(f'<div class="dash-stat stat-blue"><span class="stat-symbol">▤</span><small>APPLICATIONS</small><strong>{len(applications)}</strong><em>Total submitted</em></div>', unsafe_allow_html=True)
    with k3:
        st.markdown(f'<div class="dash-stat stat-blue"><span class="stat-symbol">✓</span><small>SHORTLISTED</small><strong>{selected}</strong><em>Selected by incubators</em></div>', unsafe_allow_html=True)
    with k4:
        st.markdown(f'<div class="dash-stat stat-blue"><span class="stat-symbol">★</span><small>ACTIVE GRANTS</small><strong>{active_grants}</strong><em>Available listings</em></div>', unsafe_allow_html=True)

    st.markdown('<div class="dashboard-section-title"><span>01</span><h3>Your startup readiness</h3><p>Complete these steps to present a stronger application.</p></div>', unsafe_allow_html=True)
    left,right = st.columns([1.08,.92], gap="large")
    with left:
        with st.container(border=True):
            top_a,top_b = st.columns([3,1])
            top_a.markdown("#### Profile completion")
            top_b.markdown(f'<div class="completion-number">{done}/4 complete</div>', unsafe_allow_html=True)
            st.progress(done/4)
            for label, complete, description in checks:
                mark = "✓" if complete else "○"
                state = "done" if complete else "todo"
                st.markdown(f'<div class="readiness-row"><span class="readiness-mark {state}">{mark}</span><div><b>{label}</b><small>{description}</small></div><span class="readiness-state">{"Done" if complete else "Pending"}</span></div>', unsafe_allow_html=True)
    with right:
        with st.container(border=True):
            st.markdown("#### Application overview")
            if applications:
                counts = {}
                for a in applications:
                    status = a.application_status or "Pending"
                    counts[status] = counts.get(status, 0) + 1
                df = pd.DataFrame({"Status": list(counts.keys()), "Applications": list(counts.values())})
                fig = px.pie(df, names="Status", values="Applications", hole=.68,
                             color_discrete_sequence=["#2463eb"] * len(df))
                fig.update_layout(margin=dict(t=8,b=8,l=8,r=8),legend_title_text="",font=dict(color="#263b59"),
                                  paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",height=250)
                st.plotly_chart(fig,use_container_width=True,config={"displayModeBar":False})
            else:
                st.markdown('<div class="empty-state"><div class="empty-icon">▤</div><b>No applications yet</b><p>Your applications will appear here after you apply to an incubator programme.</p></div>', unsafe_allow_html=True)
                if st.button("Explore incubators", key="dash_empty_explore", use_container_width=True):
                    st.session_state["startup_nav"] = "Incubator Directory"
                    st.rerun()

    st.markdown('<div class="dashboard-section-title"><span>02</span><h3>Recent application activity</h3><p>Track the latest updates from incubators.</p></div>', unsafe_allow_html=True)
    if applications:
        inc_map = {i.incubator_id:i.incubator_name for i in s.query(Incubator).all()}
        rows = [{"Incubator / Programme":inc_map.get(a.incubator_id,"Incubator"),
                 "Submitted on":a.application_date.strftime("%d %b %Y") if a.application_date else "—",
                 "Status":a.application_status or "Pending",
                 "Remarks":a.remarks or "No remarks yet"} for a in sorted(applications,key=lambda x:x.application_date or datetime.min,reverse=True)[:8]]
        st.dataframe(pd.DataFrame(rows),use_container_width=True,hide_index=True)
    else:
        st.markdown('<div class="dashboard-note"><b>Nothing to show yet.</b> Once you submit an application, its status and updates will appear here.</div>', unsafe_allow_html=True)

    st.markdown('<div class="dashboard-section-title"><span>03</span><h3>Continue your journey</h3><p>Quick access to the most useful workspace areas.</p></div>', unsafe_allow_html=True)
    a,b,d = st.columns(3,gap="medium")
    with a:
        with st.container(border=True):
            st.markdown('<div class="quick-icon quick-blue">▦</div><h4>Company profile</h4><p>Complete your company story, sector and team details.</p>',unsafe_allow_html=True)
            if st.button("Open company profile  →",key="dash_profile",use_container_width=True):
                st.session_state["startup_nav"]="Company Details"; st.rerun()
    with b:
        with st.container(border=True):
            st.markdown('<div class="quick-icon quick-blue">⌕</div><h4>Incubator discovery</h4><p>Find programmes that match your startup focus.</p>',unsafe_allow_html=True)
            if st.button("Explore incubators  →",key="dash_incubators",use_container_width=True):
                st.session_state["startup_nav"]="Incubator Directory"; st.rerun()
    with d:
        with st.container(border=True):
            st.markdown(f'<div class="quick-icon quick-blue">▤</div><h4>Onboarding documents</h4><p>{len(docs)} document(s) currently uploaded. Manage your supporting files.</p>',unsafe_allow_html=True)
            if st.button("Manage documents  →",key="dash_docs",use_container_width=True):
                st.session_state["startup_nav"]="Onboarding Documents"; st.rerun()

def incubator_dashboard(s, u, inc):
    page_header("Incubator dashboard", "A clear view of your programmes, startup pipeline and ecosystem activity.")
    if not inc:
        st.markdown('<section class="dashboard-welcome"><div><div class="dashboard-kicker">INCUBATOR WORKSPACE</div><h2>Build your incubation ecosystem.</h2><p>Create your incubator profile to start managing programmes, applications and founder support.</p></div><div class="welcome-orbit">🏢</div></section>',unsafe_allow_html=True)
        st.markdown('<div class="dashboard-note"><b>One step to get started.</b> Complete your incubator profile to activate the rest of your workspace.</div>',unsafe_allow_html=True)
        return
    applications = s.query(Application).filter_by(incubator_id=inc.incubator_id).all()
    programs = s.query(IncubatorProgram).filter_by(incubator_id=inc.incubator_id).all()
    mentors = s.query(Mentor).filter_by(incubator_id=inc.incubator_id).all()
    docs = s.query(OnboardingDocument).filter_by(incubator_id=inc.incubator_id).all()
    startups = s.query(StartupProfile).all()
    selected = [a for a in applications if (a.application_status or "").lower() in ("selected","shortlisted")]
    pending_docs = sum(1 for d in docs if (d.document_status or "").lower() in ("pending","uploaded","under review"))
    st.markdown(f'<section class="dashboard-welcome"><div><div class="dashboard-kicker">INCUBATOR WORKSPACE</div><h2>Welcome, {inc.incubator_name}.</h2><p>Review applications, coordinate programmes and support founders from one workspace.</p></div><div class="welcome-next"><span>WORKSPACE SNAPSHOT</span><b>✓ {len(programs)} programmes</b><b>✓ {len(applications)} applications</b><b>✓ {len(mentors)} mentors</b></div><div class="welcome-orbit">🏢</div></section>',unsafe_allow_html=True)
    metrics = [("APPLICATIONS",len(applications),"Received from startups","stat-blue"),("PROGRAMMES",len(programs),"Configured programmes","stat-purple"),("MENTORS",len(mentors),"Connected mentors","stat-green"),("PENDING DOCUMENTS",pending_docs,"Awaiting review","stat-amber")]
    cols = st.columns(4,gap="medium")
    for col,(label,value,sub,style) in zip(cols,metrics):
        with col:
            st.markdown(f'<div class="dash-stat {style}"><small>{label}</small><strong>{value}</strong><em>{sub}</em></div>',unsafe_allow_html=True)
    st.markdown('<div class="dashboard-section-title"><span>01</span><h3>Startup pipeline</h3><p>Monitor applications and selected startups.</p></div>',unsafe_allow_html=True)
    left,right = st.columns([1.1,.9],gap="large")
    with left:
        with st.container(border=True):
            st.markdown("#### Application status")
            if applications:
                counts={}
                for a in applications:
                    status=a.application_status or "Pending"
                    counts[status]=counts.get(status,0)+1
                df=pd.DataFrame({"Status":list(counts.keys()),"Applications":list(counts.values())})
                fig=px.bar(df,x="Status",y="Applications",color="Status",text="Applications",
                           color_discrete_sequence=["#2463eb"])
                fig.update_layout(margin=dict(t=10,b=10,l=8,r=8),showlegend=False,paper_bgcolor="rgba(0,0,0,0)",
                                  plot_bgcolor="rgba(0,0,0,0)",font=dict(color="#263b59"),height=260)
                st.plotly_chart(fig,use_container_width=True,config={"displayModeBar":False})
            else:
                st.markdown('<div class="empty-state"><b>No applications received yet</b><p>Startup applications will appear here.</p></div>',unsafe_allow_html=True)
    with right:
        with st.container(border=True):
            st.markdown("#### Portfolio snapshot")
            st.markdown(f'<div class="portfolio-number">{len(selected)}<small>Selected startups</small></div><div class="portfolio-line"></div><div class="portfolio-facts"><span>Registered startup profiles <b>{len(startups)}</b></span><span>Documents awaiting review <b>{pending_docs}</b></span></div>',unsafe_allow_html=True)
    st.markdown('<div class="dashboard-section-title"><span>02</span><h3>Recent applications</h3><p>Latest founder submissions to your incubator.</p></div>',unsafe_allow_html=True)
    if applications:
        startup_map={p.startup_id:p.company_name for p in startups}
        rows=[{"Startup":startup_map.get(a.startup_id,"Startup"),"Applied on":a.application_date.strftime("%d %b %Y") if a.application_date else "—","Status":a.application_status or "Pending","Remarks":a.remarks or "—"} for a in sorted(applications,key=lambda x:x.application_date or datetime.min,reverse=True)[:8]]
        st.dataframe(pd.DataFrame(rows),use_container_width=True,hide_index=True)
    else:
        st.markdown('<div class="dashboard-note"><b>No applications yet.</b> New startup submissions will be listed here.</div>',unsafe_allow_html=True)
    st.markdown('<div class="dashboard-section-title"><span>03</span><h3>Workspace tools</h3><p>Jump into your day-to-day incubator operations.</p></div>',unsafe_allow_html=True)
    x,y,z=st.columns(3,gap="medium")
    for col,title,desc,key,label in [
        (x,"Programmes",f"{len(programs)} programmes configured.","inc_dash_programs","Manage programmes"),
        (y,"Mentor connect",f"{len(mentors)} mentors onboarded.","inc_dash_mentors","Open mentor tracker"),
        (z,"Application review","Review founder submissions and update decisions.","inc_dash_apps","Review applications")
    ]:
        with col:
            with st.container(border=True):
                st.markdown(f'<div class="quick-icon quick-blue">✦</div><h4>{title}</h4><p>{desc}</p>',unsafe_allow_html=True)
                if st.button(label+"  →",key=key,use_container_width=True):
                    target={"inc_dash_programs":"Programs & Cohorts","inc_dash_mentors":"Mentor Connect","inc_dash_apps":"Startup Applications"}[key]
                    st.session_state["incubator_nav"]=target
                    st.rerun()

def startup_profile_page(s, u):
    p = get_startup(s, u["id"])
    page_header("Company profile", "Complete these details so incubators can understand your business and assess your application.")
    st.markdown(
        '<div class="profile-guidance"><strong>Before you submit</strong>'
        '<span>All fields are required. Use accurate business information. If your website is not live yet, enter a public company or product page.</span></div>',
        unsafe_allow_html=True
    )
    saved_problems = []
    if p and p.problem_list:
        try:
            saved_problems = [item for item in json.loads(p.problem_list) if isinstance(item, str)]
        except (TypeError, ValueError):
            saved_problems = []
    if not saved_problems and p:
        saved_problems = [item for item in [p.primary_problem or p.about, p.secondary_problem] if item]
    st.session_state.setdefault("profile_problem_count", max(2, len(saved_problems)))
    problem_entries = []
    initial_cofounder_count = 0
    if p and p.founding_team:
        try:
            initial_team_data = json.loads(p.founding_team)
            if isinstance(initial_team_data, dict):
                initial_cofounder_count = min(len(initial_team_data.get("co_founders", [])), 5)
        except (TypeError, ValueError):
            initial_cofounder_count = 0
    cofounder_count = st.selectbox(
        "Number of co-founders",
        [0, 1, 2, 3, 4, 5],
        index=initial_cofounder_count,
        key="cofounder_count",
        help="Select the number of co-founders to display their individual profile fields.",
    )
    with st.form("profile", clear_on_submit=False):
        st.markdown('<div class="profile-section">',unsafe_allow_html=True)
        st.markdown("### 1. Company contact details")
        contact_person_name = st.text_input("Contact person name *", (p.contact_person_name or "") if p else "", placeholder="Founder or official company contact")
        contact_email = st.text_input("Company contact email *", (p.contact_email or "") if p else "", placeholder="contact@yourcompany.com")
        contact_phone = st.text_input("Company contact phone number *", (p.contact_phone or "") if p else "", placeholder="+91 98765 43210", help="Include the country code so people can call from anywhere.")
        st.markdown("</div><div class='profile-section'>",unsafe_allow_html=True)
        st.markdown("### 2. Company identity")
        registered_company = st.text_input("Registered company name *", (p.registered_company or "") if p else "", placeholder="e.g. Pragyan AI Technologies Private Limited")
        startup_name = st.text_input("Startup name *", (p.startup_name or p.company_name or "") if p else "", placeholder="e.g. PragyanAI")
        year_registered = st.number_input("Year of registration *", min_value=0, max_value=2026, value=int(p.year_registered or 0) if p else 0, step=1, help="Enter the year shown on your company registration documents.")
        domain = st.selectbox("Industry / sector *",
            ["Select a sector","Agriculture & Food","AI, Data & Software","CleanTech & Sustainability","Education","FinTech","Healthcare","Manufacturing","Mobility & Logistics","Retail & Commerce","Social Impact","Other"],
            index=(["Select a sector","Agriculture & Food","AI, Data & Software","CleanTech & Sustainability","Education","FinTech","Healthcare","Manufacturing","Mobility & Logistics","Retail & Commerce","Social Impact","Other"].index(p.domain) if p and p.domain in ["Select a sector","Agriculture & Food","AI, Data & Software","CleanTech & Sustainability","Education","FinTech","Healthcare","Manufacturing","Mobility & Logistics","Retail & Commerce","Social Impact","Other"] else 0))
        model = st.selectbox("Business model *", ["Select a business model","B2B","B2C","B2B2C","B2G"],
            index=(["Select a business model","B2B","B2C","B2B2C","B2G"].index(p.business_model) if p and p.business_model in ["Select a business model","B2B","B2C","B2B2C","B2G"] else 0))
        website = st.text_input("Company website / public profile URL *", p.website if p else "", placeholder="https://example.com")
        linkedin_url = st.text_input("LinkedIn URL", (p.linkedin_url or "") if p else "", placeholder="https://www.linkedin.com/company/your-startup")
        social_media_url = st.text_input("Other social media URL", (p.social_media_url or "") if p else "", placeholder="https://instagram.com/your-startup")
        st.markdown("### 3. Problem")
        primary_problem = st.text_area("Primary problem *", (p.primary_problem or p.about or (saved_problems[0] if saved_problems else "")) if p else "", height=100, placeholder="Describe the main problem your target customers face.")
        secondary_problem = st.text_area("Secondary problem *", (p.secondary_problem or (saved_problems[1] if len(saved_problems) > 1 else "")) if p else "", height=100, placeholder="Describe the next important problem your customers face.")
        problem_entries = [primary_problem, secondary_problem]
        st.markdown("</div><div class='profile-section'>",unsafe_allow_html=True)
        st.markdown("### 4. Solution")
        solution_problem_scope = st.selectbox("Which problem does your solution address? *", ["Primary Problem", "Secondary Problem", "Both Problems"], index=["Primary Problem", "Secondary Problem", "Both Problems"].index(p.solution_problem_scope) if p and p.solution_problem_scope in ["Primary Problem", "Secondary Problem", "Both Problems"] else 0, help="Choose whether your solution addresses the primary problem, secondary problem, or both.")
        solution_brief = st.text_area("Brief About Solution *", (p.solution_brief or "") if p else "", height=120, placeholder="Briefly explain what your solution does and how it addresses the selected problem.")
        solution_type = st.selectbox("Type of Solution *", ["Product", "Service", "Both"], index=["Product", "Service", "Both"].index(p.solution_type) if p and p.solution_type in ["Product", "Service", "Both"] else 0, help="Select the type that best describes your solution.")
        solution = st.text_area("Detailed Solution *", (p.solution or p.mission or "") if p else "", height=160, placeholder="Explain how your product or service solves the selected problem. Include key features, how it works, and how customers will use it.")
        st.markdown("</div><div class='profile-section'>",unsafe_allow_html=True)
        st.markdown("### 5. Market")
        st.caption("Enter an estimated value and its source for each market size.")
        tam = st.text_input("TAM (Total Addressable Market) *", (p.tam or "") if p else "", placeholder="e.g. ₹10,000 crore | Source: ...")
        sam = st.text_input("SAM (Serviceable Available Market) *", (p.sam or "") if p else "", placeholder="e.g. ₹2,000 crore | Source: ...")
        som = st.text_input("SOM (Serviceable Obtainable Market) *", (p.som or "") if p else "", placeholder="e.g. ₹100 crore | Source: ...")
        market = st.text_area("Target market description *", (p.market or "") if p else "", height=100, placeholder="Describe your target customers, segment and location.")
        st.markdown("</div><div class='profile-section'>",unsafe_allow_html=True)
        st.markdown("### 6. Brief About")
        brief_about = st.text_area("Brief about your startup *", (p.brief_about or "") if p else "", height=75, max_chars=300, placeholder="In 1–2 lines, explain what your startup does and whom it serves.")
        st.markdown("</div><div class='profile-section'>",unsafe_allow_html=True)
        st.markdown("### 7. Vision, Mission and Goals")
        vision = st.text_area("Company Vision *", p.vision if p else "", height=180,
            placeholder="Describe your startup's long-term direction, the future you want to create, the impact you aim to make, and what success should look like.")
        mission = st.text_area("Company Mission *", p.mission if p else "", height=180,
            placeholder="Explain your startup's purpose, who you serve, the products or services you provide, how you create value, and the principles guiding your work.")
        goals = st.text_area("Company Goals *", p.goals if p else "", height=180,
            placeholder="Describe your short-term, medium-term and long-term goals. Include measurable targets, milestones, timelines, customer or market growth, product development and the impact you aim to achieve.")
        st.markdown("</div><div class='profile-section'>",unsafe_allow_html=True)
        st.markdown("### 8. Founders")
        existing_founders = []
        existing_cofounders = []
        existing_team_notes = ""
        if p and p.founding_team:
            try:
                saved_team_data = json.loads(p.founding_team)
                if isinstance(saved_team_data, dict):
                    existing_founders = saved_team_data.get("founders", [])
                    existing_cofounders = saved_team_data.get("co_founders", [])
                    existing_team_notes = saved_team_data.get("other_team_members", "")
                else:
                    existing_team_notes = p.founding_team
            except (ValueError, TypeError):
                existing_team_notes = p.founding_team
        founder_count = st.selectbox("Number of founders", [1, 2, 3, 4, 5],
            index=min(max(len(existing_founders), 1), 5) - 1,
            help="Add details for each founder separately.")
        founder_profiles = []
        for founder_index in range(founder_count):
            saved_founder = existing_founders[founder_index] if founder_index < len(existing_founders) and isinstance(existing_founders[founder_index], dict) else {}
            st.markdown(f"**Founder {founder_index + 1}**")
            founder_name = st.text_input("Name *", saved_founder.get("name", ""), key=f"founder_name_{founder_index}", placeholder="Full name")
            founder_phone = st.text_input("Phone Number *", saved_founder.get("phone", ""), key=f"founder_phone_{founder_index}", placeholder="+91 98765 43210")
            founder_email = st.text_input("Email *", saved_founder.get("email", ""), key=f"founder_email_{founder_index}", placeholder="name@example.com")
            founder_linkedin = st.text_input("LinkedIn URL *", saved_founder.get("linkedin_url", ""), key=f"founder_linkedin_{founder_index}", placeholder="https://www.linkedin.com/in/username")
            founder_website = st.text_input("Website URL", saved_founder.get("website_url", ""), key=f"founder_website_{founder_index}", placeholder="https://example.com")
            founder_education = st.text_area("Educational background", saved_founder.get("education", ""), key=f"founder_education_{founder_index}", height=75, placeholder="Degree, institution and year")
            founder_certification = st.text_area("Additional certificates", saved_founder.get("certifications", ""), key=f"founder_certification_{founder_index}", height=75, placeholder="Add details of any additional certificates")
            founder_additional_information = st.text_area("Additional information", saved_founder.get("additional_information", ""), key=f"founder_additional_information_{founder_index}", height=75, placeholder="Add any other relevant information")
            founder_cert_uploads = st.file_uploader("Upload certificates or supporting documents", type=["pdf", "png", "jpg", "jpeg"], accept_multiple_files=True, key=f"founder_cert_uploads_{founder_index}", help="Upload degree certificates, professional certifications, awards or experience documents.")
            founder_experience = st.text_area("Experience", saved_founder.get("experience", ""), key=f"founder_experience_{founder_index}", height=90, placeholder="Relevant work experience, projects and achievements")
            founder_company_work = st.text_area("Company work and responsibilities", saved_founder.get("company_work", ""), key=f"founder_company_work_{founder_index}", height=90, placeholder="What this founder works on in the company")
            founder_roles = st.text_area("Key roles", saved_founder.get("key_roles", ""), key=f"founder_roles_{founder_index}", height=75, placeholder="For example: CEO, Product, Technology, Finance or Marketing")
            founder_profiles.append({"name": founder_name.strip(), "linkedin_url": founder_linkedin.strip(), "website_url": founder_website.strip(), "email": founder_email.strip(), "phone": founder_phone.strip(), "education": founder_education.strip(), "certifications": founder_certification.strip(), "additional_information": founder_additional_information.strip(), "certification_files": saved_founder.get("certification_files", []), "experience": founder_experience.strip(), "company_work": founder_company_work.strip(), "key_roles": founder_roles.strip()})
            founder_profiles[-1]["new_certification_uploads"] = founder_cert_uploads
            if founder_index < founder_count - 1:
                st.divider()
        st.markdown("### Co-founder Details")
        cofounder_profiles = []
        for cofounder_index in range(cofounder_count):
            saved_cofounder = existing_cofounders[cofounder_index] if cofounder_index < len(existing_cofounders) and isinstance(existing_cofounders[cofounder_index], dict) else {}
            st.markdown(f"**Co-founder {cofounder_index + 1}**")
            cofounder_name = st.text_input("Name", saved_cofounder.get("name", ""), key=f"cofounder_name_{cofounder_index}", placeholder="Full name")
            cofounder_phone = st.text_input("Phone Number", saved_cofounder.get("phone", ""), key=f"cofounder_phone_{cofounder_index}", placeholder="+91 98765 43210")
            cofounder_email = st.text_input("Email", saved_cofounder.get("email", ""), key=f"cofounder_email_{cofounder_index}", placeholder="name@example.com")
            cofounder_linkedin = st.text_input("LinkedIn URL", saved_cofounder.get("linkedin_url", ""), key=f"cofounder_linkedin_{cofounder_index}", placeholder="https://www.linkedin.com/in/username")
            cofounder_website = st.text_input("Website URL", saved_cofounder.get("website_url", ""), key=f"cofounder_website_{cofounder_index}", placeholder="https://example.com")
            cofounder_education = st.text_area("Educational background", saved_cofounder.get("education", ""), key=f"cofounder_education_{cofounder_index}", height=75, placeholder="Degree, institution and year")
            cofounder_certification = st.text_area("Additional certificates", saved_cofounder.get("certifications", ""), key=f"cofounder_certification_{cofounder_index}", height=75, placeholder="Add details of any additional certificates")
            cofounder_additional_information = st.text_area("Additional information", saved_cofounder.get("additional_information", ""), key=f"cofounder_additional_information_{cofounder_index}", height=75, placeholder="Add any other relevant information")
            cofounder_cert_uploads = st.file_uploader("Upload certificates or supporting documents", type=["pdf", "png", "jpg", "jpeg"], accept_multiple_files=True, key=f"cofounder_cert_uploads_{cofounder_index}", help="Upload degree certificates, professional certifications, awards or experience documents.")
            cofounder_experience = st.text_area("Experience", saved_cofounder.get("experience", ""), key=f"cofounder_experience_{cofounder_index}", height=90, placeholder="Relevant work experience, projects and achievements")
            cofounder_company_work = st.text_area("Company work and responsibilities", saved_cofounder.get("company_work", ""), key=f"cofounder_company_work_{cofounder_index}", height=90, placeholder="What this co-founder works on in the company")
            cofounder_roles = st.text_area("Key roles", saved_cofounder.get("key_roles", ""), key=f"cofounder_roles_{cofounder_index}", height=75, placeholder="For example: CEO, Product, Technology, Finance or Marketing")
            cofounder_profile = {"name": cofounder_name.strip(), "phone": cofounder_phone.strip(), "email": cofounder_email.strip(), "linkedin_url": cofounder_linkedin.strip(), "website_url": cofounder_website.strip(), "education": cofounder_education.strip(), "certifications": cofounder_certification.strip(), "additional_information": cofounder_additional_information.strip(), "certification_files": saved_cofounder.get("certification_files", []), "experience": cofounder_experience.strip(), "company_work": cofounder_company_work.strip(), "key_roles": cofounder_roles.strip(), "new_certification_uploads": cofounder_cert_uploads}
            cofounder_profiles.append(cofounder_profile)
            if cofounder_index < cofounder_count - 1:
                st.divider()
        st.markdown("### Other Team Members")
        team = st.text_area("Other team members and their roles", existing_team_notes, height=110,
            placeholder="Add employees, advisors, their roles and key capabilities.")
        st.markdown("</div>",unsafe_allow_html=True)
        st.caption("* Required. Do not enter passwords, bank details, or confidential personal information.")
        save = st.form_submit_button("Save company profile", use_container_width=True)
        # Keep both profile form actions visually consistent: one solid blue, no orange frame or gradient.
        st.markdown("""<style>
        [data-testid="stMain"] .st-key-profile [data-testid="stFormSubmitButton"] button,
        [data-testid="stMain"] .st-key-profile [data-testid="stFormSubmitButton"] button:hover,
        [data-testid="stMain"] .st-key-profile [data-testid="stFormSubmitButton"] button:focus,
        [data-testid="stMain"] .st-key-profile [data-testid="stFormSubmitButton"] button:active {
            background: #174f9b !important;
            background-image: none !important;
            border: 1px solid #174f9b !important;
            color: #ffffff !important;
            box-shadow: none !important;
            outline: none !important;
        }
        [data-testid="stMain"] .st-key-profile [data-testid="stFormSubmitButton"] button * {
            background: transparent !important;
            background-image: none !important;
            color: #ffffff !important;
            -webkit-text-fill-color: #ffffff !important;
        }
        </style>""", unsafe_allow_html=True)
    if save:
        missing = []
        for label, value in [
            ("Registered company name", registered_company), ("Startup name", startup_name), ("Year of registration", str(year_registered) if year_registered > 0 else ""), ("Industry / sector", domain if domain != "Select a sector" else ""),
            ("Business model", model if model != "Select a business model" else ""), ("Website / public profile URL", website),
            ("Contact person name", contact_person_name), ("Company contact email", contact_email), ("Company contact phone number", contact_phone),
            ("Primary problem", primary_problem), ("Secondary problem", secondary_problem), ("Brief about solution", solution_brief), ("Detailed solution", solution), ("TAM", tam), ("SAM", sam), ("SOM", som), ("Target market description", market), ("Brief about startup", brief_about),
            ("Vision", vision), ("Mission", mission), ("Goals", goals)
        ]:
            if not value or not value.strip():
                missing.append(label)
        valid_url = bool(re.match(r"^https?://[^\s.]+(?:\.[^\s.]+)+", website.strip(), re.I)) if website else False
        valid_email = bool(re.match(r"^[^\s@]+@[^\s@]+\.[^\s@]+$", contact_email.strip())) if contact_email else False
        valid_phone = bool(re.match(r"^\+?[0-9][0-9\s().-]{7,19}$", contact_phone.strip())) if contact_phone else False
        missing_founders = [f"Founder {i} {label}" for i, founder in enumerate(founder_profiles, start=1) for label, key in (("full name", "name"), ("phone number", "phone"), ("email", "email"), ("LinkedIn URL", "linkedin_url")) if not founder[key]]
        founder_url_errors = []
        founder_email_errors = []
        founder_phone_errors = []
        for i, founder in enumerate(founder_profiles, start=1):
            for field_label in ("linkedin_url", "website_url"):
                url_value = founder[field_label]
                if url_value and not re.match(r"^https?://[^\s.]+(?:\.[^\s.]+)+", url_value, re.I):
                    founder_url_errors.append(f"Founder {i} {field_label.replace('_', ' ')}")
            if founder["email"] and not re.match(r"^[^\s@]+@[^\s@]+\.[^\s@]+$", founder["email"]):
                founder_email_errors.append(f"Founder {i} email")
            if founder["phone"] and not re.match(r"^\+?[0-9][0-9\s().-]{7,19}$", founder["phone"]):
                founder_phone_errors.append(f"Founder {i} phone")
        if missing or missing_founders:
            st.error("Please complete all required fields: " + ", ".join(missing + missing_founders))
        elif not valid_url:
            st.error("Enter a valid public URL starting with https:// or http://.")
        elif not valid_email:
            st.error("Enter a valid company contact email address.")
        elif not valid_phone:
            st.error("Enter a valid phone number with country code, for example +91 98765 43210.")
        elif founder_url_errors:
            st.error("Enter valid founder URLs starting with https:// or http:// for: " + ", ".join(founder_url_errors))
        elif founder_email_errors:
            st.error("Enter valid email addresses for: " + ", ".join(founder_email_errors))
        elif founder_phone_errors:
            st.error("Enter valid phone numbers for: " + ", ".join(founder_phone_errors))
        else:
            founder_upload_dir = os.path.join("uploads", str(p.startup_id if p else u["id"]), "founder_certificates")
            for founder_index, founder in enumerate(founder_profiles, start=1):
                saved_files = list(founder.get("certification_files", []))
                for uploaded_file in founder.pop("new_certification_uploads", []):
                    os.makedirs(founder_upload_dir, exist_ok=True)
                    safe_name = re.sub(r"[^A-Za-z0-9._-]", "_", os.path.basename(uploaded_file.name))
                    stored_name = f"founder_{founder_index}_{datetime.now().strftime('%Y%m%d%H%M%S%f')}_{safe_name}"
                    stored_path = os.path.join(founder_upload_dir, stored_name)
                    with open(stored_path, "wb") as output_file:
                        output_file.write(uploaded_file.getbuffer())
                    saved_files.append({"name": uploaded_file.name, "path": stored_path})
                founder["certification_files"] = saved_files
            cofounder_upload_dir = os.path.join("uploads", str(p.startup_id if p else u["id"]), "cofounder_certificates")
            for cofounder_index, cofounder in enumerate(cofounder_profiles, start=1):
                saved_files = list(cofounder.get("certification_files", []))
                for uploaded_file in cofounder.pop("new_certification_uploads", []):
                    os.makedirs(cofounder_upload_dir, exist_ok=True)
                    safe_name = re.sub(r"[^A-Za-z0-9._-]", "_", os.path.basename(uploaded_file.name))
                    stored_name = f"cofounder_{cofounder_index}_{datetime.now().strftime('%Y%m%d%H%M%S%f')}_{safe_name}"
                    stored_path = os.path.join(cofounder_upload_dir, stored_name)
                    with open(stored_path, "wb") as output_file:
                        output_file.write(uploaded_file.getbuffer())
                    saved_files.append({"name": uploaded_file.name, "path": stored_path})
                cofounder["certification_files"] = saved_files
            team_data = json.dumps({"founders": founder_profiles, "co_founders": cofounder_profiles, "other_team_members": team.strip()})
            optional_urls = {"LinkedIn URL": linkedin_url, "Other social media URL": social_media_url}
            invalid_optional = [label for label, url in optional_urls.items() if url.strip() and not re.match(r"^https?://[^\\s.]+(?:\\.[^\\s.]+)+", url.strip(), re.I)]
            if invalid_optional:
                st.error("Enter valid URLs starting with https:// or http:// for: " + ", ".join(invalid_optional))
                return
            values = dict(company_name=startup_name.strip(), registered_company=registered_company.strip(), startup_name=startup_name.strip(), year_registered=int(year_registered), brief_about=brief_about.strip(), about=primary_problem.strip(), primary_problem=primary_problem.strip(), secondary_problem=secondary_problem.strip(), problem_list=json.dumps([primary_problem.strip(), secondary_problem.strip()]), solution=solution.strip(), solution_brief=solution_brief.strip(), solution_type=solution_type, solution_problem_scope=solution_problem_scope, market=market.strip(), tam=tam.strip(), sam=sam.strip(), som=som.strip(), vision=vision.strip(), mission=mission.strip(), goals=goals.strip(), website=website.strip(), linkedin_url=linkedin_url.strip(), social_media_url=social_media_url.strip(), contact_person_name=contact_person_name.strip(), contact_email=contact_email.strip(), contact_phone=contact_phone.strip(), founding_team=team_data,
                          domain=domain, business_model=model)
            if p:
                for key, value in values.items():
                    setattr(p, key, value)
            else:
                s.add(StartupProfile(user_id=u["id"], **values))
            s.commit()
            st.success("Company profile saved successfully.")
            st.rerun()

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
    p=get_incubator(s,u["id"])
    page_header("Incubator profile","Build a trusted public profile so founders can understand your focus, programmes and support.")
    st.markdown('<div class="profile-guidance"><strong>Complete your incubator profile</strong><span>Provide accurate organization, programme, location and contact details. These details help startups decide whether your incubator is the right fit.</span></div>',unsafe_allow_html=True)
    with st.form("incprofile",clear_on_submit=False):
        st.markdown('<div class="profile-section">',unsafe_allow_html=True)
        st.markdown("### 1. Organization details")
        name=st.text_input("Registered incubator / organization name *",p.incubator_name if p else "",placeholder="e.g. ABC Innovation and Incubation Centre")
        about=st.text_area("About the incubator and its mission *",p.about if p else "",height=110,placeholder="Describe your organization, the founders you support and the outcomes you aim to create.")
        location=st.text_input("Office location *",p.location if p else "",placeholder="City, State")
        website=st.text_input("Official website *",p.website if p else "",placeholder="https://example.org")
        st.markdown("</div><div class='profile-section'>",unsafe_allow_html=True)
        st.markdown("### 2. Incubation focus and programmes")
        domains=st.text_area("Focus sectors and domains *",p.key_domains if p else "",height=90,placeholder="AI, agriculture, healthcare, clean energy, manufacturing...")
        programs=st.text_area("Programmes and founder support *",p.programs if p else "",height=110,placeholder="Describe pre-incubation, incubation, acceleration, mentoring, funding access and facilities.")
        st.markdown("</div><div class='profile-section'>",unsafe_allow_html=True)
        st.markdown("### 3. Contact and support")
        contact=st.text_input("Official contact email *",p.contact_email if p else u["email"],placeholder="incubator@example.org")
        st.caption("* Required. Use official organization contact details. Do not enter passwords or confidential financial information.")
        st.markdown("</div>",unsafe_allow_html=True)
        save=st.form_submit_button("Save incubator profile",use_container_width=True)
    if save:
        required={"Organization name":name,"About and mission":about,"Office location":location,"Website":website,"Focus domains":domains,"Programmes and support":programs,"Contact email":contact}
        missing=[label for label,value in required.items() if not value or not value.strip()]
        valid_url=bool(re.match(r"^https?://[^\s.]+(?:\.[^\s.]+)+",website.strip(),re.I)) if website else False
        valid_email=bool(re.match(r"^[^\s@]+@[^\s@]+\.[^\s@]+$",contact.strip())) if contact else False
        if missing: st.error("Please complete all required fields: "+", ".join(missing))
        elif not valid_url: st.error("Enter a valid official website starting with https:// or http://.")
        elif not valid_email: st.error("Enter a valid official contact email address.")
        else:
            values=dict(incubator_name=name.strip(),about=about.strip(),key_domains=domains.strip(),programs=programs.strip(),location=location.strip(),website=website.strip(),contact_email=contact.strip())
            if p:
                for key,value in values.items(): setattr(p,key,value)
            else: s.add(Incubator(user_id=u["id"],**values))
            s.commit(); st.success("Incubator profile saved successfully."); st.rerun()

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
    if role=="startup":
        nav_key="startup_nav"
        pages=[("▦","Dashboard"),("🏢","Company Profile"),("▤","Startup Pitch"),("⌕","Incubator Discovery"),("▣","My Applications"),("▤","Documents"),("♧","Government Grants"),("◇","Investors"),("▣","Job Openings")]
        role_icon="🚀"; role_title="Startup Workspace"; role_sub="FOUNDER ACCOUNT"
        rename={"Company Profile":"Company Details","Incubator Discovery":"Incubator Directory","Documents":"Onboarding Documents"}
    elif role=="incubator":
        nav_key="incubator_nav"
        pages=[("▦","Dashboard"),("🏢","Incubator Profile"),("▤","Programs & Cohorts"),("▣","Startup Applications"),("♧","Mentor Connect"),("◇","Investor Connect"),("▤","Partners & Documents"),("▥","Funding & Traction")]
        role_icon="🏛️"; role_title="Incubator Workspace"; role_sub="INCUBATOR ADMIN"
        rename={"Incubator Profile":"Incubator Information"}
    else:
        st.error("Unknown account role. Contact the system administrator."); return

    page_labels=[label for _,label in pages]
    icon_map={label:icon for icon,label in pages}
    if nav_key not in st.session_state or st.session_state[nav_key] not in page_labels:
        st.session_state[nav_key]="Dashboard"

    brand_col, account_col = st.columns([5, 2], vertical_alignment="center")
    with brand_col:
        st.markdown(
            f"<div class='workspace-topbar'><div class='workspace-topbar-brand'>"
            f"<div class='workspace-topbar-logo'>{role_icon}</div><div>"
            f"<div class='workspace-topbar-name'>StartupSetu AI</div>"
            f"<div class='workspace-topbar-sub'>PRAGYAN AI · {role_title.upper()}</div>"
            f"</div></div></div>",
            unsafe_allow_html=True
        )
    with account_col:
        st.markdown(
            f"<div class='workspace-topbar-account'><strong>{u['name']}</strong><br>{role_sub}</div>",
            unsafe_allow_html=True
        )
        if st.button("↩ Sign out",key="topbar_signout",use_container_width=True):
            st.session_state.clear()
            st.rerun()

    # Uniform single-colour button navigation for both workspace roles.
    with st.container(key="workspace_navigation"):
        nav_cols=st.columns(min(5,len(page_labels)), gap="small")
        for index, label in enumerate(page_labels):
            with nav_cols[index % len(nav_cols)]:
                selected = st.session_state[nav_key] == label
                button_label = f"{'✓ ' if selected else ''}{icon_map[label]}  {label}"
                if st.button(
                    button_label,
                    key=f"{nav_key}_button_{index}",
                    type="primary",
                    use_container_width=True
                ):
                    st.session_state[nav_key]=label
                    st.rerun()
    choice=rename.get(st.session_state[nav_key],st.session_state[nav_key])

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