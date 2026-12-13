from datetime import datetime
import html
import json
import os
from typing import Any, Dict, List, Optional
import uuid

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from api_client import TravelAPIClient

st.set_page_config(
    page_title="Ceylon Travel AI | Sri Lanka Concierge",
    page_icon="🌴",
    layout="wide",
    initial_sidebar_state="expanded",
)

PROVINCES = [
    "Western",
    "Central",
    "Southern",
    "Northern",
    "Eastern",
    "North-Western",
    "North-Central",
    "North-Eastern",
    "Uva",
    "Sabaragamuwa",
]

CATEGORIES = [
    "Beach",
    "Heritage",
    "Wildlife",
    "Hill Country",
    "Temple",
    "Adventure",
    "Nature",
]

CATEGORY_COLORS = {
    "Beach": "#06B6D4",
    "Heritage": "#F59E0B",
    "Wildlife": "#22C55E",
    "Hill Country": "#10B981",
    "Temple": "#A855F7",
    "Adventure": "#FB7185",
    "Nature": "#34D399",
}

CITY_COORDS = {
    "colombo": (6.9271, 79.8612),
    "kandy": (7.2906, 80.6337),
    "galle": (6.0535, 80.2210),
    "jaffna": (9.6615, 80.0255),
    "nuwara eliya": (6.9497, 80.7891),
    "ella": (6.8667, 81.0466),
    "sigiriya": (7.9570, 80.7603),
    "matara": (5.9549, 80.5550),
    "negombo": (7.2008, 79.8737),
    "badulla": (6.9934, 81.0550),
}


def inject_custom_css() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;600&display=swap');

        html, body, [class*="css"] {
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
        }
        code, pre {
            font-family: 'JetBrains Mono', monospace;
        }
        .block-container {
            padding-top: 1.4rem;
            padding-bottom: 3rem;
            max-width: 1400px;
        }

        /* Hero Banner */
        .hero-banner {
            background: linear-gradient(135deg, rgba(16, 185, 129, 0.18) 0%, rgba(6, 182, 212, 0.14) 50%, rgba(245, 158, 11, 0.12) 100%);
            border: 1px solid rgba(16, 185, 129, 0.35);
            border-radius: 20px;
            padding: 1.5rem 2rem;
            margin-bottom: 1.25rem;
            backdrop-filter: blur(12px);
            box-shadow: 0 14px 40px rgba(0, 0, 0, 0.28);
        }
        .hero-kicker {
            display: inline-block;
            font-size: 0.75rem;
            font-weight: 700;
            letter-spacing: 0.12em;
            text-transform: uppercase;
            color: #34D399;
            background: rgba(16, 185, 129, 0.14);
            border: 1px solid rgba(16, 185, 129, 0.35);
            padding: 0.25rem 0.75rem;
            border-radius: 999px;
            margin-bottom: 0.6rem;
        }
        .hero-title {
            font-size: 2rem;
            font-weight: 800;
            line-height: 1.15;
            margin: 0.15rem 0 0.4rem 0;
            background: linear-gradient(90deg, #F8FAFC 0%, #6EE7B7 55%, #67E8F9 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        .hero-subtitle {
            color: #CBD5E1;
            font-size: 0.96rem;
            margin: 0;
        }

        /* Glass Cards */
        .glass-card {
            background: linear-gradient(160deg, rgba(17, 28, 51, 0.92), rgba(15, 23, 42, 0.96));
            border: 1px solid rgba(148, 163, 184, 0.16);
            border-radius: 16px;
            padding: 1.15rem 1.25rem;
            margin-bottom: 0.9rem;
            transition: transform 0.18s ease, border-color 0.18s ease;
        }
        .glass-card:hover {
            border-color: rgba(16, 185, 129, 0.45);
            transform: translateY(-2px);
        }

        /* Metric Pill */
        .kpi-card {
            background: rgba(17, 28, 51, 0.9);
            border: 1px solid rgba(148, 163, 184, 0.16);
            border-radius: 14px;
            padding: 0.85rem 1rem;
        }
        .kpi-label {
            font-size: 0.72rem;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: #94A3B8;
            font-weight: 700;
        }
        .kpi-value {
            font-size: 1.35rem;
            font-weight: 800;
            color: #F8FAFC;
            margin-top: 0.2rem;
        }
        .kpi-sub {
            font-size: 0.78rem;
            color: #6EE7B7;
            margin-top: 0.1rem;
        }

        /* Badges */
        .badge {
            display: inline-block;
            padding: 0.22rem 0.62rem;
            border-radius: 999px;
            font-size: 0.74rem;
            font-weight: 700;
            margin-right: 0.35rem;
            margin-bottom: 0.25rem;
        }
        .badge-green {
            background: rgba(16, 185, 129, 0.16);
            color: #6EE7B7;
            border: 1px solid rgba(16, 185, 129, 0.4);
        }
        .badge-red {
            background: rgba(251, 113, 133, 0.16);
            color: #FDA4AF;
            border: 1px solid rgba(251, 113, 133, 0.4);
        }
        .badge-gold {
            background: rgba(245, 158, 11, 0.16);
            color: #FCD34D;
            border: 1px solid rgba(245, 158, 11, 0.4);
        }
        .badge-cyan {
            background: rgba(6, 182, 212, 0.16);
            color: #67E8F9;
            border: 1px solid rgba(6, 182, 212, 0.4);
        }
        .badge-slate {
            background: rgba(148, 163, 184, 0.14);
            color: #CBD5E1;
            border: 1px solid rgba(148, 163, 184, 0.3);
        }

        /* Itinerary Step */
        .itinerary-step {
            border-left: 3px solid #10B981;
            background: rgba(15, 23, 42, 0.72);
            padding: 0.75rem 1rem;
            border-radius: 0 12px 12px 0;
            margin-bottom: 0.6rem;
            color: #E2E8F0;
            font-size: 0.92rem;
            line-height: 1.45;
        }

        /* Tool Trace Card */
        .trace-step {
            background: rgba(11, 17, 32, 0.85);
            border: 1px solid rgba(6, 182, 212, 0.28);
            border-radius: 12px;
            padding: 0.75rem 0.95rem;
            margin-bottom: 0.55rem;
        }
        .trace-title {
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.82rem;
            font-weight: 700;
            color: #67E8F9;
        }

        /* Tabs styling */
        .stTabs [data-baseweb="tab-list"] {
            gap: 8px;
            background-color: rgba(17, 28, 51, 0.65);
            padding: 6px;
            border-radius: 14px;
            border: 1px solid rgba(148, 163, 184, 0.14);
        }
        .stTabs [data-baseweb="tab"] {
            border-radius: 10px;
            padding: 8px 16px;
            font-weight: 600;
        }
        .stTabs [aria-selected="true"] {
            background: linear-gradient(90deg, rgba(16, 185, 129, 0.28), rgba(6, 182, 212, 0.24)) !important;
            border: 1px solid rgba(16, 185, 129, 0.5) !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def init_state() -> None:
    if "thread_id" not in st.session_state:
        st.session_state.thread_id = f"ceylon-{uuid.uuid4().hex[:6]}"
    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = []
    if "latest_plan" not in st.session_state:
        st.session_state.latest_plan = None
    if "pending_prompt" not in st.session_state:
        st.session_state.pending_prompt = None
    if "api_url" not in st.session_state:
        st.session_state.api_url = os.getenv("TRAVEL_API_URL", "http://127.0.0.1:8000")


def esc(val: Any) -> str:
    return html.escape(str(val if val is not None else ""))


def render_hero(health: Optional[Dict[str, Any]]) -> None:
    dest_cnt = health.get("destinations_count", "—") if health else "—"
    trav_cnt = health.get("travelers_count", "—") if health else "—"
    train_cnt = health.get("train_routes_count", "—") if health else "—"
    weather_cnt = health.get("weather_cities_count", "—") if health else "—"
    status_pill = (
        '<span class="badge badge-green">● Live FastAPI Connected</span>'
        if health
        else '<span class="badge badge-red">● FastAPI Offline</span>'
    )

    st.markdown(
        f"""
        <div class="hero-banner">
            <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:12px;">
                <div>
                    <span class="hero-kicker">🌴 Sri Lanka Intelligent Concierge • FastAPI + LangChain</span>
                    <h1 class="hero-title">Ceylon Travel AI Studio</h1>
                    <p class="hero-subtitle">
                        Budget-aware weekend trip orchestrator combining Sri Lanka Railways, live weather intelligence,
                        and CRUD-synced attraction discovery.
                    </p>
                </div>
                <div style="text-align:right;">
                    {status_pill}
                    <div style="margin-top:0.45rem; font-size:0.8rem; color:#94A3B8;">
                        📍 {dest_cnt} Attractions &nbsp;|&nbsp; 👤 {trav_cnt} Travelers &nbsp;|&nbsp; 🚆 {train_cnt} Rail Routes &nbsp;|&nbsp; 🌤️ {weather_cnt} Forecasts
                    </div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_budget_charts(plan: Dict[str, Any]) -> None:
    cb = plan["cost_breakdown"]
    labels = ["Return Transport", "Attractions", "Estimated Food"]
    values = [
        cb["return_transport_LKR"],
        cb["attractions_LKR"],
        cb["estimated_food_LKR"],
    ]
    colors = ["#06B6D4", "#F59E0B", "#10B981"]

    c1, c2 = st.columns(2)
    with c1:
        fig_pie = go.Figure(
            data=[
                go.Pie(
                    labels=labels,
                    values=values,
                    hole=0.58,
                    marker=dict(colors=colors, line=dict(color="#0B1120", width=2)),
                    textinfo="label+percent",
                    textfont=dict(color="#F8FAFC", size=11),
                )
            ]
        )
        fig_pie.update_layout(
            title=dict(text="Cost Composition (LKR)", font=dict(color="#E2E8F0", size=14)),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            showlegend=False,
            height=265,
            margin=dict(t=38, b=10, l=10, r=10),
            annotations=[
                dict(
                    text=f"<b>LKR {cb['total_LKR']:,.0f}</b><br>Total",
                    x=0.5,
                    y=0.5,
                    font_size=13,
                    font_color="#F8FAFC",
                    showarrow=False,
                )
            ],
        )
        st.plotly_chart(fig_pie, width="stretch")

    with c2:
        budget = cb["budget_LKR"]
        total = cb["total_LKR"]
        bar_color = "#10B981" if total <= budget else "#FB7185"
        fig_gauge = go.Figure(
            go.Indicator(
                mode="gauge+number+delta",
                value=total,
                delta={"reference": budget, "increasing": {"color": "#FB7185"}, "decreasing": {"color": "#10B981"}},
                number={"prefix": "LKR ", "font": {"color": "#F8FAFC", "size": 24}},
                title={"text": f"vs Budget (LKR {budget:,.0f})", "font": {"color": "#E2E8F0", "size": 14}},
                gauge={
                    "axis": {"range": [0, max(budget * 1.35, total * 1.15, 1000)], "tickcolor": "#94A3B8"},
                    "bar": {"color": bar_color},
                    "bgcolor": "rgba(148,163,184,0.12)",
                    "threshold": {
                        "line": {"color": "#F59E0B", "width": 3},
                        "thickness": 0.8,
                        "value": budget,
                    },
                },
            )
        )
        fig_gauge.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#CBD5E1"),
            height=265,
            margin=dict(t=42, b=10, l=20, r=20),
        )
        st.plotly_chart(fig_gauge, width="stretch")


def render_trip_route_map(plan: Dict[str, Any]) -> None:
    points: List[Dict[str, Any]] = []
    origin = plan.get("origin_city", "")
    dest_city = plan.get("destination", "")

    o_coord = CITY_COORDS.get(origin.lower())
    if o_coord:
        points.append(
            {
                "name": f"Origin: {origin}",
                "role": "Origin City",
                "lat": o_coord[0],
                "lon": o_coord[1],
                "size": 16,
                "info": f"Departure from {origin}",
            }
        )

    for attr in plan.get("attractions_matched", []):
        if attr.get("latitude") is not None and attr.get("longitude") is not None:
            points.append(
                {
                    "name": attr["name"],
                    "role": f"Attraction ({attr['category']})",
                    "lat": attr["latitude"],
                    "lon": attr["longitude"],
                    "size": 14,
                    "info": f"Entry: LKR {attr['entry_fee']:,.0f} | Rating: {attr['rating']}/5",
                }
            )

    if not any(p["role"] != "Origin City" for p in points):
        d_coord = CITY_COORDS.get(dest_city.lower())
        if d_coord:
            points.append(
                {
                    "name": f"Destination: {dest_city}",
                    "role": "Destination",
                    "lat": d_coord[0],
                    "lon": d_coord[1],
                    "size": 16,
                    "info": dest_city,
                }
            )

    if not points:
        st.info("No coordinates available to plot route map for this city.")
        return

    df_pts = pd.DataFrame(points)
    fig = px.scatter_map(
        df_pts,
        lat="lat",
        lon="lon",
        color="role",
        size="size",
        hover_name="name",
        hover_data={"info": True, "lat": False, "lon": False, "size": False},
        zoom=6.5,
        center={"lat": 7.65, "lon": 80.55},
        map_style="carto-darkmatter",
        height=310,
    )
    fig.update_layout(
        margin=dict(l=0, r=0, t=8, b=0),
        paper_bgcolor="rgba(0,0,0,0)",
        legend=dict(orientation="h", yanchor="bottom", y=1.01, font=dict(color="#E2E8F0", size=11)),
    )
    st.plotly_chart(fig, width="stretch")


def plan_to_markdown(plan: Dict[str, Any]) -> str:
    cb = plan["cost_breakdown"]
    lines = [
        f"# Ceylon Weekend Trip Plan: {plan['destination']}",
        f"- **Traveler:** {plan['traveler_name']} (from {plan['origin_city']})",
        f"- **Transport:** {plan['transport']}",
        f"- **Weather:** {plan['weather_summary']}",
        f"- **Budget Status:** {'Within Budget' if plan['within_budget'] else 'Over Budget'} "
        f"(LKR {cb['total_LKR']:,.0f} / LKR {cb['budget_LKR']:,.0f})",
        "",
        "## Cost Breakdown",
        f"- Return Transport: LKR {cb['return_transport_LKR']:,.0f}",
        f"- Attractions: LKR {cb['attractions_LKR']:,.0f}",
        f"- Estimated Food: LKR {cb['estimated_food_LKR']:,.0f}",
        "",
        "## Weekend Itinerary",
    ]
    for step in plan["itinerary"]:
        lines.append(f"- {step}")
    lines.extend(["", "## Packing Tips", plan["packing_tips"], ""])
    return "\n".join(lines)


def render_trip_plan_panel(plan: Dict[str, Any]) -> None:
    cb = plan["cost_breakdown"]
    within = plan["within_budget"]
    budget_badge = (
        f'<span class="badge badge-green">✅ Within Budget • LKR {cb["remaining_LKR"]:,.0f} saved</span>'
        if within
        else f'<span class="badge badge-red">⚠️ Over Budget by LKR {abs(cb["remaining_LKR"]):,.0f}</span>'
    )
    mode_badge = (
        '<span class="badge badge-cyan">🤖 OpenAI LangChain Agent</span>'
        if plan["mode_used"] == "openai"
        else '<span class="badge badge-gold">⚡ Deterministic Tool Engine</span>'
    )

    st.markdown(
        f"""
        <div class="glass-card" style="border-color: rgba(16,185,129,0.45);">
            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
                <div>
                    <div style="font-size:0.76rem; color:#94A3B8; text-transform:uppercase; letter-spacing:0.08em; font-weight:700;">
                        Recommended Weekend Escape
                    </div>
                    <h2 style="margin:0.15rem 0; color:#F8FAFC; font-size:1.65rem;">
                        📍 {esc(plan['origin_city'])} ➔ {esc(plan['destination'])}
                    </h2>
                </div>
                <div>{budget_badge}{mode_badge}</div>
            </div>
            <div style="margin-top:0.75rem; display:grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap:10px;">
                <div class="kpi-card">
                    <div class="kpi-label">🚆 Transport</div>
                    <div style="font-size:0.9rem; color:#F1F5F9; font-weight:600; margin-top:4px;">{esc(plan['transport'])}</div>
                </div>
                <div class="kpi-card">
                    <div class="kpi-label">🌤️ Destination Weather</div>
                    <div style="font-size:0.9rem; color:#F1F5F9; font-weight:600; margin-top:4px;">{esc(plan['weather_summary'])}</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    render_budget_charts(plan)

    sub_itin, sub_attr, sub_trace = st.tabs(
        ["🗓️ Itinerary & Packing", "🏛️ Matched Attractions & Map", "🔍 Agent Tool Trace"]
    )

    with sub_itin:
        st.markdown("#### Weekend Schedule")
        for step in plan["itinerary"]:
            st.markdown(f'<div class="itinerary-step">{esc(step)}</div>', unsafe_allow_html=True)

        st.markdown("#### 🎒 Smart Packing Checklist")
        st.markdown(
            f'<div class="glass-card" style="border-left: 3px solid #F59E0B;">{esc(plan["packing_tips"])}</div>',
            unsafe_allow_html=True,
        )

        dl1, dl2 = st.columns(2)
        with dl1:
            st.download_button(
                "⬇️ Download Itinerary (.md)",
                data=plan_to_markdown(plan),
                file_name=f"ceylon_trip_{plan['destination'].lower().replace(' ', '_')}.md",
                mime="text/markdown",
                width="stretch",
            )
        with dl2:
            st.download_button(
                "⬇️ Download Structured JSON",
                data=json.dumps(plan, indent=2),
                file_name=f"ceylon_trip_{plan['destination'].lower().replace(' ', '_')}.json",
                mime="application/json",
                width="stretch",
            )

    with sub_attr:
        attrs = plan.get("attractions_matched", [])
        if attrs:
            for attr in attrs:
                unesco_badge = '<span class="badge badge-gold">UNESCO</span>' if attr["is_unesco"] else ""
                fee_label = "FREE" if attr["entry_fee"] == 0 else f"LKR {attr['entry_fee']:,.0f}"
                stars = "⭐" * attr["rating"]
                st.markdown(
                    f"""
                    <div class="glass-card">
                        <div style="display:flex; justify-content:space-between; align-items:center;">
                            <strong style="font-size:1.05rem; color:#F8FAFC;">{esc(attr['name'])}</strong>
                            <div>{unesco_badge}<span class="badge badge-cyan">{esc(attr['category'])}</span><span class="badge badge-green">{fee_label}</span></div>
                        </div>
                        <div style="color:#94A3B8; font-size:0.82rem; margin:0.25rem 0;">{stars} &nbsp;•&nbsp; {esc(attr['city'])}, {esc(attr['province'])} Province</div>
                        <div style="color:#CBD5E1; font-size:0.9rem;">{esc(attr['description'])}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        else:
            st.info("No attractions registered for this destination yet — add some in the Studio tab!")

        st.markdown("#### Route & Attractions Map")
        render_trip_route_map(plan)

    with sub_trace:
        st.caption(
            "Real-time execution trace of the 4 Ceylon Travel Agent tools (`get_user_profile`, `get_weather_for_location`, `search_train`, `get_attractions`)."
        )
        for item in plan.get("tool_trace", []):
            st.markdown(
                f"""
                <div class="trace-step">
                    <div style="display:flex; justify-content:space-between; align-items:center;">
                        <span class="trace-title">Step {item['step']} • {esc(item['tool_name'])}({esc(json.dumps(item['tool_input']))})</span>
                        <span class="badge badge-slate">{item['duration_ms']:.2f} ms</span>
                    </div>
                    <div style="margin-top:0.4rem; color:#CBD5E1; font-size:0.84rem; font-family:'JetBrains Mono', monospace;">
                        ➔ {esc(item['tool_output'])}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )


def execute_agent_query(
    client: TravelAPIClient, user_id: str, question: str, mode: str
) -> None:
    st.session_state.chat_messages.append({"role": "user", "content": question})
    with st.spinner("Orchestrating profile, weather, rail routes, and attractions..."):
        ok, data, err = client.plan_trip(
            user_id=user_id,
            question=question,
            thread_id=st.session_state.thread_id,
            mode=mode,
        )
    if ok and data:
        st.session_state.latest_plan = data
        cb = data["cost_breakdown"]
        summary_msg = (
            f"**{data['destination']}** recommended from **{data['origin_city']}**! "
            f"Estimated total: **LKR {cb['total_LKR']:,.0f}** "
            f"({'Within budget' if data['within_budget'] else 'Over budget'} vs LKR {cb['budget_LKR']:,.0f}).\n\n"
            f"🚆 {data['transport']}\n\n"
            f"🌤️ {data['weather_summary']}"
        )
        st.session_state.chat_messages.append({"role": "assistant", "content": summary_msg})
    else:
        st.session_state.chat_messages.append(
            {"role": "assistant", "content": f"❌ Agent error: {err}"}
        )


def render_concierge_tab(
    client: TravelAPIClient, active_traveler: Dict[str, Any], agent_mode: str
) -> None:
    left_col, right_col = st.columns([0.95, 1.35], gap="large")

    with left_col:
        st.markdown("### 💬 Travel Concierge Chat")
        t_col1, t_col2 = st.columns([2, 1])
        with t_col1:
            st.caption(f"Thread: `{st.session_state.thread_id}` • Traveler: **{active_traveler['name']}**")
        with t_col2:
            if st.button("🔄 New Thread", width="stretch"):
                st.session_state.thread_id = f"ceylon-{uuid.uuid4().hex[:6]}"
                st.session_state.chat_messages = []
                st.session_state.latest_plan = None
                st.rerun()

        st.markdown("**Quick Weekend Prompts**")
        q_cols = st.columns(2)
        quick_prompts = [
            ("✨ Smart Pick", "Plan a weekend trip for me based on my budget and interests"),
            ("🏖️ Beach Escape", "Plan a sunny weekend beach trip within my budget"),
            ("🏛️ UNESCO Culture", "Plan a heritage and UNESCO temple weekend getaway"),
            ("🏔️ Hill Country", "Plan a scenic hill country train trip to Ella or Nuwara Eliya"),
        ]
        for idx, (label, prompt_text) in enumerate(quick_prompts):
            with q_cols[idx % 2]:
                if st.button(label, key=f"qp_{idx}", width="stretch"):
                    st.session_state.pending_prompt = prompt_text

        chat_box = st.container(height=360, border=True)
        with chat_box:
            if not st.session_state.chat_messages:
                st.info(
                    f"Hi **{active_traveler['name']}**! You're departing from **{active_traveler['home_city']}** "
                    f"with a weekend budget of **LKR {active_traveler['weekend_budget_LKR']:,.0f}**. "
                    "Click a quick prompt above or type your dream weekend below."
                )
            for msg in st.session_state.chat_messages:
                with st.chat_message(msg["role"]):
                    st.markdown(msg["content"])

        user_prompt = st.chat_input("Ask Ceylon Travel AI (e.g., 'Plan a weekend trip to Galle')...")
        if user_prompt:
            st.session_state.pending_prompt = user_prompt

        if st.session_state.pending_prompt:
            prompt_to_run = st.session_state.pending_prompt
            st.session_state.pending_prompt = None
            execute_agent_query(
                client=client,
                user_id=active_traveler["user_id"],
                question=prompt_to_run,
                mode=agent_mode,
            )
            st.rerun()

    with right_col:
        st.markdown("### 🧭 Live Structured Trip Blueprint")
        if st.session_state.latest_plan:
            render_trip_plan_panel(st.session_state.latest_plan)
        else:
            st.markdown(
                """
                <div class="glass-card" style="text-align:center; padding:3rem 1.5rem;">
                    <div style="font-size:2.8rem;">🌴🚆🏔️</div>
                    <h3 style="color:#F8FAFC; margin-top:0.5rem;">Ready to Plan Your Weekend</h3>
                    <p style="color:#94A3B8; max-width:480px; margin:0.5rem auto;">
                        Run a prompt on the left to watch the Ceylon Travel Agent invoke its 4 live tools,
                        compute exact LKR 2x rail return fares, and render your interactive blueprint here.
                    </p>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_explorer_tab(client: TravelAPIClient) -> None:
    st.markdown("### 🗺️ Interactive Sri Lanka Destination Explorer")

    f1, f2, f3, f4, f5 = st.columns([1.6, 1.1, 1.1, 1.2, 0.9])
    with f1:
        search_q = st.text_input("🔎 Search name, city, or tag", placeholder="e.g. sunset, fort, tea...")
    with f2:
        prov_filter = st.selectbox("Province", ["All"] + PROVINCES)
    with f3:
        cat_filter = st.selectbox("Category", ["All"] + CATEGORIES)
    with f4:
        max_fee = st.slider("Max Entry Fee (LKR)", min_value=0, max_value=7000, value=7000, step=250)
    with f5:
        unesco_only = st.checkbox("UNESCO Only", value=False)

    ok, dests, err = client.get_destinations(
        province=None if prov_filter == "All" else prov_filter,
        category=None if cat_filter == "All" else cat_filter,
        max_entry_fee=max_fee,
        is_unesco=True if unesco_only else None,
        search=search_q.strip() or None,
    )
    if not ok:
        st.error(f"Could not fetch destinations: {err}")
        return

    st.caption(f"Showing **{len(dests)}** matching destinations from `GET /destinations`")

    map_col, list_col = st.columns([1.15, 1.15], gap="large")
    with map_col:
        geo_items = [
            d for d in dests if d.get("latitude") is not None and d.get("longitude") is not None
        ]
        if geo_items:
            df_map = pd.DataFrame(geo_items)
            df_map["fee_text"] = df_map["entry_fee"].apply(
                lambda x: "Free" if x == 0 else f"LKR {x:,.0f}"
            )
            fig_map = px.scatter_map(
                df_map,
                lat="latitude",
                lon="longitude",
                color="category",
                size="rating",
                size_max=16,
                color_discrete_map=CATEGORY_COLORS,
                hover_name="name",
                hover_data={
                    "city": True,
                    "province": True,
                    "fee_text": True,
                    "is_unesco": True,
                    "latitude": False,
                    "longitude": False,
                    "rating": True,
                },
                zoom=6.5,
                center={"lat": 7.75, "lon": 80.65},
                map_style="carto-darkmatter",
                height=490,
            )
            fig_map.update_layout(
                margin=dict(l=0, r=0, t=10, b=0),
                paper_bgcolor="rgba(0,0,0,0)",
                legend=dict(orientation="h", yanchor="bottom", y=1.01, font=dict(color="#E2E8F0")),
            )
            st.plotly_chart(fig_map, width="stretch")
        else:
            st.info("No geolocated destinations match the current filters.")

    with list_col:
        scroll_box = st.container(height=490, border=False)
        with scroll_box:
            if not dests:
                st.warning("No destinations match your filters. Try expanding the entry fee or clearing search.")
            for d in dests:
                unesco_html = '<span class="badge badge-gold">UNESCO</span>' if d["is_unesco"] else ""
                fee_html = (
                    '<span class="badge badge-green">FREE</span>'
                    if d["entry_fee"] == 0
                    else f'<span class="badge badge-cyan">LKR {d["entry_fee"]:,.0f}</span>'
                )
                tags_html = "".join(f'<span class="badge badge-slate">#{esc(t)}</span>' for t in d.get("tags", [])[:4])
                st.markdown(
                    f"""
                    <div class="glass-card">
                        <div style="display:flex; justify-content:space-between; align-items:flex-start; gap:8px;">
                            <div>
                                <strong style="font-size:1.05rem; color:#F8FAFC;">{esc(d['name'])}</strong>
                                <div style="font-size:0.8rem; color:#94A3B8;">📍 {esc(d['city'])} • {esc(d['province'])} Province • {'⭐' * d['rating']}</div>
                            </div>
                            <div style="text-align:right;">{unesco_html}{fee_html}<span class="badge badge-slate">{esc(d['category'])}</span></div>
                        </div>
                        <p style="margin:0.45rem 0 0.5rem 0; color:#CBD5E1; font-size:0.88rem;">{esc(d['description'])}</p>
                        <div>{tags_html}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    if dests:
        st.markdown("#### 📊 Destination Analytics")
        a1, a2 = st.columns(2)
        df_all = pd.DataFrame(dests)
        with a1:
            cat_counts = df_all["category"].value_counts().reset_index()
            cat_counts.columns = ["Category", "Count"]
            fig_cat = px.bar(
                cat_counts,
                x="Category",
                y="Count",
                color="Category",
                color_discrete_map=CATEGORY_COLORS,
                title="Attractions by Category",
                height=290,
            )
            fig_cat.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#E2E8F0"),
                showlegend=False,
            )
            st.plotly_chart(fig_cat, width="stretch")

        with a2:
            city_fees = (
                df_all.groupby("city", as_index=False)["entry_fee"]
                .sum()
                .sort_values("entry_fee", ascending=False)
            )
            fig_fee = px.bar(
                city_fees,
                x="city",
                y="entry_fee",
                title="Combined Attraction Entry Fees by City (LKR)",
                color_discrete_sequence=["#10B981"],
                height=290,
            )
            fig_fee.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#E2E8F0"),
                xaxis_title="City",
                yaxis_title="Total Fee (LKR)",
            )
            st.plotly_chart(fig_fee, width="stretch")


def render_rail_weather_tab(client: TravelAPIClient) -> None:
    st.markdown("### 🚆 Sri Lanka Railways & Live Island Weather")

    ok_t, trains, err_t = client.get_trains()
    ok_w, weathers, err_w = client.get_weather()
    if not ok_t or not ok_w:
        st.error(f"Error loading rail/weather data: {err_t or err_w}")
        return

    cities = sorted(
        {t["origin"] for t in trains}
        | {t["destination"] for t in trains}
        | {w["city"] for w in weathers}
    )

    rc1, rc2 = st.columns([1, 1.3], gap="large")
    with rc1:
        st.markdown("#### 🔍 Live Train Route Finder")
        s1, s2 = st.columns(2)
        with s1:
            origin = st.selectbox("Origin Station", cities, index=cities.index("Colombo") if "Colombo" in cities else 0)
        with s2:
            dest_idx = cities.index("Kandy") if "Kandy" in cities else 0
            destination = st.selectbox("Destination Station", cities, index=dest_idx)

        ok_s, res, err_s = client.search_train(origin, destination)
        if ok_s and res:
            if res["available"] and res.get("route"):
                r = res["route"]
                st.markdown(
                    f"""
                    <div class="glass-card" style="border-color:rgba(16,185,129,0.5);">
                        <span class="badge badge-green">🚆 Direct Rail Available</span>
                        <h3 style="margin:0.35rem 0; color:#F8FAFC;">{esc(r['train'])}</h3>
                        <div style="color:#CBD5E1; font-size:0.92rem;">
                            Route: <strong>{esc(r['origin'])} ➔ {esc(r['destination'])}</strong><br/>
                            Duration: <strong>{esc(r['duration'])}</strong><br/>
                            One-way Fare: <strong>LKR {r['fare_LKR']:,.0f}</strong> &nbsp;|&nbsp;
                            Return (2×): <strong style="color:#6EE7B7;">LKR {res['return_fare_LKR']:,.0f}</strong>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    f"""
                    <div class="glass-card" style="border-color:rgba(245,158,11,0.5);">
                        <span class="badge badge-gold">🚌 Bus Fallback Advisory</span>
                        <p style="margin:0.45rem 0 0 0; color:#FDE68A;">{esc(res['message'])}</p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        elif err_s:
            st.error(err_s)

        st.markdown("#### All Registered Train Routes")
        df_trains = pd.DataFrame(trains)
        df_trains["return_LKR"] = df_trains["fare_LKR"] * 2
        st.dataframe(
            df_trains.rename(
                columns={
                    "origin": "Origin",
                    "destination": "Destination",
                    "train": "Train",
                    "duration": "Duration",
                    "fare_LKR": "One-Way (LKR)",
                    "return_LKR": "Return (LKR)",
                }
            ),
            width="stretch",
            hide_index=True,
        )

    with rc2:
        st.markdown("#### 🌤️ Island Weather Conditions")
        w_cols = st.columns(2)
        for idx, w in enumerate(weathers):
            icon = "🌧️" if w["rain_likely"] else ("☀️" if w["temp_c"] >= 29 else "⛅")
            badge_cls = "badge-cyan" if w["rain_likely"] else "badge-gold"
            with w_cols[idx % 2]:
                st.markdown(
                    f"""
                    <div class="glass-card">
                        <div style="display:flex; justify-content:space-between; align-items:center;">
                            <strong style="color:#F8FAFC; font-size:1.05rem;">{icon} {esc(w['city'])}</strong>
                            <span class="badge {badge_cls}">{w['temp_c']}°C</span>
                        </div>
                        <div style="color:#94A3B8; font-size:0.8rem; margin-top:2px;">{esc(w['condition'])}</div>
                        <div style="color:#CBD5E1; font-size:0.86rem; margin-top:4px;">{esc(w['summary'])}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        df_w = pd.DataFrame(weathers).sort_values("temp_c", ascending=True)
        fig_w = px.bar(
            df_w,
            x="temp_c",
            y="city",
            orientation="h",
            color="temp_c",
            color_continuous_scale=["#06B6D4", "#10B981", "#F59E0B"],
            title="City Temperature Comparison (°C)",
            height=260,
        )
        fig_w.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#E2E8F0"),
            coloraxis_showscale=False,
            xaxis_title="Temperature (°C)",
            yaxis_title="",
        )
        st.plotly_chart(fig_w, width="stretch")


def render_studio_tab(client: TravelAPIClient) -> None:
    st.markdown("### 🛠️ Live CRUD Studio — Real-Time Sync with AI Agent")
    st.info(
        "Demo Tip for Interview Board: Add or edit any destination or traveler budget here, "
        "then switch back to **AI Trip Concierge** — the LangChain & Deterministic tools immediately read your live updates!"
    )

    col_dest, col_trav = st.columns(2, gap="large")

    with col_dest:
        st.markdown("#### 📍 Add New Destination (`POST /destinations`)")
        with st.form("create_dest_form", clear_on_submit=True):
            d_name = st.text_input("Attraction Name *", placeholder="e.g. Polhena Coral Reef")
            c1, c2 = st.columns(2)
            with c1:
                d_city = st.text_input("City *", placeholder="e.g. Matara")
                d_prov = st.selectbox("Province", PROVINCES, index=2)
                d_fee = st.number_input("Entry Fee (LKR)", min_value=0.0, value=0.0, step=100.0)
            with c2:
                d_cat = st.selectbox("Category", CATEGORIES, index=0)
                d_rating = st.slider("Rating", 0, 5, 5)
                d_unesco = st.checkbox("UNESCO World Heritage Site")
            d_tags = st.text_input("Tags (comma-separated)", placeholder="beach, snorkeling, sunset")
            d_desc = st.text_area("Description", placeholder="Calm reef lagoon ideal for snorkeling with sea turtles.")
            submitted = st.form_submit_button("✨ Create Destination", width="stretch")

            if submitted:
                if len(d_name.strip()) < 3 or len(d_city.strip()) < 2:
                    st.error("Please provide a valid Attraction Name (3+ chars) and City (2+ chars).")
                else:
                    payload = {
                        "name": d_name.strip(),
                        "city": d_city.strip(),
                        "province": d_prov,
                        "category": d_cat,
                        "description": d_desc.strip(),
                        "entry_fee": float(d_fee),
                        "rating": int(d_rating),
                        "is_unesco": bool(d_unesco),
                        "tags": [t.strip() for t in d_tags.split(",") if t.strip()],
                    }
                    ok, created, err = client.create_destination(payload)
                    if ok:
                        st.success(f"Created '{created['name']}' (ID #{created['id']})! The AI Agent can now recommend it.")
                        st.rerun()
                    else:
                        st.error(err)

        st.markdown("#### ✏️ Update or Delete Destination")
        ok_d, dests, _ = client.get_destinations()
        if ok_d and dests:
            dest_map = {f"#{d['id']} — {d['name']} ({d['city']})": d for d in dests}
            sel_label = st.selectbox("Select Destination to Manage", list(dest_map.keys()))
            sel_dest = dest_map[sel_label]

            u1, u2 = st.columns(2)
            with u1:
                new_fee = st.number_input(
                    "Updated Entry Fee (LKR)",
                    min_value=0.0,
                    value=float(sel_dest["entry_fee"]),
                    step=100.0,
                    key=f"fee_{sel_dest['id']}",
                )
            with u2:
                new_rating = st.slider(
                    "Updated Rating",
                    0,
                    5,
                    int(sel_dest["rating"]),
                    key=f"rat_{sel_dest['id']}",
                )
            b1, b2 = st.columns(2)
            with b1:
                if st.button("💾 Save Changes", width="stretch"):
                    ok_u, _, err_u = client.update_destination(
                        sel_dest["id"], {"entry_fee": new_fee, "rating": new_rating}
                    )
                    if ok_u:
                        st.success("Destination updated!")
                        st.rerun()
                    else:
                        st.error(err_u)
            with b2:
                if st.button("🗑️ Delete Destination", type="secondary", width="stretch"):
                    ok_del, _, err_del = client.delete_destination(sel_dest["id"])
                    if ok_del:
                        st.warning(f"Deleted '{sel_dest['name']}'.")
                        st.rerun()
                    else:
                        st.error(err_del)

    with col_trav:
        st.markdown("#### 👤 Add New Traveler Profile (`POST /travelers`)")
        with st.form("create_traveler_form", clear_on_submit=True):
            t_name = st.text_input("Traveler Name *", placeholder="e.g. Kavinda")
            tc1, tc2 = st.columns(2)
            with tc1:
                t_city = st.text_input("Home City *", value="Colombo")
                t_cat = st.selectbox("Preferred Category", CATEGORIES, index=1)
            with tc2:
                t_budget = st.number_input("Weekend Budget (LKR) *", min_value=500.0, value=8000.0, step=500.0)
            t_bio = st.text_input("Short Bio", placeholder="History & rail travel enthusiast")
            t_sub = st.form_submit_button("👤 Create Traveler", width="stretch")
            if t_sub:
                if len(t_name.strip()) < 2 or len(t_city.strip()) < 2:
                    st.error("Provide a valid traveler name and home city.")
                else:
                    ok_t, created_t, err_t = client.create_traveler(
                        {
                            "name": t_name.strip(),
                            "home_city": t_city.strip(),
                            "weekend_budget_LKR": float(t_budget),
                            "preferred_category": t_cat,
                            "bio": t_bio.strip(),
                        }
                    )
                    if ok_t:
                        st.success(f"Added traveler '{created_t['name']}' (ID {created_t['user_id']})!")
                        st.rerun()
                    else:
                        st.error(err_t)

        st.markdown("#### 💰 Adjust Existing Traveler Budget (`PUT /travelers/{id}`)")
        ok_tr, travelers, _ = client.get_travelers()
        if ok_tr and travelers:
            tr_map = {f"ID {t['user_id']} — {t['name']} ({t['home_city']})": t for t in travelers}
            sel_tr_label = st.selectbox("Select Traveler", list(tr_map.keys()))
            sel_tr = tr_map[sel_tr_label]
            adj_budget = st.number_input(
                "Weekend Budget (LKR)",
                min_value=500.0,
                value=float(sel_tr["weekend_budget_LKR"]),
                step=500.0,
                key=f"bud_{sel_tr['user_id']}",
            )
            adj_home = st.text_input(
                "Home City",
                value=sel_tr["home_city"],
                key=f"home_{sel_tr['user_id']}",
            )
            tb1, tb2 = st.columns(2)
            with tb1:
                if st.button("💾 Update Traveler", width="stretch"):
                    ok_ut, _, err_ut = client.update_traveler(
                        sel_tr["user_id"],
                        {"weekend_budget_LKR": adj_budget, "home_city": adj_home.strip()},
                    )
                    if ok_ut:
                        st.success(f"Updated {sel_tr['name']}'s profile!")
                        st.rerun()
                    else:
                        st.error(err_ut)
            with tb2:
                if len(travelers) > 1 and st.button("🗑️ Remove Traveler", width="stretch"):
                    ok_dt, _, err_dt = client.delete_traveler(sel_tr["user_id"])
                    if ok_dt:
                        st.warning(f"Removed {sel_tr['name']}.")
                        st.rerun()
                    else:
                        st.error(err_dt)


def render_architecture_tab(client: TravelAPIClient, health: Optional[Dict[str, Any]]) -> None:
    st.markdown("### 🏗️ System Architecture & Live API Inspector")

    st.markdown(
        """
        <div class="glass-card">
            <h4 style="margin-top:0; color:#6EE7B7;">End-to-End Microservice & Agentic Architecture</h4>
            <div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap:12px; margin-top:0.75rem;">
                <div class="kpi-card" style="border-color:rgba(6,182,212,0.4);">
                    <div class="kpi-label">1. Presentation Tier</div>
                    <div style="font-weight:700; color:#67E8F9; margin:4px 0;">Streamlit Interactive UI</div>
                    <div style="font-size:0.82rem; color:#CBD5E1;">Chat concierge, Plotly island maps, budget gauges, tool-trace inspector & CRUD studio.</div>
                </div>
                <div class="kpi-card" style="border-color:rgba(16,185,129,0.4);">
                    <div class="kpi-label">2. API Gateway Tier</div>
                    <div style="font-weight:700; color:#6EE7B7; margin:4px 0;">FastAPI + Pydantic v2</div>
                    <div style="font-size:0.82rem; color:#CBD5E1;">Validated REST endpoints for Destinations, Travelers, Weather, Trains & Agent Planning.</div>
                </div>
                <div class="kpi-card" style="border-color:rgba(245,158,11,0.4);">
                    <div class="kpi-label">3. Agentic Orchestration</div>
                    <div style="font-weight:700; color:#FCD34D; margin:4px 0;">CeylonTravelAgentService</div>
                    <div style="font-size:0.82rem; color:#CBD5E1;">LangChain <code>create_agent</code> + <code>ToolStrategy(TripPlan)</code> + Deterministic fallback engine.</div>
                </div>
                <div class="kpi-card" style="border-color:rgba(168,85,247,0.4);">
                    <div class="kpi-label">4. Persistence Tier</div>
                    <div style="font-weight:700; color:#D8B4FE; margin:4px 0;">Thread-Safe JSON Store</div>
                    <div style="font-size:0.82rem; color:#CBD5E1;">Shared atomic repository (<code>travel_store.json</code>) keeping CRUD & Agent tools 100% in sync.</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2 = st.columns(2, gap="large")
    with c1:
        st.markdown("#### 🩺 Live `/health` Telemetry")
        if health:
            st.json(health)
        else:
            st.error("Backend unreachable.")
    with c2:
        st.markdown("#### 📜 Active Thread History (`GET /agent/history/{thread_id}`)")
        ok_h, hist, err_h = client.get_history(st.session_state.thread_id)
        if ok_h and hist:
            rows = [
                {
                    "Time": h["created_at"],
                    "Traveler": h["traveler_name"],
                    "Destination": h["destination"],
                    "Total (LKR)": h["estimated_total_cost_LKR"],
                    "Within Budget": h["within_budget"],
                    "Mode": h["mode_used"],
                }
                for h in hist
            ]
            st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)
        elif ok_h:
            st.info("No plans recorded in the current thread yet.")
        else:
            st.error(err_h)


def main() -> None:
    inject_custom_css()
    init_state()

    client = TravelAPIClient(base_url=st.session_state.api_url)
    ok_health, health_data, health_err = client.health()

    with st.sidebar:
        st.markdown("## 🌴 Ceylon Control Deck")
        api_input = st.text_input("FastAPI Endpoint", value=st.session_state.api_url)
        if api_input != st.session_state.api_url:
            st.session_state.api_url = api_input
            st.rerun()

        if not ok_health:
            st.error(f"Backend disconnected: {health_err}")
            st.stop()

        ok_t, travelers, err_t = client.get_travelers()
        if not ok_t or not travelers:
            st.error(f"Failed to load travelers: {err_t}")
            st.stop()

        traveler_options = {
            f"{t['name']} • {t['home_city']} (LKR {t['weekend_budget_LKR']:,.0f})": t
            for t in travelers
        }
        selected_label = st.selectbox("Active Traveler Profile", list(traveler_options.keys()))
        active_traveler = traveler_options[selected_label]

        pref = active_traveler.get("preferred_category") or "Any"
        st.markdown(
            f"""
            <div class="glass-card" style="margin-top:0.5rem;">
                <div style="font-weight:800; font-size:1.05rem; color:#F8FAFC;">👤 {esc(active_traveler['name'])}</div>
                <div style="font-size:0.82rem; color:#6EE7B7; margin:2px 0 6px 0;">
                    🏠 {esc(active_traveler['home_city'])} &nbsp;•&nbsp; 💰 LKR {active_traveler['weekend_budget_LKR']:,.0f}
                </div>
                <span class="badge badge-cyan">Prefers: {esc(pref)}</span>
                <p style="font-size:0.8rem; color:#94A3B8; margin:6px 0 0 0;">{esc(active_traveler.get('bio', ''))}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.divider()
        agent_info = (health_data or {}).get("agent", {})
        openai_ready = agent_info.get("openai_configured", False)
        mode_map = {
            "Auto (OpenAI if key set, else Deterministic)": "auto",
            "Deterministic Tool Engine (Zero Cost)": "deterministic",
            "OpenAI LangChain Agent (Requires Key)": "openai",
        }
        selected_mode_label = st.selectbox("AI Agent Execution Mode", list(mode_map.keys()))
        agent_mode = mode_map[selected_mode_label]

        if openai_ready:
            st.success(f"OpenAI Ready (`{agent_info.get('openai_model', 'gpt-4.1-mini')}`)")
        else:
            st.info("OpenAI key not set — `Auto` runs the fast Deterministic Tool Engine.")

        st.markdown(f"[📘 Open FastAPI Swagger Docs]({client.base_url}/docs)")

    render_hero(health_data)

    tab_ai, tab_explore, tab_rail, tab_studio, tab_arch = st.tabs(
        [
            "🧭 AI Trip Concierge",
            "🗺️ Explore Sri Lanka",
            "🚆 Rail & Weather Hub",
            "🛠️ Live Data Studio",
            "🏗️ Architecture & API",
        ]
    )

    with tab_ai:
        render_concierge_tab(client, active_traveler, agent_mode)
    with tab_explore:
        render_explorer_tab(client)
    with tab_rail:
        render_rail_weather_tab(client)
    with tab_studio:
        render_studio_tab(client)
    with tab_arch:
        render_architecture_tab(client, health_data)


if __name__ == "__main__":
    main()
