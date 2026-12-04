from datetime import timedelta
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, Normalize
import numpy as np
import pandas as pd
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

BG_CARD = "#111827"
BG_PAGE = "#0b1120"
BORDER = "#1e293b"
SPINE = "#334155"
TEXT_MAIN = "#f1f5f9"
TEXT_MUTED = "#94a3b8"
TEAL = "#2dd4bf"
SKY = "#38bdf8"
AMBER = "#f59e0b"
PALETTE = [TEAL, SKY, AMBER, "#818cf8", "#34d399", TEXT_MUTED]
TEAL_SCALE = ["#115e59", "#0d9488", "#14b8a6", TEAL, "#5eead4"]
TEAL_CMAP = LinearSegmentedColormap.from_list("christite_teal", TEAL_SCALE)


def inject_styles():
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');

        html, body, [class*="css"] { font-family: 'DM Sans', -apple-system, BlinkMacSystemFont, sans-serif; color: #f1f5f9; }
        .stApp { background-color: #0b1120; }
        .block-container { padding-top: 1.25rem; padding-bottom: 2.5rem; max-width: 1460px; }

        [data-testid="stSidebar"] { background: linear-gradient(180deg, #090f1d 0%, #0f172a 100%); border-right: 1px solid #1e293b; }
        [data-testid="stSidebar"] label, [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] span, [data-testid="stSidebar"] div { color: #e2e8f0; }
        [data-testid="stSidebar"] .stMultiSelect [data-baseweb="select"] > div,
        [data-testid="stSidebar"] .stSelectbox [data-baseweb="select"] > div,
        [data-testid="stSidebar"] .stDateInput input { background-color: #1e293b; border-color: #334155; color: #f8fafc; }
        [data-testid="stSidebar"] [data-baseweb="tag"] { background-color: #0f766e; color: #ffffff; }
        [data-testid="stSidebar"] button[kind="secondary"] { background-color: #1e293b; border: 1px solid #334155; color: #f1f5f9; }
        [data-testid="stSidebar"] button[kind="secondary"]:hover { background-color: #0f766e; border-color: #14b8a6; color: #ffffff; }

        .sidebar-brand { padding: 0.4rem 0.2rem 1rem 0.2rem; border-bottom: 1px solid #1e293b; margin-bottom: 1rem; }
        .sidebar-eyebrow { font-size: 0.68rem; letter-spacing: 0.16em; text-transform: uppercase; color: #2dd4bf !important; font-weight: 700; }
        .sidebar-title { font-family: 'Plus Jakarta Sans', sans-serif; font-size: 1.35rem; font-weight: 800; line-height: 1.25; margin-top: 0.2rem; color: #ffffff !important; }
        .sidebar-sub { font-size: 0.76rem; color: #94a3b8 !important; margin-top: 0.25rem; }
        .sidebar-section { font-size: 0.7rem; font-weight: 700; letter-spacing: 0.12em; text-transform: uppercase; color: #38bdf8 !important; margin: 0.6rem 0 0.45rem 0; }
        .sidebar-status { background-color: #111827; border: 1px solid #1e293b; border-radius: 10px; padding: 0.75rem 0.9rem; font-size: 0.84rem; line-height: 1.65; color: #cbd5e1 !important; }
        .sidebar-status strong { color: #2dd4bf !important; }

        .hero-banner {
            background: linear-gradient(125deg, #0f172a 0%, #132a46 52%, #0f4c5c 100%);
            border: 1px solid rgba(45, 212, 191, 0.22); border-radius: 16px;
            padding: 1.45rem 1.85rem; color: #f8fafc;
            box-shadow: 0 12px 32px rgba(0, 0, 0, 0.35); margin-bottom: 0.9rem;
            display: flex; justify-content: space-between; align-items: center; gap: 1.5rem; flex-wrap: wrap;
        }
        .hero-eyebrow { text-transform: uppercase; letter-spacing: 0.15em; font-size: 0.68rem; font-weight: 700; color: #5eead4; margin-bottom: 0.35rem; }
        .hero-banner h1 { font-family: 'Plus Jakarta Sans', sans-serif; font-size: 1.85rem; font-weight: 800; margin: 0 0 0.3rem 0; color: #ffffff; letter-spacing: -0.02em; }
        .hero-banner p { margin: 0; font-size: 0.92rem; color: #cbd5e1; max-width: 780px; }
        .hero-pills { display: flex; gap: 0.55rem; flex-wrap: wrap; align-items: center; }
        .hero-pill { background: rgba(15, 23, 42, 0.55); border: 1px solid rgba(45, 212, 191, 0.32); border-radius: 999px; padding: 0.38rem 0.85rem; font-size: 0.76rem; font-weight: 600; color: #e2e8f0; white-space: nowrap; }

        div[data-testid="stRadio"] > div[role="radiogroup"] {
            display: flex; flex-direction: row; flex-wrap: wrap; gap: 0.45rem;
            background: #111827; padding: 0.35rem; border-radius: 12px;
            border: 1px solid #1e293b; box-shadow: 0 2px 10px rgba(0, 0, 0, 0.25);
        }
        div[data-testid="stRadio"] > div[role="radiogroup"] label { margin: 0; padding: 0.48rem 0.95rem; border-radius: 8px; cursor: pointer; transition: all 0.16s ease; border: 1px solid transparent; }
        div[data-testid="stRadio"] > div[role="radiogroup"] label > div:first-child { display: none; }
        div[data-testid="stRadio"] > div[role="radiogroup"] label p { font-size: 0.86rem; font-weight: 600; color: #94a3b8; margin: 0; }
        div[data-testid="stRadio"] > div[role="radiogroup"] label:hover { background-color: #1e293b; }
        div[data-testid="stRadio"] > div[role="radiogroup"] label:hover p { color: #f1f5f9; }
        div[data-testid="stRadio"] > div[role="radiogroup"] label:has(input:checked) { background-color: #0f766e; box-shadow: 0 2px 10px rgba(20, 184, 166, 0.28); }
        div[data-testid="stRadio"] > div[role="radiogroup"] label:has(input:checked) p { color: #ffffff; font-weight: 700; }

        div[data-testid="stPopover"] > button { height: 46px; border-radius: 12px; border: 1px solid #334155; background-color: #111827; color: #f1f5f9; font-weight: 600; box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2); }
        div[data-testid="stPopover"] > button:hover, div[data-testid="stDownloadButton"] > button:hover { border-color: #14b8a6; color: #2dd4bf; background-color: #0f292e; }
        div[data-testid="stDownloadButton"] > button { border-radius: 10px; border: 1px solid #334155; background-color: #111827; color: #f1f5f9; font-weight: 600; }

        .context-strip { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 0.5rem; padding: 0.6rem 0.2rem 0.95rem 0.2rem; font-size: 0.83rem; color: #94a3b8; }
        .context-strip strong { color: #e2e8f0; }

        .kpi-card { background: #111827; border: 1px solid #1e293b; border-top: 3px solid #14b8a6; border-radius: 13px; padding: 1rem 1.15rem; min-height: 112px; box-shadow: 0 4px 16px rgba(0, 0, 0, 0.24); }
        .kpi-label { font-size: 0.72rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.07em; color: #94a3b8; margin-bottom: 0.45rem; }
        .kpi-value { font-family: 'Plus Jakarta Sans', sans-serif; font-size: 1.7rem; font-weight: 800; color: #f8fafc; line-height: 1.15; }
        .kpi-note { font-size: 0.76rem; color: #94a3b8; margin-top: 0.38rem; }

        .section-head { margin: 1.35rem 0 0.65rem 0; }
        .section-head h3 { font-family: 'Plus Jakarta Sans', sans-serif; font-size: 1.15rem; font-weight: 700; color: #f1f5f9; margin: 0 0 0.15rem 0; }
        .section-head p { font-size: 0.82rem; color: #94a3b8; margin: 0; }

        div[data-testid="stVerticalBlockBorderWrapper"] { background-color: #111827; border: 1px solid #1e293b; border-radius: 14px; box-shadow: 0 4px 18px rgba(0, 0, 0, 0.24); }
        div[data-testid="stDataFrame"] { border-radius: 10px; overflow: hidden; }
        hr { border-color: #1e293b; }
        .footnote { font-size: 0.77rem; color: #94a3b8; margin-top: 0.5rem; }
        </style>
        """,
        unsafe_allow_html=True,
    )


def prepare_dataframe(raw_df):
    df = raw_df.copy()
    df.columns = [str(c).strip() for c in df.columns]
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        return None, missing

    df["activity_date"] = pd.to_datetime(df["activity_date"], errors="coerce")
    for col in ["semester", "views", "likes", "comments", "shares", "downloads", "response_hours", "attendance_pct", "cgpa"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=["activity_date"]).copy()
    for col in ["views", "likes", "comments", "shares", "downloads"]:
        df[col] = df[col].fillna(0).clip(lower=0)

    for col in ["department", "subject", "activity_type", "post_category", "resource_type", "faculty_name", "question_status", "academic_year"]:
        df[col] = df[col].fillna("Unknown").astype(str).str.strip()

    return df, []


@st.cache_data(show_spinner=False)
def load_default_dataset(path_str):
    df, missing = prepare_dataframe(pd.read_csv(path_str))
    if missing:
        raise ValueError(f"Default dataset missing required columns: {', '.join(missing)}")
    return df


def load_active_dataset(uploaded_file):
    if uploaded_file is not None:
        try:
            df, missing = prepare_dataframe(pd.read_csv(uploaded_file))
            if missing:
                st.error(f"Uploaded CSV is missing required columns: {', '.join(missing)}. Showing the default university dataset instead.")
            elif df.empty:
                st.error("Uploaded CSV has no valid rows after date parsing. Showing the default university dataset instead.")
            else:
                return df, f"Uploaded CSV ({uploaded_file.name})", True
        except Exception as exc:
            st.error(f"Could not read uploaded CSV ({exc}). Showing the default dataset instead.")

    if not DATA_PATH.exists():
        st.error(f"Default dataset not found at `{DATA_PATH}`.")
        st.stop()

    return load_default_dataset(str(DATA_PATH)), "Default Dataset", False


def metric_card(label, value, note):
    st.markdown(
        f"<div class='kpi-card'><div class='kpi-label'>{label}</div><div class='kpi-value'>{value}</div><div class='kpi-note'>{note}</div></div>",
        unsafe_allow_html=True,
    )


def section_header(title, subtitle):
    st.markdown(f"<div class='section-head'><h3>{title}</h3><p>{subtitle}</p></div>", unsafe_allow_html=True)


def make_fig(title, figsize=(6.8, 3.9), xlabel="", ylabel="", grid_axis="y"):
    fig, ax = plt.subplots(figsize=figsize, dpi=140)
    fig.patch.set_facecolor(BG_CARD)
    ax.set_facecolor(BG_CARD)
    ax.set_title(title, loc="left", fontsize=11.5, fontweight="bold", color=TEXT_MAIN, pad=12)
    if xlabel:
        ax.set_xlabel(xlabel, fontsize=9.5, color="#cbd5e1", labelpad=6)
    if ylabel:
        ax.set_ylabel(ylabel, fontsize=9.5, color="#cbd5e1", labelpad=6)
    ax.tick_params(colors=TEXT_MUTED, labelsize=8.8)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("bottom", "left"):
        ax.spines[side].set_color(SPINE)
    if grid_axis:
        ax.grid(axis=grid_axis, color=BORDER, linestyle="--", linewidth=0.7, alpha=0.9)
        ax.set_axisbelow(True)
    return fig, ax


def render_fig(fig):
    fig.tight_layout(pad=1.2)
    st.pyplot(fig, width="stretch")
    plt.close(fig)


def scale_colors(values):
    vals = np.asarray(values, dtype=float)
    vmin, vmax = np.nanmin(vals), np.nanmax(vals)
    norm = Normalize(vmin=vmin - 1e-6 if vmin == vmax else vmin, vmax=vmax)
    return [TEAL_CMAP(norm(v)) for v in vals]


def format_date_axis(ax):
    locator = mdates.AutoDateLocator(minticks=4, maxticks=7)
    ax.xaxis.set_major_locator(locator)
    ax.xaxis.set_major_formatter(mdates.ConciseDateFormatter(locator))


def plot_barh(df, x_col, y_col, title, color_col=None, fmt="{:,.0f}", xlabel="", figsize=(6.6, 4.0)):
    fig, ax = make_fig(title, figsize=figsize, xlabel=xlabel, grid_axis="x")
    colors = scale_colors(df[color_col or x_col].values)
    bars = ax.barh(df[y_col].astype(str), df[x_col].values, color=colors, height=0.62)
    max_val = float(df[x_col].max()) if len(df) else 1.0
    ax.set_xlim(0, max_val * 1.18 if max_val > 0 else 1)
    for bar, val in zip(bars, df[x_col].values):
        ax.text(val + max_val * 0.02, bar.get_y() + bar.get_height() / 2, fmt.format(val), va="center", ha="left", fontsize=8.5, color="#e2e8f0")
    render_fig(fig)


def plot_bar(df, x_col, y_col, title, color_col=None, fmt="{:,.0f}", rotate_x=0, ylim=None, xlabel="", ylabel="", figsize=(6.6, 4.0)):
    fig, ax = make_fig(title, figsize=figsize, xlabel=xlabel, ylabel=ylabel, grid_axis="y")
    colors = scale_colors(df[color_col or y_col].values)
    x_labels = df[x_col].astype(str).tolist()
    bars = ax.bar(x_labels, df[y_col].values, color=colors, width=0.58)
    max_val = float(df[y_col].max()) if len(df) else 1.0
    ax.set_ylim(*(ylim if ylim else (0, max_val * 1.16 if max_val > 0 else 1)))
    top_pad = (ax.get_ylim()[1] - ax.get_ylim()[0]) * 0.02
    for bar, val in zip(bars, df[y_col].values):
        ax.text(bar.get_x() + bar.get_width() / 2, val + top_pad, fmt.format(val), ha="center", va="bottom", fontsize=8.5, color="#e2e8f0")
    if rotate_x:
        ax.tick_params(axis="x", rotation=rotate_x)
        for lbl in ax.get_xticklabels():
            lbl.set_ha("right")
    render_fig(fig)


def plot_donut(labels, values, title, colors=None, figsize=(6.4, 3.9)):
    fig, ax = make_fig(title, figsize=figsize, grid_axis=None)
    wedge_colors = colors or PALETTE[: len(labels)]
    wedges, _, autotexts = ax.pie(
        values,
        colors=wedge_colors,
        startangle=90,
        counterclock=False,
        autopct=lambda pct: f"{pct:.1f}%" if pct >= 4.0 else "",
        pctdistance=0.72,
        wedgeprops=dict(width=0.42, edgecolor=BG_CARD, linewidth=2),
    )
    for txt in autotexts:
        txt.set_color("#0b1120")
        txt.set_fontsize(8.5)
        txt.set_fontweight("bold")
    ax.legend(
        wedges,
        [f"{lbl} ({val:,})" for lbl, val in zip(labels, values)],
        loc="center left",
        bbox_to_anchor=(0.92, 0.5),
        frameon=False,
        fontsize=8.5,
        labelcolor="#cbd5e1",
    )
    ax.set_aspect("equal")
    render_fig(fig)


def reset_filter_state():
    for key in ["flt_period", "flt_dept", "flt_sem", "flt_type", "flt_subj", "flt_year"]:
        st.session_state.pop(key, None)


def render_sidebar_filters(df):
    st.sidebar.markdown(
        "<div class='sidebar-brand'><div class='sidebar-eyebrow'>UNIVERSITY PLATFORM</div><div class='sidebar-title'>Christite</div><div class='sidebar-sub'>Community • Collaboration • Faculty</div></div>",
        unsafe_allow_html=True,
    )
    st.sidebar.markdown("<div class='sidebar-section'>Filter Workspace</div>", unsafe_allow_html=True)

    min_d, max_d = df["activity_date"].min().date(), df["activity_date"].max().date()
    period = st.sidebar.selectbox("Time window", ["Full Term", "Last 90 Days", "Last 30 Days", "Custom Range"], key="flt_period")

    if period == "Full Term":
        start_d, end_d = min_d, max_d
    elif period == "Last 90 Days":
        start_d, end_d = max(min_d, max_d - timedelta(days=89)), max_d
    elif period == "Last 30 Days":
        start_d, end_d = max(min_d, max_d - timedelta(days=29)), max_d
    else:
        picked = st.sidebar.date_input("Select date range", value=(max(min_d, max_d - timedelta(days=89)), max_d), min_value=min_d, max_value=max_d)
        start_d, end_d = picked if isinstance(picked, tuple) and len(picked) == 2 else ((picked[0], picked[0]) if isinstance(picked, tuple) else (picked, picked))
        if start_d > end_d:
            start_d, end_d = end_d, start_d

    opts = lambda col: sorted(df[col].dropna().unique().tolist())
    sel_depts = st.sidebar.multiselect("Department", opts("department"), default=[], placeholder="All departments", key="flt_dept")
    sel_sems = st.sidebar.multiselect("Semester", sorted(df["semester"].dropna().astype(int).unique().tolist()), default=[], format_func=lambda s: f"Semester {s}", placeholder="All semesters", key="flt_sem")
    sel_types = st.sidebar.multiselect("Activity type", opts("activity_type"), default=[], placeholder="All activity types", key="flt_type")
    sel_subjs = st.sidebar.multiselect("Subject", opts("subject"), default=[], placeholder="All subjects", key="flt_subj")
    sel_years = st.sidebar.multiselect("Academic year", opts("academic_year"), default=[], placeholder="All years", key="flt_year")

    st.sidebar.button("Reset all filters", on_click=reset_filter_state, width="stretch")

    mask = (df["activity_date"].dt.date >= start_d) & (df["activity_date"].dt.date <= end_d)
    for sel, col in [(sel_depts, "department"), (sel_sems, "semester"), (sel_types, "activity_type"), (sel_subjs, "subject"), (sel_years, "academic_year")]:
        if sel:
            mask &= df[col].isin(sel)

    st.sidebar.markdown("---")
    st.sidebar.markdown("<div class='sidebar-section'>Dataset Status</div>", unsafe_allow_html=True)
    st.sidebar.markdown(
        f"<div class='sidebar-status'><div>Loaded Records: <strong>{len(df):,}</strong></div><div>Students: <strong>{df['student_id'].nunique():,}</strong></div></div>",
        unsafe_allow_html=True,
    )
    return df.loc[mask].copy(), start_d, end_d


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
            daily = f.set_index("activity_date").resample("D").size().reset_index(name="Activities")
            daily["7-Day Avg"] = daily["Activities"].rolling(7, min_periods=1).mean()
            fig, ax = make_fig("Daily Community Activity", figsize=(8.2, 3.8), xlabel="Date", ylabel="Activities")
            ax.plot(daily["activity_date"], daily["Activities"], color="#14b8a6", linewidth=1.4, label="Daily Activities")
            ax.fill_between(daily["activity_date"], daily["Activities"], color="#14b8a6", alpha=0.16)
            ax.plot(daily["activity_date"], daily["7-Day Avg"], color=SKY, linewidth=2.2, label="7-Day Rolling Avg")
            format_date_axis(ax)
            ax.legend(frameon=False, loc="upper left", ncol=2, fontsize=8.5, labelcolor="#cbd5e1")
            render_fig(fig)

    with col_right:
        with st.container(border=True):
            dept_df = f.groupby("department", as_index=False).agg(Activities=("activity_id", "count")).sort_values("Activities", ascending=True)
            plot_barh(dept_df, "Activities", "department", "Department Participation", xlabel="Activities", figsize=(5.8, 3.8))

    col_a, col_b = st.columns(2)
    with col_a:
        with st.container(border=True):
            mix_df = f.groupby("activity_type", as_index=False).size().rename(columns={"size": "Count"}).sort_values("Count", ascending=False)
            plot_donut(mix_df["activity_type"].tolist(), mix_df["Count"].tolist(), "Activity Mix")

    with col_b:
        with st.container(border=True):
            subj_df = (
                f.groupby("subject", as_index=False)
                .agg(Comments=("comments", "sum"))
                .sort_values("Comments", ascending=False)
                .head(8)
                .sort_values("Comments", ascending=True)
            )
            plot_barh(subj_df, "Comments", "subject", "Most Discussed Subjects (Top 8)", xlabel="Total Comments")

    section_header("Department Summary", "Comparison of student reach, activity volume, engagement, and resource downloads.")
    with st.container(border=True):
        summary = (
            f.groupby("department", as_index=False)
            .agg(Students=("student_id", "nunique"), Activities=("activity_id", "count"), Views=("views", "sum"), Comments=("comments", "sum"), Downloads=("downloads", "sum"))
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
            cat_df = posts.groupby("post_category", as_index=False).agg(Posts=("activity_id", "count"), Views=("views", "sum")).sort_values("Posts", ascending=False)
            plot_bar(cat_df, "post_category", "Posts", "Posts by Category", color_col="Views", rotate_x=20, xlabel="Category", ylabel="Posts")

    with col_b:
        with st.container(border=True):
            scatter_df = posts.sample(1200, random_state=42) if len(posts) > 1200 else posts
            suffix = " (1,200-post sample)" if len(posts) > 1200 else ""
            fig, ax = make_fig(f"Content Reach vs. Discussion{suffix}", figsize=(6.6, 4.0), xlabel="Views", ylabel="Comments", grid_axis="both")
            max_likes = max(float(scatter_df["likes"].max()), 1.0)
            for idx, (dept, grp) in enumerate(scatter_df.groupby("department")):
                sizes = 18 + (grp["likes"].values / max_likes) * 140
                ax.scatter(grp["views"], grp["comments"], s=sizes, alpha=0.65, color=PALETTE[idx % len(PALETTE)], edgecolors="none", label=dept)
            ax.legend(frameon=False, loc="upper left", ncol=3, fontsize=7.8, markerscale=0.7, labelcolor="#cbd5e1")
            render_fig(fig)

    with st.container(border=True):
        weekly = posts.set_index("activity_date").resample("W").agg(Posts=("activity_id", "count"), Comments=("comments", "sum")).reset_index()
        fig, ax1 = make_fig("Weekly Participation Trend", figsize=(12.2, 3.4), xlabel="Week", ylabel="Posts")
        ax2 = ax1.twinx()
        ax2.spines["top"].set_visible(False)
        ax2.spines["left"].set_visible(False)
        ax2.spines["right"].set_color(SPINE)
        ax2.set_ylabel("Comments", fontsize=9.5, color="#cbd5e1", labelpad=6)
        ax2.tick_params(colors=TEXT_MUTED, labelsize=8.8)

        l1 = ax1.plot(weekly["activity_date"], weekly["Posts"], color=TEAL, linewidth=2.2, marker="o", markersize=4.5, label="Weekly Posts")
        l2 = ax2.plot(weekly["activity_date"], weekly["Comments"], color=SKY, linewidth=2.2, linestyle=":", marker="s", markersize=4.2, label="Weekly Comments")
        format_date_axis(ax1)
        lines = l1 + l2
        ax1.legend(lines, [l.get_label() for l in lines], frameon=False, loc="upper left", ncol=2, fontsize=8.8, labelcolor="#cbd5e1")
        render_fig(fig)

    section_header("Top Community Content", "Highest-reach posts matching the active filters.")
    with st.container(border=True):
        top_posts = posts.sort_values(["views", "comments"], ascending=False)[["activity_date", "department", "subject", "post_category", "post_title", "views", "likes", "comments"]].head(15)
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
            subj_res = res.groupby("subject", as_index=False).agg(Downloads=("downloads", "sum")).sort_values("Downloads", ascending=True)
            plot_barh(subj_res, "Downloads", "subject", "Downloads by Subject", xlabel="Downloads", figsize=(7.0, 4.4))

    with col_b:
        with st.container(border=True):
            fmt_df = res.groupby("resource_type", as_index=False).agg(Uploads=("activity_id", "count")).sort_values("Uploads", ascending=False)
            plot_donut(fmt_df["resource_type"].tolist(), fmt_df["Uploads"].tolist(), "Shared Resource Formats", figsize=(6.0, 4.4))

    with st.container(border=True):
        rtrend = res.set_index("activity_date").resample("W").agg(Downloads=("downloads", "sum")).reset_index()
        fig, ax = make_fig("Weekly Resource Downloads", figsize=(12.2, 3.2), xlabel="Week", ylabel="Downloads")
        ax.plot(rtrend["activity_date"], rtrend["Downloads"], color=TEAL, linewidth=2.2)
        ax.fill_between(rtrend["activity_date"], rtrend["Downloads"], color=TEAL, alpha=0.18)
        format_date_axis(ax)
        render_fig(fig)

    section_header("Top Shared Resources", "Most downloaded academic materials in the selected filters.")
    with st.container(border=True):
        top_res = res.sort_values("downloads", ascending=False)[["activity_date", "department", "semester", "subject", "post_title", "resource_type", "student_name", "downloads"]].head(20)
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
            status_df = questions.groupby("question_status", as_index=False).size().rename(columns={"size": "Questions"})
            status_colors = {"Answered": TEAL, "Pending": AMBER, "In Progress": SKY}
            colors = [status_colors.get(s, TEXT_MUTED) for s in status_df["question_status"]]
            plot_donut(status_df["question_status"].tolist(), status_df["Questions"].tolist(), "Question Resolution Status", colors=colors, figsize=(5.6, 4.1))

    with col_b:
        with st.container(border=True):
            fac_answered = answered[answered["faculty_name"] != "Not Assigned"]
            if fac_answered.empty or not fac_answered["response_hours"].notna().any():
                st.info("No answered faculty response timings are available in the current selection.")
            else:
                by_fac = (
                    fac_answered.groupby("faculty_name", as_index=False)
                    .agg(Avg_Response_Hours=("response_hours", "mean"), Answered=("activity_id", "count"))
                    .sort_values("Avg_Response_Hours", ascending=False)
                )
                plot_barh(by_fac, "Avg_Response_Hours", "faculty_name", "Average Response Time by Faculty", color_col="Answered", fmt="{:.1f}h", xlabel="Avg. Response Time (Hours)", figsize=(7.4, 4.1))

    with st.container(border=True):
        qtrend = questions.set_index("activity_date").resample("W").size().reset_index(name="Questions")
        fig, ax = make_fig("Weekly Student Questions", figsize=(12.2, 3.1), xlabel="Week", ylabel="Questions")
        ax.plot(qtrend["activity_date"], qtrend["Questions"], color=TEAL, linewidth=2.3, marker="o", markersize=5, markerfacecolor=SKY, markeredgecolor=SKY)
        format_date_axis(ax)
        render_fig(fig)

    section_header("Question & Resolution Log", "Latest 200 student queries and faculty response status.")
    with st.container(border=True):
        q_table = questions.sort_values("activity_date", ascending=False)[["activity_date", "student_name", "department", "subject", "post_title", "faculty_name", "question_status", "response_hours"]].head(200)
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
            sem_df = students_df.dropna(subset=["semester"]).groupby("semester", as_index=False).agg(Avg_CGPA=("cgpa", "mean")).sort_values("semester")
            sem_df["Sem_Label"] = sem_df["semester"].astype(int).map(lambda s: f"Sem {s}")
            ymax = max(10.5, float(sem_df["Avg_CGPA"].max()) + 1.0) if len(sem_df) else 10.0
            plot_bar(sem_df, "Sem_Label", "Avg_CGPA", "Average CGPA by Semester", fmt="{:.2f}", ylim=(0, ymax), xlabel="Semester", ylabel="Average CGPA")

    with col_b:
        with st.container(border=True):
            fig, ax = make_fig("Attendance vs. CGPA", figsize=(6.6, 4.0), xlabel="Attendance (%)", ylabel="CGPA", grid_axis="both")
            for idx, (dept, grp) in enumerate(students_df.groupby("department")):
                ax.scatter(grp["attendance_pct"], grp["cgpa"], s=24, alpha=0.72, color=PALETTE[idx % len(PALETTE)], edgecolors="none", label=dept)
            ax.legend(frameon=False, loc="upper left", ncol=3, fontsize=7.8, labelcolor="#cbd5e1")
            render_fig(fig)

    col_c, col_d = st.columns(2)
    with col_c:
        with st.container(border=True):
            perf = students_df.dropna(subset=["attendance_pct"]).copy()
            perf["attendance_band"] = pd.cut(perf["attendance_pct"], bins=[0, 60, 75, 85, 100], labels=["Below 60%", "60–75%", "75–85%", "Above 85%"], include_lowest=True)
            band_df = perf.groupby("attendance_band", observed=False, as_index=False).agg(Students=("student_id", "count"), Avg_CGPA=("cgpa", "mean"))
            plot_bar(band_df, "attendance_band", "Students", "Students by Attendance Band", color_col="Avg_CGPA", xlabel="Attendance Band", ylabel="Students", figsize=(6.6, 3.8))

    with col_d:
        with st.container(border=True):
            subj_df = f.groupby("subject", as_index=False).agg(Activities=("activity_id", "count"), Avg_Attendance=("attendance_pct", "mean"))
            fig, ax = make_fig("Subject Activity vs. Attendance", figsize=(6.6, 3.8), xlabel="Total Activities", ylabel="Average Attendance (%)", grid_axis="both")
            max_act = max(float(subj_df["Activities"].max()), 1.0)
            sizes = 80 + (subj_df["Activities"].values / max_act) * 420
            ax.scatter(subj_df["Activities"], subj_df["Avg_Attendance"], s=sizes, c=scale_colors(subj_df["Avg_Attendance"].values), alpha=0.85, edgecolors=BG_PAGE, linewidth=1.0)
            for _, row in subj_df.iterrows():
                ax.annotate(row["subject"], (row["Activities"], row["Avg_Attendance"]), xytext=(0, 7), textcoords="offset points", ha="center", fontsize=7.3, color="#cbd5e1")
            render_fig(fig)

    note = (
        "Student-level averages above deduplicate by <code>student_id</code> so highly active posters are not double-counted."
        if is_uploaded
        else "Student-level academic indicators are mapped per student ID and deduplicated across activity records."
    )
    st.markdown(f"<div class='footnote'>{note}</div>", unsafe_allow_html=True)


def main():
    inject_styles()
    df, source_label, is_uploaded = load_active_dataset(st.session_state.get("csv_uploader"))
    filtered_df, start_d, end_d = render_sidebar_filters(df)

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

    nav_col, upload_col = st.columns([5.3, 1.3], vertical_alignment="center")
    with nav_col:
        page = st.radio("Navigation", NAV_PAGES, horizontal=True, label_visibility="collapsed", key="active_nav_tab")
    with upload_col:
        with st.popover("Upload CSV", width="stretch"):
            st.markdown("**Load Custom Dataset**")
            st.caption("Upload a CSV with the 23 Christite schema columns to update all KPIs and charts.")
            st.file_uploader("Choose CSV file", type=["csv"], key="csv_uploader", label_visibility="collapsed")
            st.download_button("Download Sample CSV Schema", data=df.head(50).to_csv(index=False).encode("utf-8"), file_name="christite_sample_schema.csv", mime="text/csv", width="stretch")

    st.markdown(
        f"<div class='context-strip'><span><strong>{page}</strong> — {PAGE_DESCRIPTIONS[page]}</span><span>Period: <strong>{start_d:%d %b %Y}</strong> to <strong>{end_d:%d %b %Y}</strong></span></div>",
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
            st.markdown(f"**Export Filtered Records** — Download all **{len(filtered_df):,}** matching activity records as CSV.")
        with exp_right:
            st.download_button("Download Filtered CSV", data=filtered_df.to_csv(index=False).encode("utf-8"), file_name="christite_filtered_data.csv", mime="text/csv", width="stretch")

    st.markdown("<div class='footnote'>Christite — Smart University Community, Academic Collaboration &amp; Faculty Interaction Platform</div>", unsafe_allow_html=True)


if __name__ == "__main__":
    main()
