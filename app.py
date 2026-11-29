from pathlib import Path
from datetime import timedelta
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st


st.set_page_config(
    page_title="Christite | Smart University Community, Academic Collaboration & Faculty Interaction Platform",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATA_PATH = Path(__file__).resolve().parent / "data" / "christite_community_data.csv"

REQUIRED_COLUMNS = [
    "activity_id", "activity_date", "student_id", "student_name", "department",
    "semester", "section", "subject", "activity_type", "post_category",
    "post_title", "views", "likes", "comments", "shares", "resource_type",
    "downloads", "faculty_name", "question_status", "response_hours",
    "attendance_pct", "cgpa", "academic_year",
]

NAV_PAGES = [
    "Overview",
    "Community Insights",
    "Resource Hub",
    "Faculty Interaction",
    "Academic Insights",
]

PAGE_DESCRIPTIONS = {
    "Overview": "Campus-wide participation, department activity, resource reach, and engagement overview.",
    "Community Insights": "Student discussions, category trends, reach vs. interaction, and top posts.",
    "Resource Hub": "Shared study materials, download demand by subject, and format distribution.",
    "Faculty Interaction": "Student query resolution rates, response turnaround times, and faculty workload.",
    "Academic Insights": "Student-level attendance, CGPA distributions, and subject engagement patterns.",
}

PALETTE = ["#2dd4bf", "#38bdf8", "#f59e0b", "#818cf8", "#34d399", "#94a3b8"]
TEAL_SCALE = ["#115e59", "#0d9488", "#14b8a6", "#2dd4bf", "#5eead4"]


def inject_styles():
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');

        html, body, [class*="css"] {
            font-family: 'DM Sans', -apple-system, BlinkMacSystemFont, sans-serif;
            color: #f1f5f9;
        }
        .stApp {
            background-color: #0b1120;
        }
        .block-container {
            padding-top: 1.25rem;
            padding-bottom: 2.5rem;
            max-width: 1460px;
        }

        /* Sidebar */
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #090f1d 0%, #0f172a 100%);
            border-right: 1px solid #1e293b;
        }
        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] span,
        [data-testid="stSidebar"] div {
            color: #e2e8f0;
        }
        [data-testid="stSidebar"] .stMultiSelect [data-baseweb="select"] > div,
        [data-testid="stSidebar"] .stSelectbox [data-baseweb="select"] > div,
        [data-testid="stSidebar"] .stDateInput input {
            background-color: #1e293b;
            border-color: #334155;
            color: #f8fafc;
        }
        [data-testid="stSidebar"] [data-baseweb="tag"] {
            background-color: #0f766e;
            color: #ffffff;
        }
        [data-testid="stSidebar"] button[kind="secondary"] {
            background-color: #1e293b;
            border: 1px solid #334155;
            color: #f1f5f9;
        }
        [data-testid="stSidebar"] button[kind="secondary"]:hover {
            background-color: #0f766e;
            border-color: #14b8a6;
            color: #ffffff;
        }
        .sidebar-brand {
            padding: 0.4rem 0.2rem 1rem 0.2rem;
            border-bottom: 1px solid #1e293b;
            margin-bottom: 1rem;
        }
        .sidebar-eyebrow {
            font-size: 0.68rem;
            letter-spacing: 0.16em;
            text-transform: uppercase;
            color: #2dd4bf !important;
            font-weight: 700;
        }
        .sidebar-title {
            font-family: 'Plus Jakarta Sans', sans-serif;
            font-size: 1.35rem;
            font-weight: 800;
            line-height: 1.25;
            margin-top: 0.2rem;
            color: #ffffff !important;
        }
        .sidebar-sub {
            font-size: 0.76rem;
            color: #94a3b8 !important;
            margin-top: 0.25rem;
        }
        .sidebar-section {
            font-size: 0.7rem;
            font-weight: 700;
            letter-spacing: 0.12em;
            text-transform: uppercase;
            color: #38bdf8 !important;
            margin: 0.6rem 0 0.45rem 0;
        }
        .sidebar-status {
            background-color: #111827;
            border: 1px solid #1e293b;
            border-radius: 10px;
            padding: 0.75rem 0.9rem;
            font-size: 0.84rem;
            line-height: 1.65;
            color: #cbd5e1 !important;
        }
        .sidebar-status strong {
            color: #2dd4bf !important;
        }

        /* Hero Banner */
        .hero-banner {
            background: linear-gradient(125deg, #0f172a 0%, #132a46 52%, #0f4c5c 100%);
            border: 1px solid rgba(45, 212, 191, 0.22);
            border-radius: 16px;
            padding: 1.45rem 1.85rem;
            color: #f8fafc;
            box-shadow: 0 12px 32px rgba(0, 0, 0, 0.35);
            margin-bottom: 0.9rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 1.5rem;
            flex-wrap: wrap;
        }
        .hero-eyebrow {
            text-transform: uppercase;
            letter-spacing: 0.15em;
            font-size: 0.68rem;
            font-weight: 700;
            color: #5eead4;
            margin-bottom: 0.35rem;
        }
        .hero-banner h1 {
            font-family: 'Plus Jakarta Sans', sans-serif;
            font-size: 1.85rem;
            font-weight: 800;
            margin: 0 0 0.3rem 0;
            color: #ffffff;
            letter-spacing: -0.02em;
        }
        .hero-banner p {
            margin: 0;
            font-size: 0.92rem;
            color: #cbd5e1;
            max-width: 780px;
        }
        .hero-pills {
            display: flex;
            gap: 0.55rem;
            flex-wrap: wrap;
            align-items: center;
        }
        .hero-pill {
            background: rgba(15, 23, 42, 0.55);
            border: 1px solid rgba(45, 212, 191, 0.32);
            border-radius: 999px;
            padding: 0.38rem 0.85rem;
            font-size: 0.76rem;
            font-weight: 600;
            color: #e2e8f0;
            white-space: nowrap;
        }

        /* Horizontal Navigation Tabs */
        div[data-testid="stRadio"] > div[role="radiogroup"] {
            display: flex;
            flex-direction: row;
            flex-wrap: wrap;
            gap: 0.45rem;
            background: #111827;
            padding: 0.35rem;
            border-radius: 12px;
            border: 1px solid #1e293b;
            box-shadow: 0 2px 10px rgba(0, 0, 0, 0.25);
        }
        div[data-testid="stRadio"] > div[role="radiogroup"] label {
            margin: 0;
            padding: 0.48rem 0.95rem;
            border-radius: 8px;
            cursor: pointer;
            transition: all 0.16s ease;
            border: 1px solid transparent;
        }
        div[data-testid="stRadio"] > div[role="radiogroup"] label > div:first-child {
            display: none;
        }
        div[data-testid="stRadio"] > div[role="radiogroup"] label p {
            font-size: 0.86rem;
            font-weight: 600;
            color: #94a3b8;
            margin: 0;
        }
        div[data-testid="stRadio"] > div[role="radiogroup"] label:hover {
            background-color: #1e293b;
        }
        div[data-testid="stRadio"] > div[role="radiogroup"] label:hover p {
            color: #f1f5f9;
        }
        div[data-testid="stRadio"] > div[role="radiogroup"] label:has(input:checked) {
            background-color: #0f766e;
            box-shadow: 0 2px 10px rgba(20, 184, 166, 0.28);
        }
        div[data-testid="stRadio"] > div[role="radiogroup"] label:has(input:checked) p {
            color: #ffffff;
            font-weight: 700;
        }

        /* Upload & Download buttons */
        div[data-testid="stPopover"] > button {
            height: 46px;
            border-radius: 12px;
            border: 1px solid #334155;
            background-color: #111827;
            color: #f1f5f9;
            font-weight: 600;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
        }
        div[data-testid="stPopover"] > button:hover {
            border-color: #14b8a6;
            color: #2dd4bf;
            background-color: #0f292e;
        }
        div[data-testid="stDownloadButton"] > button {
            border-radius: 10px;
            border: 1px solid #334155;
            background-color: #111827;
            color: #f1f5f9;
            font-weight: 600;
        }
        div[data-testid="stDownloadButton"] > button:hover {
            border-color: #14b8a6;
            color: #2dd4bf;
            background-color: #0f292e;
        }

        /* Context bar */
        .context-strip {
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 0.5rem;
            padding: 0.6rem 0.2rem 0.95rem 0.2rem;
            font-size: 0.83rem;
            color: #94a3b8;
        }
        .context-strip strong {
            color: #e2e8f0;
        }

        /* KPI Cards */
        .kpi-card {
            background: #111827;
            border: 1px solid #1e293b;
            border-top: 3px solid #14b8a6;
            border-radius: 13px;
            padding: 1rem 1.15rem;
            min-height: 112px;
            box-shadow: 0 4px 16px rgba(0, 0, 0, 0.24);
        }
        .kpi-label {
            font-size: 0.72rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.07em;
            color: #94a3b8;
            margin-bottom: 0.45rem;
        }
        .kpi-value {
            font-family: 'Plus Jakarta Sans', sans-serif;
            font-size: 1.7rem;
            font-weight: 800;
            color: #f8fafc;
            line-height: 1.15;
        }
        .kpi-note {
            font-size: 0.76rem;
            color: #94a3b8;
            margin-top: 0.38rem;
        }

        /* Section headers */
        .section-head {
            margin: 1.35rem 0 0.65rem 0;
        }
        .section-head h3 {
            font-family: 'Plus Jakarta Sans', sans-serif;
            font-size: 1.15rem;
            font-weight: 700;
            color: #f1f5f9;
            margin: 0 0 0.15rem 0;
        }
        .section-head p {
            font-size: 0.82rem;
            color: #94a3b8;
            margin: 0;
        }

        /* Containers / Tables */
        div[data-testid="stVerticalBlockBorderWrapper"] {
            background-color: #111827;
            border: 1px solid #1e293b;
            border-radius: 14px;
            box-shadow: 0 4px 18px rgba(0, 0, 0, 0.24);
        }
        div[data-testid="stDataFrame"] {
            border-radius: 10px;
            overflow: hidden;
        }
        hr {
            border-color: #1e293b;
        }
        .footnote {
            font-size: 0.77rem;
            color: #94a3b8;
            margin-top: 0.5rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def prepare_dataframe(raw_df):
    df = raw_df.copy()
    df.columns = [str(c).strip() for c in df.columns]
    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        return None, missing

    df["activity_date"] = pd.to_datetime(df["activity_date"], errors="coerce")
    numeric_cols = [
        "semester", "views", "likes", "comments", "shares",
        "downloads", "response_hours", "attendance_pct", "cgpa",
    ]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=["activity_date"]).copy()
    for col in ["views", "likes", "comments", "shares", "downloads"]:
        df[col] = df[col].fillna(0).clip(lower=0)

    for col in [
        "department", "subject", "activity_type", "post_category",
        "resource_type", "faculty_name", "question_status", "academic_year",
    ]:
        df[col] = df[col].fillna("Unknown").astype(str).str.strip()

    return df, []


@st.cache_data(show_spinner=False)
def load_default_dataset(path_str):
    raw = pd.read_csv(path_str)
    df, missing = prepare_dataframe(raw)
    if missing:
        raise ValueError(f"Default dataset missing required columns: {', '.join(missing)}")
    return df


def load_active_dataset(uploaded_file):
    if uploaded_file is not None:
        try:
            raw = pd.read_csv(uploaded_file)
            df, missing = prepare_dataframe(raw)
            if missing:
                st.error(
                    f"Uploaded CSV is missing required columns: {', '.join(missing)}. "
                    "Showing the default university dataset instead."
                )
            elif df.empty:
                st.error(
                    "Uploaded CSV has no valid rows after date parsing. "
                    "Showing the default university dataset instead."
                )
            else:
                return df, f"Uploaded CSV ({uploaded_file.name})", True
        except Exception as exc:
            st.error(f"Could not read uploaded CSV ({exc}). Showing the default dataset instead.")

    if not DATA_PATH.exists():
        st.error(f"Default dataset not found at `{DATA_PATH}`.")
        st.stop()

    df = load_default_dataset(str(DATA_PATH))
    return df, "Default Dataset (christite_community_data.csv)", False


def metric_card(label, value, note):
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def section_header(title, subtitle):
    st.markdown(
        f"""
        <div class="section-head">
            <h3>{title}</h3>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def style_figure(fig, title, height=340, show_legend=True, xaxis_title=None, yaxis_title=None):
    fig.update_layout(
        template="plotly_dark",
        title=dict(
            text=title,
            font=dict(family="Plus Jakarta Sans, sans-serif", size=15, color="#f1f5f9"),
            x=0,
            xanchor="left",
        ),
        font=dict(family="DM Sans, sans-serif", size=12, color="#cbd5e1"),
        height=height,
        margin=dict(l=12, r=12, t=44, b=14),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=show_legend,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            title_text="",
            font=dict(color="#cbd5e1"),
        ),
        hoverlabel=dict(
            bgcolor="#1e293b",
            bordercolor="#2dd4bf",
            font_color="#f8fafc",
            font_size=12,
        ),
    )
    fig.update_xaxes(showgrid=False, linecolor="#334155", tickfont=dict(color="#94a3b8"), title_font=dict(color="#cbd5e1"))
    fig.update_yaxes(gridcolor="#1e293b", zerolinecolor="#334155", tickfont=dict(color="#94a3b8"), title_font=dict(color="#cbd5e1"))
    if xaxis_title is not None:
        fig.update_xaxes(title_text=xaxis_title)
    if yaxis_title is not None:
        fig.update_yaxes(title_text=yaxis_title)
    return fig


def reset_filter_state():
    for key in ["flt_period", "flt_dept", "flt_sem", "flt_type", "flt_subj", "flt_year"]:
        if key in st.session_state:
            del st.session_state[key]


def render_sidebar_filters(df):
    st.sidebar.markdown(
        """
        <div class="sidebar-brand">
            <div class="sidebar-eyebrow">UNIVERSITY PLATFORM</div>
            <div class="sidebar-title">Christite</div>
            <div class="sidebar-sub">Community • Collaboration • Faculty</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.sidebar.markdown("<div class='sidebar-section'>Filter Workspace</div>", unsafe_allow_html=True)

    min_d = df["activity_date"].min().date()
    max_d = df["activity_date"].max().date()

    period_choice = st.sidebar.selectbox(
        "Time window",
        ["Full Term", "Last 90 Days", "Last 30 Days", "Custom Range"],
        key="flt_period",
    )

    if period_choice == "Full Term":
        start_d, end_d = min_d, max_d
    elif period_choice == "Last 90 Days":
        start_d, end_d = max(min_d, max_d - timedelta(days=89)), max_d
    elif period_choice == "Last 30 Days":
        start_d, end_d = max(min_d, max_d - timedelta(days=29)), max_d
    else:
        picked = st.sidebar.date_input(
            "Select date range",
            value=(max(min_d, max_d - timedelta(days=89)), max_d),
            min_value=min_d,
            max_value=max_d,
        )
        if isinstance(picked, tuple) and len(picked) == 2:
            start_d, end_d = picked
        elif isinstance(picked, tuple) and len(picked) == 1:
            start_d = end_d = picked[0]
        else:
            start_d = end_d = picked
        if start_d > end_d:
            start_d, end_d = end_d, start_d

    dept_opts = sorted(df["department"].dropna().unique().tolist())
    sem_opts = sorted(df["semester"].dropna().astype(int).unique().tolist())
    type_opts = sorted(df["activity_type"].dropna().unique().tolist())
    subj_opts = sorted(df["subject"].dropna().unique().tolist())
    year_opts = sorted(df["academic_year"].dropna().unique().tolist())

    sel_depts = st.sidebar.multiselect("Department", dept_opts, default=[], placeholder="All departments", key="flt_dept")
    sel_sems = st.sidebar.multiselect(
        "Semester",
        sem_opts,
        default=[],
        format_func=lambda s: f"Semester {s}",
        placeholder="All semesters",
        key="flt_sem",
    )
    sel_types = st.sidebar.multiselect("Activity type", type_opts, default=[], placeholder="All activity types", key="flt_type")
    sel_subjs = st.sidebar.multiselect("Subject", subj_opts, default=[], placeholder="All subjects", key="flt_subj")
    sel_years = st.sidebar.multiselect("Academic year", year_opts, default=[], placeholder="All years", key="flt_year")

    st.sidebar.button("Reset all filters", on_click=reset_filter_state, width="stretch")

    mask = (df["activity_date"].dt.date >= start_d) & (df["activity_date"].dt.date <= end_d)
    if sel_depts:
        mask &= df["department"].isin(sel_depts)
    if sel_sems:
        mask &= df["semester"].isin(sel_sems)
    if sel_types:
        mask &= df["activity_type"].isin(sel_types)
    if sel_subjs:
        mask &= df["subject"].isin(sel_subjs)
    if sel_years:
        mask &= df["academic_year"].isin(sel_years)

    filtered = df.loc[mask].copy()

    st.sidebar.markdown("---")
    st.sidebar.markdown("<div class='sidebar-section'>Dataset Status</div>", unsafe_allow_html=True)
    st.sidebar.markdown(
        f"""
        <div class="sidebar-status">
            <div>Loaded Records: <strong>{len(df):,}</strong></div>
            <div>Students: <strong>{df['student_id'].nunique():,}</strong></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    return filtered, start_d, end_d


def render_overview(f):
    questions = f[f["activity_type"] == "Question"]
    answered = questions[questions["question_status"] == "Answered"]
    response_rate = (len(answered) / len(questions) * 100) if len(questions) else 0.0
    student_att = f.drop_duplicates("student_id")["attendance_pct"].mean()

    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        metric_card("Unique Students", f"{f['student_id'].nunique():,}", "Active in selected period")
    with c2:
        metric_card("Community Activities", f"{len(f):,}", "Posts, questions & resources")
    with c3:
        metric_card("Resource Downloads", f"{int(f['downloads'].sum()):,}", "Total downloads in selection")
    with c4:
        metric_card("Questions Answered", f"{response_rate:.1f}%", f"{len(answered):,} of {len(questions):,} questions")
    with c5:
        metric_card("Avg. Attendance", f"{student_att:.1f}%", "Mean across active students")

    section_header("Campus Activity at a Glance", "Track daily participation momentum and departmental contribution.")

    col_left, col_right = st.columns([1.55, 1])
    with col_left:
        with st.container(border=True):
            daily = (
                f.set_index("activity_date")
                .resample("D")
                .size()
                .reset_index(name="Activities")
            )
            daily["7-Day Avg"] = daily["Activities"].rolling(7, min_periods=1).mean()
            fig = go.Figure()
            fig.add_trace(
                go.Scatter(
                    x=daily["activity_date"],
                    y=daily["Activities"],
                    mode="lines",
                    name="Daily Activities",
                    line=dict(color="#14b8a6", width=1.6),
                    fill="tozeroy",
                    fillcolor="rgba(20, 184, 166, 0.14)",
                )
            )
            fig.add_trace(
                go.Scatter(
                    x=daily["activity_date"],
                    y=daily["7-Day Avg"],
                    mode="lines",
                    name="7-Day Rolling Avg",
                    line=dict(color="#38bdf8", width=2.4),
                )
            )
            style_figure(fig, "Daily Community Activity", height=340, xaxis_title="Date", yaxis_title="Activities")
            st.plotly_chart(fig, width="stretch")

    with col_right:
        with st.container(border=True):
            dept_df = (
                f.groupby("department", as_index=False)
                .agg(Activities=("activity_id", "count"), Students=("student_id", "nunique"))
                .sort_values("Activities", ascending=True)
            )
            fig = px.bar(
                dept_df,
                x="Activities",
                y="department",
                orientation="h",
                color="Activities",
                color_continuous_scale=TEAL_SCALE,
                text="Activities",
                hover_data=["Students"],
            )
            fig.update_traces(texttemplate="%{text:,}", textposition="outside", textfont=dict(color="#e2e8f0"), cliponaxis=False)
            style_figure(fig, "Department Participation", height=340, show_legend=False, xaxis_title="Activities", yaxis_title="")
            fig.update_coloraxes(showscale=False)
            st.plotly_chart(fig, width="stretch")

    col_a, col_b = st.columns(2)
    with col_a:
        with st.container(border=True):
            mix_df = (
                f.groupby("activity_type", as_index=False)
                .size()
                .rename(columns={"size": "Count"})
                .sort_values("Count", ascending=False)
            )
            fig = px.pie(
                mix_df,
                names="activity_type",
                values="Count",
                hole=0.58,
                color_discrete_sequence=PALETTE,
            )
            fig.update_traces(textposition="inside", textinfo="percent+label", textfont=dict(color="#0f172a"))
            style_figure(fig, "Activity Mix", height=330, show_legend=False)
            st.plotly_chart(fig, width="stretch")

    with col_b:
        with st.container(border=True):
            subj_df = (
                f.groupby("subject", as_index=False)
                .agg(Comments=("comments", "sum"), Views=("views", "sum"), Activities=("activity_id", "count"))
                .sort_values("Comments", ascending=False)
                .head(8)
                .sort_values("Comments", ascending=True)
            )
            fig = px.bar(
                subj_df,
                x="Comments",
                y="subject",
                orientation="h",
                color="Comments",
                color_continuous_scale=TEAL_SCALE,
                text="Comments",
                hover_data=["Views", "Activities"],
            )
            fig.update_traces(texttemplate="%{text:,}", textposition="outside", textfont=dict(color="#e2e8f0"), cliponaxis=False)
            style_figure(fig, "Most Discussed Subjects (Top 8)", height=330, show_legend=False, xaxis_title="Total Comments", yaxis_title="")
            fig.update_coloraxes(showscale=False)
            st.plotly_chart(fig, width="stretch")

    section_header("Department Summary", "Comparison of student reach, activity volume, engagement, and resource downloads.")
    with st.container(border=True):
        summary = (
            f.groupby("department", as_index=False)
            .agg(
                Students=("student_id", "nunique"),
                Activities=("activity_id", "count"),
                Views=("views", "sum"),
                Comments=("comments", "sum"),
                Downloads=("downloads", "sum"),
            )
            .sort_values("Activities", ascending=False)
        )
        st.dataframe(
            summary,
            width="stretch",
            hide_index=True,
            column_config={
                "department": st.column_config.TextColumn("Department"),
                "Students": st.column_config.NumberColumn("Unique Students", format="%d"),
                "Activities": st.column_config.NumberColumn("Activities", format="%d"),
                "Views": st.column_config.NumberColumn("Total Views", format="%d"),
                "Comments": st.column_config.NumberColumn("Comments", format="%d"),
                "Downloads": st.column_config.NumberColumn("Downloads", format="%d"),
            },
        )


def render_community(f):
    posts = f[f["activity_type"].isin(["Discussion", "Question", "Announcement", "Study Group"])].copy()
    if posts.empty:
        st.info("No community post records (Discussion, Question, Announcement, or Study Group) match the current filters.")
        return

    posts["total_engagement"] = posts["likes"] + posts["comments"] + posts["shares"]

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        metric_card("Community Posts", f"{len(posts):,}", "Discussions, questions, groups & notices")
    with c2:
        metric_card("Total Views", f"{int(posts['views'].sum()):,}", "Reach across community posts")
    with c3:
        metric_card("Total Comments", f"{int(posts['comments'].sum()):,}", "Conversation replies generated")
    with c4:
        metric_card("Avg. Engagement / Post", f"{posts['total_engagement'].mean():.1f}", "Likes + comments + shares")

    section_header("What Is the Community Discussing?", "Analyze popular post categories, reach vs. discussion depth, and weekly momentum.")

    col_a, col_b = st.columns(2)
    with col_a:
        with st.container(border=True):
            cat_df = (
                posts.groupby("post_category", as_index=False)
                .agg(Posts=("activity_id", "count"), Views=("views", "sum"))
                .sort_values("Posts", ascending=False)
            )
            fig = px.bar(
                cat_df,
                x="post_category",
                y="Posts",
                color="Views",
                color_continuous_scale=TEAL_SCALE,
                text="Posts",
            )
            fig.update_traces(texttemplate="%{text:,}", textposition="outside", textfont=dict(color="#e2e8f0"), cliponaxis=False)
            style_figure(fig, "Posts by Category", height=350, show_legend=False, xaxis_title="Category", yaxis_title="Posts")
            fig.update_xaxes(tickangle=-18)
            st.plotly_chart(fig, width="stretch")

    with col_b:
        with st.container(border=True):
            scatter_df = posts.sample(1200, random_state=42) if len(posts) > 1200 else posts
            fig = px.scatter(
                scatter_df,
                x="views",
                y="comments",
                size="likes",
                size_max=16,
                opacity=0.72,
                color="department",
                color_discrete_sequence=PALETTE,
                hover_data=["post_title", "subject", "post_category"],
            )
            title_suffix = " (1,200-post sample)" if len(posts) > 1200 else ""
            style_figure(fig, f"Content Reach vs. Discussion{title_suffix}", height=350, xaxis_title="Views", yaxis_title="Comments")
            st.plotly_chart(fig, width="stretch")

    with st.container(border=True):
        weekly = (
            posts.set_index("activity_date")
            .resample("W")
            .agg(Posts=("activity_id", "count"), Comments=("comments", "sum"))
            .reset_index()
        )
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        fig.add_trace(
            go.Scatter(
                x=weekly["activity_date"],
                y=weekly["Posts"],
                name="Weekly Posts",
                mode="lines+markers",
                line=dict(color="#2dd4bf", width=2.5),
            ),
            secondary_y=False,
        )
        fig.add_trace(
            go.Scatter(
                x=weekly["activity_date"],
                y=weekly["Comments"],
                name="Weekly Comments",
                mode="lines+markers",
                line=dict(color="#38bdf8", width=2.5, dash="dot"),
            ),
            secondary_y=True,
        )
        style_figure(fig, "Weekly Participation Trend", height=320, xaxis_title="Week")
        fig.update_yaxes(title_text="Posts", secondary_y=False)
        fig.update_yaxes(title_text="Comments", secondary_y=True, showgrid=False)
        st.plotly_chart(fig, width="stretch")

    section_header("Top Community Content", "Highest-reach posts matching the active filters.")
    with st.container(border=True):
        top_posts = (
            posts.sort_values(["views", "comments"], ascending=False)
            [["activity_date", "department", "subject", "post_category", "post_title", "views", "likes", "comments"]]
            .head(15)
        )
        st.dataframe(
            top_posts,
            width="stretch",
            hide_index=True,
            column_config={
                "activity_date": st.column_config.DateColumn("Date", format="DD MMM YYYY"),
                "department": "Department",
                "subject": "Subject",
                "post_category": "Category",
                "post_title": "Post Title",
                "views": st.column_config.NumberColumn("Views", format="%d"),
                "likes": st.column_config.NumberColumn("Likes", format="%d"),
                "comments": st.column_config.NumberColumn("Comments", format="%d"),
            },
        )


def render_resources(f):
    res = f[f["activity_type"] == "Resource"].copy()
    if res.empty:
        st.info("No learning-resource records match the current filters. Adjust the Activity Type filter to include Resource.")
        return

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        metric_card("Resources Shared", f"{len(res):,}", "Study material uploads")
    with c2:
        metric_card("Total Downloads", f"{int(res['downloads'].sum()):,}", "Cumulative resource downloads")
    with c3:
        metric_card("Resource Formats", f"{res['resource_type'].nunique()}", "Distinct file & media formats")
    with c4:
        metric_card("Avg. Downloads", f"{res['downloads'].mean():.1f}", "Downloads per resource upload")

    section_header("Resource Discovery and Usage", "Identify high-demand subjects, shared formats, and weekly download trends.")

    col_a, col_b = st.columns([1.2, 1])
    with col_a:
        with st.container(border=True):
            subj_res = (
                res.groupby("subject", as_index=False)
                .agg(Downloads=("downloads", "sum"), Uploads=("activity_id", "count"))
                .sort_values("Downloads", ascending=True)
            )
            fig = px.bar(
                subj_res,
                x="Downloads",
                y="subject",
                orientation="h",
                color="Downloads",
                color_continuous_scale=TEAL_SCALE,
                text="Downloads",
                hover_data=["Uploads"],
            )
            fig.update_traces(texttemplate="%{text:,}", textposition="outside", textfont=dict(color="#e2e8f0"), cliponaxis=False)
            style_figure(fig, "Downloads by Subject", height=370, show_legend=False, xaxis_title="Downloads", yaxis_title="")
            fig.update_coloraxes(showscale=False)
            st.plotly_chart(fig, width="stretch")

    with col_b:
        with st.container(border=True):
            fmt_df = (
                res.groupby("resource_type", as_index=False)
                .agg(Uploads=("activity_id", "count"), Downloads=("downloads", "sum"))
                .sort_values("Uploads", ascending=False)
            )
            fig = px.pie(
                fmt_df,
                names="resource_type",
                values="Uploads",
                hole=0.56,
                color_discrete_sequence=PALETTE,
                hover_data=["Downloads"],
            )
            fig.update_traces(textposition="inside", textinfo="percent+label", textfont=dict(color="#0f172a"))
            style_figure(fig, "Shared Resource Formats", height=370, show_legend=False)
            st.plotly_chart(fig, width="stretch")

    with st.container(border=True):
        rtrend = (
            res.set_index("activity_date")
            .resample("W")
            .agg(Downloads=("downloads", "sum"))
            .reset_index()
        )
        fig = px.area(rtrend, x="activity_date", y="Downloads")
        fig.update_traces(line_color="#2dd4bf", fillcolor="rgba(45, 212, 191, 0.16)")
        style_figure(fig, "Weekly Resource Downloads", height=300, show_legend=False, xaxis_title="Week", yaxis_title="Downloads")
        st.plotly_chart(fig, width="stretch")

    section_header("Top Shared Resources", "Most downloaded academic materials in the selected filters.")
    with st.container(border=True):
        top_res = (
            res.sort_values("downloads", ascending=False)
            [["activity_date", "department", "semester", "subject", "post_title", "resource_type", "student_name", "downloads"]]
            .head(20)
        )
        st.dataframe(
            top_res,
            width="stretch",
            hide_index=True,
            column_config={
                "activity_date": st.column_config.DateColumn("Date", format="DD MMM YYYY"),
                "department": "Department",
                "semester": st.column_config.NumberColumn("Sem", format="%d"),
                "subject": "Subject",
                "post_title": "Resource Title",
                "resource_type": "Format",
                "student_name": "Shared By",
                "downloads": st.column_config.NumberColumn("Downloads", format="%d"),
            },
        )


def render_faculty(f):
    questions = f[f["activity_type"] == "Question"].copy()
    if questions.empty:
        st.info("No student question records match the current filters. Adjust the Activity Type filter to include Question.")
        return

    answered = questions[questions["question_status"] == "Answered"]
    pending = questions[questions["question_status"].isin(["Pending", "In Progress"])]
    rate = (len(answered) / len(questions) * 100) if len(questions) else 0.0
    avg_resp = f"{answered['response_hours'].mean():.1f} hrs" if answered["response_hours"].notna().any() else "N/A"

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        metric_card("Questions Raised", f"{len(questions):,}", "Student queries in selection")
    with c2:
        metric_card("Answered", f"{len(answered):,}", f"{rate:.1f}% resolution rate")
    with c3:
        metric_card("Awaiting Response", f"{len(pending):,}", "Pending or in progress")
    with c4:
        metric_card("Avg. Response Time", avg_resp, "Answered questions only")

    section_header("Faculty Responsiveness", "Monitor resolution turnaround and question volume across faculty members.")

    col_a, col_b = st.columns([1, 1.35])
    with col_a:
        with st.container(border=True):
            status_df = (
                questions.groupby("question_status", as_index=False)
                .size()
                .rename(columns={"size": "Questions"})
            )
            fig = px.pie(
                status_df,
                names="question_status",
                values="Questions",
                hole=0.56,
                color="question_status",
                color_discrete_map={
                    "Answered": "#2dd4bf",
                    "Pending": "#f59e0b",
                    "In Progress": "#38bdf8",
                },
            )
            fig.update_traces(textposition="inside", textinfo="percent+label", textfont=dict(color="#0f172a"))
            style_figure(fig, "Question Resolution Status", height=360, show_legend=False)
            st.plotly_chart(fig, width="stretch")

    with col_b:
        with st.container(border=True):
            fac_answered = answered[answered["faculty_name"] != "Not Assigned"]
            if fac_answered.empty or not fac_answered["response_hours"].notna().any():
                st.info("No answered faculty response timings are available in the current selection.")
            else:
                by_fac = (
                    fac_answered.groupby("faculty_name", as_index=False)
                    .agg(
                        Avg_Response_Hours=("response_hours", "mean"),
                        Answered=("activity_id", "count"),
                    )
                    .sort_values("Avg_Response_Hours", ascending=False)
                )
                fig = px.bar(
                    by_fac,
                    x="Avg_Response_Hours",
                    y="faculty_name",
                    orientation="h",
                    color="Answered",
                    color_continuous_scale=TEAL_SCALE,
                    text="Avg_Response_Hours",
                    hover_data=["Answered"],
                )
                fig.update_traces(texttemplate="%{text:.1f}h", textposition="outside", textfont=dict(color="#e2e8f0"), cliponaxis=False)
                style_figure(
                    fig,
                    "Average Response Time by Faculty",
                    height=360,
                    show_legend=False,
                    xaxis_title="Avg. Response Time (Hours)",
                    yaxis_title="",
                )
                st.plotly_chart(fig, width="stretch")

    with st.container(border=True):
        qtrend = (
            questions.set_index("activity_date")
            .resample("W")
            .size()
            .reset_index(name="Questions")
        )
        fig = px.line(qtrend, x="activity_date", y="Questions", markers=True)
        fig.update_traces(line_color="#2dd4bf", line_width=2.5, marker=dict(size=6, color="#38bdf8"))
        style_figure(fig, "Weekly Student Questions", height=290, show_legend=False, xaxis_title="Week", yaxis_title="Questions")
        st.plotly_chart(fig, width="stretch")

    section_header("Question & Resolution Log", "Latest 200 student queries and faculty response status.")
    with st.container(border=True):
        q_table = (
            questions.sort_values("activity_date", ascending=False)
            [["activity_date", "student_name", "department", "subject", "post_title", "faculty_name", "question_status", "response_hours"]]
            .head(200)
        )
        st.dataframe(
            q_table,
            width="stretch",
            hide_index=True,
            column_config={
                "activity_date": st.column_config.DateColumn("Date", format="DD MMM YYYY"),
                "student_name": "Student",
                "department": "Department",
                "subject": "Subject",
                "post_title": "Question Title",
                "faculty_name": "Faculty",
                "question_status": "Status",
                "response_hours": st.column_config.NumberColumn("Response (hrs)", format="%.1f"),
            },
        )


def render_academic(f, is_uploaded):
    students_df = f.sort_values("activity_date").drop_duplicates("student_id", keep="last").copy()

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        metric_card("Students Represented", f"{len(students_df):,}", "Unique student profiles")
    with c2:
        metric_card("Average CGPA", f"{students_df['cgpa'].mean():.2f}", "Mean across unique students")
    with c3:
        metric_card("Average Attendance", f"{students_df['attendance_pct'].mean():.1f}%", "Mean across unique students")
    with c4:
        metric_card("Subjects Active", f"{f['subject'].nunique()}", "Distinct subjects in selection")

    section_header("Academic Engagement Patterns", "Explore relationships between semester progression, attendance bands, CGPA, and subject activity.")

    col_a, col_b = st.columns(2)
    with col_a:
        with st.container(border=True):
            sem_df = (
                students_df.dropna(subset=["semester"])
                .groupby("semester", as_index=False)
                .agg(Students=("student_id", "count"), Avg_CGPA=("cgpa", "mean"))
                .sort_values("semester")
            )
            sem_df["Sem_Label"] = sem_df["semester"].astype(int).map(lambda s: f"Sem {s}")
            fig = px.bar(
                sem_df,
                x="Sem_Label",
                y="Avg_CGPA",
                text="Avg_CGPA",
                color="Avg_CGPA",
                color_continuous_scale=TEAL_SCALE,
                hover_data=["Students"],
            )
            fig.update_traces(texttemplate="%{text:.2f}", textposition="outside", textfont=dict(color="#e2e8f0"), cliponaxis=False)
            style_figure(fig, "Average CGPA by Semester", height=350, show_legend=False, xaxis_title="Semester", yaxis_title="Average CGPA")
            fig.update_yaxes(range=[0, max(10.5, float(sem_df["Avg_CGPA"].max()) + 1.0)] if len(sem_df) else [0, 10])
            fig.update_coloraxes(showscale=False)
            st.plotly_chart(fig, width="stretch")

    with col_b:
        with st.container(border=True):
            fig = px.scatter(
                students_df,
                x="attendance_pct",
                y="cgpa",
                color="department",
                opacity=0.78,
                color_discrete_sequence=PALETTE,
                hover_data=["student_name", "student_id", "semester"],
            )
            style_figure(fig, "Attendance vs. CGPA", height=350, xaxis_title="Attendance (%)", yaxis_title="CGPA")
            st.plotly_chart(fig, width="stretch")

    col_c, col_d = st.columns(2)
    with col_c:
        with st.container(border=True):
            perf = students_df.dropna(subset=["attendance_pct"]).copy()
            perf["attendance_band"] = pd.cut(
                perf["attendance_pct"],
                bins=[0, 60, 75, 85, 100],
                labels=["Below 60%", "60–75%", "75–85%", "Above 85%"],
                include_lowest=True,
            )
            band_df = (
                perf.groupby("attendance_band", observed=False, as_index=False)
                .agg(Students=("student_id", "count"), Avg_CGPA=("cgpa", "mean"))
            )
            fig = px.bar(
                band_df,
                x="attendance_band",
                y="Students",
                color="Avg_CGPA",
                color_continuous_scale=TEAL_SCALE,
                text="Students",
                hover_data={"Avg_CGPA": ":.2f"},
            )
            fig.update_traces(texttemplate="%{text:,}", textposition="outside", textfont=dict(color="#e2e8f0"), cliponaxis=False)
            style_figure(fig, "Students by Attendance Band", height=330, show_legend=False, xaxis_title="Attendance Band", yaxis_title="Students")
            st.plotly_chart(fig, width="stretch")

    with col_d:
        with st.container(border=True):
            subj_df = (
                f.groupby("subject", as_index=False)
                .agg(
                    Activities=("activity_id", "count"),
                    Avg_Attendance=("attendance_pct", "mean"),
                    Students=("student_id", "nunique"),
                )
            )
            fig = px.scatter(
                subj_df,
                x="Activities",
                y="Avg_Attendance",
                size="Activities",
                size_max=28,
                color="Avg_Attendance",
                color_continuous_scale=TEAL_SCALE,
                hover_name="subject",
                hover_data=["Students"],
            )
            style_figure(
                fig,
                "Subject Activity vs. Attendance",
                height=330,
                show_legend=False,
                xaxis_title="Total Activities",
                yaxis_title="Average Attendance (%)",
            )
            fig.update_coloraxes(showscale=False)
            st.plotly_chart(fig, width="stretch")

    if is_uploaded:
        st.markdown(
            "<div class='footnote'>Student-level averages above deduplicate by <code>student_id</code> so highly active posters are not double-counted.</div>",
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            "<div class='footnote'>Student-level academic indicators are mapped per student ID and deduplicated across activity records.</div>",
            unsafe_allow_html=True,
        )


def main():
    inject_styles()

    active_file = st.session_state.get("csv_uploader")
    df, source_label, is_uploaded = load_active_dataset(active_file)

    filtered_df, start_d, end_d = render_sidebar_filters(df)

    # Top University Banner
    st.markdown(
        f"""
        <div class="hero-banner">
            <div>
                <div class="hero-eyebrow">UNIVERSITY ANALYTICS PLATFORM</div>
                <h1>Christite</h1>
                <p>Christite Smart University Community, Academic Collaboration &amp; Faculty Interaction Platform</p>
            </div>
            <div class="hero-pills">
                <span class="hero-pill">{source_label}</span>
                <span class="hero-pill">{len(filtered_df):,} / {len(df):,} records</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Horizontal Navigation + Visible CSV Upload Action
    nav_col, upload_col = st.columns([5.3, 1.3], vertical_alignment="center")
    with nav_col:
        page = st.radio(
            "Navigation",
            NAV_PAGES,
            horizontal=True,
            label_visibility="collapsed",
            key="active_nav_tab",
        )
    with upload_col:
        with st.popover("Upload CSV", width="stretch"):
            st.markdown("**Load Custom Dataset**")
            st.caption("Upload a CSV with the 23 Christite schema columns to update all KPIs and charts.")
            st.file_uploader(
                "Choose CSV file",
                type=["csv"],
                key="csv_uploader",
                label_visibility="collapsed",
            )
            sample_bytes = df.head(50).to_csv(index=False).encode("utf-8")
            st.download_button(
                "Download Sample CSV Schema",
                data=sample_bytes,
                file_name="christite_sample_schema.csv",
                mime="text/csv",
                width="stretch",
            )

    st.markdown(
        f"""
        <div class="context-strip">
            <span><strong>{page}</strong> — {PAGE_DESCRIPTIONS[page]}</span>
            <span>Period: <strong>{start_d:%d %b %Y}</strong> to <strong>{end_d:%d %b %Y}</strong></span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if filtered_df.empty:
        st.info("No records match the selected filters. Try widening the time window or clearing one of the sidebar filters.")
    else:
        if page == "Overview":
            render_overview(filtered_df)
        elif page == "Community Insights":
            render_community(filtered_df)
        elif page == "Resource Hub":
            render_resources(filtered_df)
        elif page == "Faculty Interaction":
            render_faculty(filtered_df)
        elif page == "Academic Insights":
            render_academic(filtered_df, is_uploaded)

        st.markdown("---")
        exp_left, exp_right = st.columns([3.5, 1.2], vertical_alignment="center")
        with exp_left:
            st.markdown(
                f"**Export Filtered Records** — Download all **{len(filtered_df):,}** matching activity records as CSV."
            )
        with exp_right:
            csv_bytes = filtered_df.to_csv(index=False).encode("utf-8")
            st.download_button(
                "Download Filtered CSV",
                data=csv_bytes,
                file_name="christite_filtered_data.csv",
                mime="text/csv",
                width="stretch",
            )

    st.markdown(
        "<div class='footnote'>Christite — Smart University Community, Academic Collaboration &amp; Faculty Interaction Platform</div>",
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
