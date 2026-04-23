"""Streamlit frontend for Apply4Job - CrewAI multi-agent job hunting system."""

import json
import sqlite3
import subprocess
import sys
import threading
import time
from datetime import datetime
from pathlib import Path

import streamlit as st
import yaml

# ---------- paths ----------
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_DIR = PROJECT_ROOT / "output"
DB_DIR = PROJECT_ROOT / "db"
DB_PATH = DB_DIR / "applications.db"
CONFIG_PATH = DATA_DIR / "config.yaml"

# ---------- helpers ----------


def load_config_yaml() -> dict:
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def save_config_yaml(config: dict):
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        yaml.dump(config, f, allow_unicode=True, default_flow_style=False, sort_keys=False)


def load_resume_yaml(lang: str = "zh") -> dict:
    path = DATA_DIR / f"resume_{lang}.yaml"
    if not path.exists():
        return {}
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def save_resume_yaml(data: dict, lang: str = "zh"):
    path = DATA_DIR / f"resume_{lang}.yaml"
    with open(path, "w", encoding="utf-8") as f:
        yaml.dump(data, f, allow_unicode=True, default_flow_style=False, sort_keys=False)


def get_db_connection() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.execute("""
        CREATE TABLE IF NOT EXISTS applications (
            job_id TEXT PRIMARY KEY,
            job_title TEXT NOT NULL,
            company TEXT NOT NULL,
            url TEXT,
            applied_at TEXT NOT NULL,
            method TEXT,
            status TEXT DEFAULT 'applied',
            resume_path TEXT,
            cover_letter_path TEXT,
            notes TEXT
        )
    """)
    conn.commit()
    return conn


def get_applications() -> list[dict]:
    conn = get_db_connection()
    cursor = conn.execute(
        "SELECT job_id, job_title, company, url, applied_at, method, status, resume_path, cover_letter_path, notes "
        "FROM applications ORDER BY applied_at DESC"
    )
    cols = [d[0] for d in cursor.description]
    rows = [dict(zip(cols, row)) for row in cursor.fetchall()]
    conn.close()
    return rows


def get_output_files(subdir: str) -> list[Path]:
    d = OUTPUT_DIR / subdir
    if not d.exists():
        return []
    return sorted(d.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True)


# ---------- page config ----------
st.set_page_config(
    page_title="Apply4Job",
    page_icon="briefcase",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- sidebar navigation ----------
st.sidebar.title("Apply4Job")
st.sidebar.caption("CrewAI Multi-Agent Job Hunting")

page = st.sidebar.radio(
    "Navigate",
    ["Dashboard", "Config", "Resume", "Run Flow", "Results"],
    label_visibility="collapsed",
)

# ====================================================================
# PAGE: Dashboard
# ====================================================================
if page == "Dashboard":
    st.title("Dashboard")

    # Stats row
    apps = get_applications()
    resumes = get_output_files("resumes")
    cover_letters = get_output_files("cover_letters")
    config = load_config_yaml()
    prefs = config.get("preferences", {})

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Applications", len(apps))
    col2.metric("Tailored Resumes", len(resumes))
    col3.metric("Cover Letters", len(cover_letters))
    col4.metric("Dry Run", "ON" if prefs.get("dry_run", True) else "OFF")

    st.divider()

    # Config summary
    st.subheader("Current Config")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown(f"**Target Roles:** {', '.join(prefs.get('target_roles', []))}")
        st.markdown(f"**Locations:** {', '.join(prefs.get('locations', []))}")
        st.markdown(f"**Keywords:** {', '.join(prefs.get('keywords', []))}")
    with c2:
        st.markdown(f"**Platforms:** {', '.join(prefs.get('platforms', []))}")
        st.markdown(f"**Model:** {prefs.get('model', 'gpt-4o-mini')}")
        st.markdown(f"**Max Applications:** {prefs.get('max_applications_per_run', 10)}")

    st.divider()

    # Recent applications
    st.subheader("Recent Applications")
    if apps:
        for app in apps[:5]:
            status_color = {"applied": "blue", "interview": "green", "rejected": "red", "offer": "rainbow"}.get(
                app.get("status", ""), "gray"
            )
            st.markdown(
                f":{status_color}[**{app['status'].upper()}**] "
                f"**{app['job_title']}** @ {app['company']}  \n"
                f"<small>{app['applied_at']} | {app.get('method', '-')}</small>",
                unsafe_allow_html=True,
            )
    else:
        st.info("No applications recorded yet. Go to **Run Flow** to start!")

# ====================================================================
# PAGE: Config
# ====================================================================
elif page == "Config":
    st.title("Configuration")
    st.caption(f"Editing `{CONFIG_PATH.relative_to(PROJECT_ROOT)}`")

    config = load_config_yaml()
    prefs = config.get("preferences", {})
    profile = config.get("profile", {})
    email_cfg = config.get("email", {})

    with st.form("config_form"):
        st.subheader("Profile")
        c1, c2 = st.columns(2)
        profile["name"] = c1.text_input("Name", value=profile.get("name", ""))
        profile["email"] = c2.text_input("Email", value=profile.get("email", ""))
        c3, c4 = st.columns(2)
        profile["phone"] = c3.text_input("Phone", value=profile.get("phone", ""))
        profile["linkedin"] = c4.text_input("LinkedIn", value=profile.get("linkedin", ""))
        profile["website"] = st.text_input("Website", value=profile.get("website", ""))

        st.subheader("Search Preferences")
        prefs["target_roles"] = [
            r.strip() for r in st.text_area(
                "Target Roles (one per line)",
                value="\n".join(prefs.get("target_roles", [])),
            ).split("\n") if r.strip()
        ]
        c5, c6 = st.columns(2)
        prefs["keywords"] = [
            k.strip() for k in c5.text_area(
                "Keywords (one per line)",
                value="\n".join(prefs.get("keywords", [])),
            ).split("\n") if k.strip()
        ]
        prefs["locations"] = [
            l.strip() for l in c6.text_area(
                "Locations (one per line)",
                value="\n".join(prefs.get("locations", [])),
            ).split("\n") if l.strip()
        ]

        available_platforms = ["linkedin", "indeed", "glassdoor", "google", "zip_recruiter", "baidu"]
        prefs["platforms"] = st.multiselect(
            "Platforms",
            options=available_platforms,
            default=[p for p in prefs.get("platforms", []) if p in available_platforms],
        )

        st.subheader("Run Settings")
        c7, c8, c9 = st.columns(3)
        prefs["salary_min"] = c7.number_input("Min Salary", value=prefs.get("salary_min", 0), step=1000)
        prefs["experience_years"] = c8.number_input("Experience Years", value=prefs.get("experience_years", 0))
        prefs["max_applications_per_run"] = c9.number_input(
            "Max Applications / Run", value=prefs.get("max_applications_per_run", 10), min_value=1
        )

        c10, c11 = st.columns(2)
        prefs["language"] = c10.selectbox(
            "Resume Language", options=["zh", "en", "zh+en"],
            index=["zh", "en", "zh+en"].index(prefs.get("language", "zh")),
        )
        prefs["model"] = c11.text_input("LLM Model", value=prefs.get("model", "gpt-4o-mini"))
        prefs["dry_run"] = st.toggle("Dry Run Mode", value=prefs.get("dry_run", True))

        st.subheader("Email (SMTP)")
        e1, e2 = st.columns(2)
        email_cfg["smtp_server"] = e1.text_input("SMTP Server", value=email_cfg.get("smtp_server", "smtp.gmail.com"))
        email_cfg["smtp_port"] = e2.number_input("SMTP Port", value=email_cfg.get("smtp_port", 587))
        email_cfg["subject_template"] = st.text_input(
            "Subject Template", value=email_cfg.get("subject_template", "Application for {job_title} - {name}")
        )

        submitted = st.form_submit_button("Save Config", type="primary", use_container_width=True)
        if submitted:
            config["profile"] = profile
            config["preferences"] = prefs
            config["email"] = email_cfg
            save_config_yaml(config)
            st.success("Config saved!")

# ====================================================================
# PAGE: Resume
# ====================================================================
elif page == "Resume":
    st.title("Resume")

    lang = st.radio("Language", ["zh", "en"], horizontal=True)
    resume = load_resume_yaml(lang)

    if not resume:
        st.warning(f"`data/resume_{lang}.yaml` not found.")
    else:
        tab_view, tab_edit = st.tabs(["View", "Edit YAML"])

        with tab_view:
            st.subheader(resume.get("name", ""))
            contact = " | ".join(filter(None, [
                resume.get("email"), resume.get("phone"),
                resume.get("linkedin"), resume.get("website"),
            ]))
            if contact:
                st.caption(contact)

            if resume.get("summary"):
                st.markdown(f"*{resume['summary']}*")

            for section in resume.get("sections", []):
                sec_name = section["section_name"].replace("_", " ").title()
                st.markdown(f"### {sec_name}")

                for item in section.get("items", []):
                    st.markdown(
                        f"**{item.get('title', '')}** | {item.get('organization', '')} | "
                        f"`{item.get('date_range', '')}`"
                    )
                    for d in item.get("details", []):
                        st.markdown(f"- {d}")

                for raw in section.get("raw_items", []):
                    st.markdown(f"- {raw}")

        with tab_edit:
            yaml_text = yaml.dump(resume, allow_unicode=True, default_flow_style=False, sort_keys=False)
            edited = st.text_area("Resume YAML", value=yaml_text, height=500)
            if st.button("Save Resume", type="primary"):
                try:
                    parsed = yaml.safe_load(edited)
                    save_resume_yaml(parsed, lang)
                    st.success(f"Resume ({lang}) saved!")
                    st.rerun()
                except yaml.YAMLError as e:
                    st.error(f"Invalid YAML: {e}")

# ====================================================================
# PAGE: Run Flow
# ====================================================================
elif page == "Run Flow":
    st.title("Run Job Hunting Flow")

    config = load_config_yaml()
    prefs = config.get("preferences", {})
    dry_run = prefs.get("dry_run", True)

    if dry_run:
        st.info("Running in **Dry Run** mode - no real applications will be sent.")
    else:
        st.warning("Running in **LIVE** mode - applications WILL be sent!")

    st.markdown(
        f"**Targets:** {', '.join(prefs.get('target_roles', []))}  \n"
        f"**Locations:** {', '.join(prefs.get('locations', []))}  \n"
        f"**Max applications:** {prefs.get('max_applications_per_run', 10)}"
    )

    # Initialize session state
    if "flow_running" not in st.session_state:
        st.session_state.flow_running = False
    if "flow_log" not in st.session_state:
        st.session_state.flow_log = ""
    if "flow_process" not in st.session_state:
        st.session_state.flow_process = None

    def run_flow():
        """Run the flow as a subprocess and capture output."""
        cmd = [
            sys.executable, "-m", "apply4job.main",
        ]
        if not dry_run:
            cmd.append("--no-dry-run")

        env = {
            **dict(__import__("os").environ),
            "PYTHONPATH": str(PROJECT_ROOT / "src"),
            "PYTHONUNBUFFERED": "1",
        }

        proc = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            cwd=str(PROJECT_ROOT),
            env=env,
        )
        st.session_state.flow_process = proc

        output_lines = []
        for line in proc.stdout:
            output_lines.append(line)
            st.session_state.flow_log = "".join(output_lines)

        proc.wait()
        st.session_state.flow_running = False

    col_start, col_stop = st.columns(2)
    with col_start:
        if st.button(
            "Start Flow",
            type="primary",
            disabled=st.session_state.flow_running,
            use_container_width=True,
        ):
            if not dry_run:
                st.session_state.flow_confirmed = True
            st.session_state.flow_running = True
            st.session_state.flow_log = ""
            thread = threading.Thread(target=run_flow, daemon=True)
            thread.start()
            st.rerun()

    with col_stop:
        if st.button(
            "Stop",
            disabled=not st.session_state.flow_running,
            use_container_width=True,
        ):
            proc = st.session_state.flow_process
            if proc and proc.poll() is None:
                proc.terminate()
            st.session_state.flow_running = False
            st.rerun()

    # Log display
    st.subheader("Output Log")
    if st.session_state.flow_running:
        st.status("Flow is running...", state="running")

    log_container = st.container(height=500)
    log_container.code(st.session_state.flow_log or "(no output yet)", language="text")

    # Auto-refresh while running
    if st.session_state.flow_running:
        time.sleep(2)
        st.rerun()

# ====================================================================
# PAGE: Results
# ====================================================================
elif page == "Results":
    st.title("Results")

    tab_apps, tab_resumes, tab_letters = st.tabs(["Applications", "Tailored Resumes", "Cover Letters"])

    # --- Applications ---
    with tab_apps:
        apps = get_applications()
        if not apps:
            st.info("No application records yet.")
        else:
            st.metric("Total Applications", len(apps))

            # Status filter
            statuses = sorted({a["status"] for a in apps})
            selected_status = st.multiselect("Filter by status", statuses, default=statuses)
            filtered = [a for a in apps if a["status"] in selected_status]

            for app in filtered:
                with st.expander(f"{app['job_title']} @ {app['company']} — [{app['status']}]"):
                    c1, c2 = st.columns(2)
                    c1.markdown(f"**Job ID:** `{app['job_id']}`")
                    c2.markdown(f"**Method:** {app.get('method', '-')}")
                    st.markdown(f"**Applied at:** {app['applied_at']}")
                    if app.get("url"):
                        st.markdown(f"**URL:** {app['url']}")
                    if app.get("resume_path"):
                        st.markdown(f"**Resume:** `{app['resume_path']}`")
                    if app.get("cover_letter_path"):
                        st.markdown(f"**Cover Letter:** `{app['cover_letter_path']}`")
                    if app.get("notes"):
                        st.markdown(f"**Notes:** {app['notes']}")

                    # Status update
                    new_status = st.selectbox(
                        "Update status",
                        ["applied", "interview", "rejected", "offer"],
                        index=["applied", "interview", "rejected", "offer"].index(app.get("status", "applied")),
                        key=f"status_{app['job_id']}",
                    )
                    if new_status != app["status"]:
                        if st.button("Save", key=f"save_{app['job_id']}"):
                            conn = get_db_connection()
                            conn.execute(
                                "UPDATE applications SET status = ? WHERE job_id = ?",
                                (new_status, app["job_id"]),
                            )
                            conn.commit()
                            conn.close()
                            st.success("Status updated!")
                            st.rerun()

    # --- Tailored Resumes ---
    with tab_resumes:
        resumes = get_output_files("resumes")
        if not resumes:
            st.info("No tailored resumes generated yet.")
        else:
            st.metric("Tailored Resumes", len(resumes))
            for f in resumes:
                with st.expander(f.stem):
                    content = f.read_text(encoding="utf-8")
                    try:
                        data = yaml.safe_load(content)
                        st.markdown(f"**{data.get('name', '')}** — {data.get('summary', '')[:100]}...")
                    except Exception:
                        pass
                    st.code(content, language="yaml")

    # --- Cover Letters ---
    with tab_letters:
        letters = get_output_files("cover_letters")
        if not letters:
            st.info("No cover letters generated yet.")
        else:
            st.metric("Cover Letters", len(letters))
            for f in letters:
                with st.expander(f.stem):
                    content = f.read_text(encoding="utf-8")
                    st.markdown(content)
