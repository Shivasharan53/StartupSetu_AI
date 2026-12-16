import os
from datetime import datetime, date
from decimal import Decimal
import bcrypt
import streamlit as st
from dotenv import load_dotenv
from sqlalchemy import (
    create_engine, Column, Integer, String, Text, DateTime, Date, Numeric,
    ForeignKey, UniqueConstraint
)
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

load_dotenv(override=True)
st.set_page_config(page_title="StartupSetu AI", page_icon="🚀", layout="wide")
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
# Add the account link to an older incubators table created before authentication.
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
    st.title("🚀 StartupSetu AI")
    st.caption("AI-Enabled Startup & Incubator Facilitation Platform")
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
                        s.add(u); s.commit()
                        st.success("Account created. Please log in.")

def startup_dashboard(s, u):
    profile = get_startup(s, u["id"])
    st.title("Startup Dashboard")
    st.write(f"Welcome, **{u['name']}**")
    c1,c2,c3 = st.columns(3)
    c1.metric("Profile", "Complete" if profile else "Not created")
    c2.metric("Incubator applications", s.query(Application).filter_by(startup_id=profile.startup_id).count() if profile else 0)
    c3.metric("Available grants", s.query(Grant).filter_by(grant_status="Active").count())
    st.info("Complete your company profile, pitch and incubation applications from the pages in the sidebar.")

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
    st.title("Incubator Directory")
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

def main():
    u=current_user()
    if not u:
        login_page(); return
    with st.sidebar:
        st.title("🚀 StartupSetu AI")
        st.caption(f"{u['name']} | {u['role'].title()}")
        if st.button("Logout"):
            st.session_state.clear(); st.rerun()
    try:
        with db() as s:
            if u["role"]=="startup":
                p=get_startup(s,u["id"])
                pages=["Dashboard","Company Details","Startup Pitch","Incubator Directory","My Applications","Onboarding Documents","Government Grants","Investors","Job Openings"]
                choice=st.sidebar.radio("Startup Workspace",pages)
                if choice=="Dashboard": startup_dashboard(s,u)
                elif choice=="Company Details": startup_profile_page(s,u)
                elif choice=="Startup Pitch": pitch_page(s,u)
                elif choice=="Incubator Directory": incubator_directory(s,u)
                elif choice=="My Applications": applications_page(s,u)
                elif choice=="Onboarding Documents": documents_page(s,u)
                elif choice=="Government Grants": grants_page(s)
                elif choice=="Investors": investor_jobs_page(s,"Investors")
                elif choice=="Job Openings": investor_jobs_page(s,"Jobs")
            elif u["role"]=="incubator":
                inc=get_incubator(s,u["id"])
                pages=["Dashboard","Incubator Information","Programs & Cohorts","Startup Applications","Mentor Connect","Investor Connect","Partners & Documents","Funding & Traction"]
                choice=st.sidebar.radio("Incubator Workspace",pages)
                if choice=="Dashboard":
                    st.title("Incubator Dashboard")
                    if inc:
                        c1,c2,c3=st.columns(3)
                        c1.metric("Programs",s.query(IncubatorProgram).filter_by(incubator_id=inc.incubator_id).count())
                        c2.metric("Applications",s.query(Application).filter_by(incubator_id=inc.incubator_id).count())
                        c3.metric("Mentors",s.query(Mentor).filter_by(incubator_id=inc.incubator_id).count())
                        st.success(f"Welcome to {inc.incubator_name}")
                    else: st.info("Create your incubator profile to activate the dashboard.")
                elif choice=="Incubator Information": incubator_profile_page(s,u)
                elif not inc: st.warning("Please create your incubator profile first.")
                elif choice=="Programs & Cohorts": incubator_programs_page(s,inc)
                elif choice=="Startup Applications": incubator_applications_page(s,inc)
                elif choice=="Mentor Connect": incubator_mentor_page(s,inc)
                elif choice=="Investor Connect": incubator_investor_page(s,inc)
                elif choice=="Partners & Documents": incubator_resources_page(s,inc)
                elif choice=="Funding & Traction": incubator_funding_page(s,inc)
            else:
                st.error("Unknown account role. Contact the system administrator.")
    except Exception as e:
        st.error("A database operation failed. Check the database connection and table permissions.")
        st.exception(e)

if __name__ == "__main__":
    main()