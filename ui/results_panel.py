"""
ui/results_panel.py — Google Maps-inspired route cards and detail tabs.
"""

import streamlit as st
import pandas as pd
from config import ROUTE_COLORS


def _render_analysis_confidence(data: dict):
    """Render a confidence badge for an AI analysis result."""
    conf = data.get("confidence_pct")
    rationale = data.get("confidence_rationale", "")
    if conf is not None:
        conf_cls = "conf-high" if conf >= 75 else ("conf-medium" if conf >= 50 else "conf-low")
        st.markdown(
            f'<div class="reasoning-confidence-row">'
            f'<span class="sim-conf-badge {conf_cls}">AI Confidence: {conf}%</span>'
            f'<span class="reasoning-conf-rationale">{rationale}</span>'
            f'</div>',
            unsafe_allow_html=True,
        )


def render_route_cards():
    """Google Maps-style horizontal route summary cards."""
    routes = st.session_state.routes
    if not routes:
        return

    sev = st.session_state.get("severity", {})

    # KPI row
    shortest = min(r["distance_m"] for r in routes)
    fastest = min(r.get("eta_minutes", 999) for r in routes)
    sev_score = sev.get("severity_score", "")
    sev_label = sev.get("severity_label", "")

    sev_class = "sev-low"
    if sev_score and isinstance(sev_score, (int, float)):
        if sev_score >= 8:
            sev_class = "sev-critical"
        elif sev_score >= 6:
            sev_class = "sev-high"
        elif sev_score >= 4:
            sev_class = "sev-medium"

    # Confidence from severity assessment
    sev_conf = sev.get("confidence_pct", "")
    sev_conf_rationale = sev.get("confidence_rationale", "")
    sev_reason = sev.get("reason", "")
    conf_badge = ""
    if sev_conf:
        conf_cls = "conf-high" if sev_conf >= 75 else ("conf-medium" if sev_conf >= 50 else "conf-low")
        conf_badge = f'<span class="sim-conf-badge {conf_cls}" title="{sev_conf_rationale}">Confidence: {sev_conf}%</span>'

    st.markdown(
        f'<div class="gm-kpi-row">'
        f'<div class="gm-kpi"><div class="gm-kpi-value">{len(routes)}</div><div class="gm-kpi-label">Routes</div></div>'
        f'<div class="gm-kpi"><div class="gm-kpi-value">{fastest} min</div><div class="gm-kpi-label">Fastest ETA</div></div>'
        f'<div class="gm-kpi"><div class="gm-kpi-value">{shortest} m</div><div class="gm-kpi-label">Shortest</div></div>'
        f'<div class="gm-kpi"><div class="gm-kpi-value"><span class="sev-badge {sev_class}">{sev_score}/10 {sev_label}</span></div><div class="gm-kpi-label">Severity</div></div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    # Severity reasoning card
    if sev_reason or conf_badge:
        st.markdown(
            f'<div class="reasoning-card">'
            f'<div class="reasoning-card-header">'
            f'<span class="reasoning-card-title">🧠 AI Severity Assessment</span>'
            f'{conf_badge}'
            f'</div>'
            f'<div class="reasoning-card-body">'
            f'<div class="reasoning-why"><strong>Reason:</strong> {sev_reason}</div>'
            f'</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    # Show reasoning chain in expander
    sev_chain = sev.get("reasoning_chain", [])
    if sev_chain:
        with st.expander("🔍 View AI Reasoning Steps (Severity)", expanded=False):
            for step in sev_chain:
                st.markdown(f'<div class="reasoning-step">{step}</div>', unsafe_allow_html=True)

    # Route cards
    cols = st.columns(min(len(routes), 4))
    for i, route in enumerate(routes):
        color = ROUTE_COLORS[i % len(ROUTE_COLORS)]
        eta = route.get("eta_minutes", "?")
        dist = route["distance_m"]
        streets = route.get("street_summary", "Local Roads")

        with cols[i % len(cols)]:
            badge = '<div class="route-badge">Best route</div>' if i == 0 else ""
            st.markdown(
                f'<div class="route-card" style="border-left-color:{color};">'
                f'{badge}'
                f'<div class="route-card-eta">{eta} min</div>'
                f'<div class="route-card-dist">{dist} m</div>'
                f'<div class="route-card-streets">{streets}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )


def render_results_panel(all_set: bool):
    """Render detail tabs below route cards."""
    if st.session_state.routes:
        tab_sim, tab_signals, tab_resources, tab_alerts, tab_congestion, tab_notify, tab_chat = st.tabs(
            [" Simulator", "Signals", "Resources", "Alerts", "Congestion", "Notify", "Chat"])

        with tab_sim:
            _render_simulator_tab()
        with tab_signals:
            _render_signals_tab()
        with tab_resources:
            _render_resources_tab()
        with tab_alerts:
            _render_alerts_tab()
        with tab_congestion:
            _render_congestion_tab()
        with tab_notify:
            _render_notify_tab()
        with tab_chat:
            _render_chat_tab()

    elif not all_set:
        pass # The instructions are in the sidebar waypoint panel, no need for large empty states.


def _render_simulator_tab():
    """Decision Impact Simulator — Before vs After diversion."""
    from config import ROUTE_COLORS

    routes = st.session_state.get("routes", [])
    severity = st.session_state.get("severity", {})
    crash_details = {
        "blocked_street": st.session_state.get("blocked_street", "Unknown"),
        "crash_location": (
            f"{st.session_state.get('crash_lat', 0):.5f}, {st.session_state.get('crash_lng', 0):.5f}"
        ),
        "vehicle_type": st.session_state.get("form_vehicle_type", "Car"),
        "lanes_affected": st.session_state.get("form_lanes_affected", "1"),
        "traffic_density": st.session_state.get("form_traffic_density", "Moderate"),
        "weather": st.session_state.get("form_weather", "Clear"),
        "time": st.session_state.get("form_time", ""),
        "notes": st.session_state.get("form_notes", ""),
    }

    if not routes:
        st.info("Run an incident analysis first to use the Decision Impact Simulator.",
                icon=":material/bolt:")
        return

    st.markdown(
        '<div class="sim-header">'
        '<div class="sim-title"> Decision Impact Simulator</div>'
        '<div class="sim-subtitle">Select a diversion and see what happens if it\'s applied — Before vs After</div>'
        '</div>',
        unsafe_allow_html=True,
    )

    route_options = {
        f"Route {r['rank']}: {r.get('street_summary', 'Unknown')} ({r.get('eta_minutes', '?')} min)": r
        for r in routes
    }
    selected_label = st.selectbox(
        "Choose diversion to simulate",
        list(route_options.keys()),
        key="sim_route_select",
    )
    selected_route = route_options[selected_label]

    sim_key = f"sim_result_{selected_route.get('rank', 0)}"
    if "sim_results" not in st.session_state:
        st.session_state.sim_results = {}

    run_btn = st.button(
        "▶ Run Simulation",
        type="primary",
        use_container_width=False,
        key="sim_run_btn",
        icon=":material/play_circle:",
    )

    if run_btn:
        with st.spinner("Simulating diversion impact..."):
            from services.llm_agent import simulate_diversion
            result = simulate_diversion(crash_details, severity, selected_route, routes)
        st.session_state.sim_results[sim_key] = result

    sim = st.session_state.sim_results.get(sim_key)

    if sim and "error" not in sim:
        before = sim.get("before", {})
        after = sim.get("after", {})
        congestion_reduction = sim.get("congestion_reduction_pct", 0)
        time_saved = sim.get("time_saved_minutes", 0)
        vehicles_rerouted = sim.get("vehicles_rerouted_pct", 0)
        impact_statement = sim.get("impact_statement", "")
        confidence = sim.get("confidence", "Medium")
        caveats = sim.get("caveats", "")
        diversion_name = sim.get("diversion_name", selected_label)

        conf_class = {"High": "conf-high", "Medium": "conf-medium", "Low": "conf-low"}.get(confidence, "conf-medium")

        # Impact Statement banner
        st.markdown(
            f'<div class="sim-impact-banner">'
            f'<span class="sim-impact-icon">⚡</span>'
            f'<div class="sim-impact-text">{impact_statement}</div>'
            f'<span class="sim-conf-badge {conf_class}">Confidence: {confidence}</span>'
            f'</div>',
            unsafe_allow_html=True,
        )

        # Big reduction metrics
        m1, m2, m3 = st.columns(3)
        with m1:
            st.markdown(
                f'<div class="sim-big-metric green">'
                f'<div class="sim-big-value">↓ {congestion_reduction}%</div>'
                f'<div class="sim-big-label">Congestion Reduction</div>'
                f'</div>',
                unsafe_allow_html=True,
            )
        with m2:
            st.markdown(
                f'<div class="sim-big-metric blue">'
                f'<div class="sim-big-value">{time_saved} min</div>'
                f'<div class="sim-big-label">Time Saved per Commuter</div>'
                f'</div>',
                unsafe_allow_html=True,
            )
        with m3:
            st.markdown(
                f'<div class="sim-big-metric amber">'
                f'<div class="sim-big-value">{vehicles_rerouted}%</div>'
                f'<div class="sim-big-label">Vehicles Rerouted</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

        st.markdown('<div style="height:1rem"></div>', unsafe_allow_html=True)

        # Before vs After comparison table
        col_before, col_sep, col_after = st.columns([5, 1, 5])
        with col_before:
            st.markdown(
                '<div class="sim-panel before-panel">'
                '<div class="sim-panel-header">🔴 BEFORE — No Diversion</div>'
                f'<div class="sim-metric-row"><span class="sim-metric-label">Congestion Level</span><span class="sim-metric-val bad">{before.get("congestion_level", "—")}</span></div>'
                f'<div class="sim-metric-row"><span class="sim-metric-label">Avg Speed</span><span class="sim-metric-val bad">{before.get("avg_speed_kmh", "—")} km/h</span></div>'
                f'<div class="sim-metric-row"><span class="sim-metric-label">Queue Length</span><span class="sim-metric-val bad">{before.get("queue_length_m", "—")} m</span></div>'
                f'<div class="sim-metric-row"><span class="sim-metric-label">Expected Delay</span><span class="sim-metric-val bad">{before.get("delay_minutes", "—")} min</span></div>'
                f'<div class="sim-metric-row"><span class="sim-metric-label">Traffic Flow Load</span><span class="sim-metric-val bad">{before.get("traffic_flow_pct", "—")}%</span></div>'
                '</div>',
                unsafe_allow_html=True,
            )
        with col_sep:
            st.markdown(
                '<div class="sim-arrow-col">→</div>',
                unsafe_allow_html=True,
            )
        with col_after:
            st.markdown(
                '<div class="sim-panel after-panel">'
                f'<div class="sim-panel-header">🟢 AFTER — {diversion_name}</div>'
                f'<div class="sim-metric-row"><span class="sim-metric-label">Congestion Level</span><span class="sim-metric-val good">{after.get("congestion_level", "—")}</span></div>'
                f'<div class="sim-metric-row"><span class="sim-metric-label">Avg Speed</span><span class="sim-metric-val good">{after.get("avg_speed_kmh", "—")} km/h</span></div>'
                f'<div class="sim-metric-row"><span class="sim-metric-label">Queue Length</span><span class="sim-metric-val good">{after.get("queue_length_m", "—")} m</span></div>'
                f'<div class="sim-metric-row"><span class="sim-metric-label">Expected Delay</span><span class="sim-metric-val good">{after.get("delay_minutes", "—")} min</span></div>'
                f'<div class="sim-metric-row"><span class="sim-metric-label">Traffic Flow Load</span><span class="sim-metric-val good">{after.get("traffic_flow_pct", "—")}%</span></div>'
                '</div>',
                unsafe_allow_html=True,
            )

        if caveats:
            st.caption(f"ℹ️ {caveats}")

    elif sim and "error" in sim:
        st.warning(f"Simulation error: {sim['error']}")
    else:
        st.markdown(
            '<div class="sim-placeholder">'
            '<div class="sim-placeholder-icon">🎯</div>'
            '<div class="sim-placeholder-text">Select a diversion route above and click <b>Run Simulation</b></div>'
            '<div class="sim-placeholder-hint">The AI will predict: Before vs After traffic flow, congestion reduction %, and time saved</div>'
            '</div>',
            unsafe_allow_html=True,
        )


def _render_signals_tab():
    a = st.session_state.analysis
    if a and isinstance(a, dict) and "signal_retiming" in a and a["signal_retiming"]:
        # Show analysis confidence
        _render_analysis_confidence(a)

        rows = []
        for s in a["signal_retiming"]:
            rows.append({
                "Intersection": s.get("intersection", "—"),
                "Current Phase": s.get("current_phase", "—"),
                "Recommended": s.get("recommended_phase", "—"),
                "Why This Change": s.get("reason", "—"),
            })
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

        # Clearance estimate with reason
        clearance = a.get("estimated_clearance_minutes")
        clearance_reason = a.get("clearance_reason", "")
        if clearance:
            reason_html = f'<div class="reasoning-why">{clearance_reason}</div>' if clearance_reason else ""
            st.markdown(
                f'<div class="reasoning-card">'
                f'<div class="reasoning-card-header">'
                f'<span class="reasoning-card-title">⏱️ Estimated Clearance: {clearance} minutes</span>'
                f'</div>'
                f'<div class="reasoning-card-body">{reason_html}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

        # Show reasoning chain
        chain = a.get("reasoning_chain", [])
        if chain:
            with st.expander("🔍 View AI Reasoning Steps (Analysis)", expanded=False):
                for step in chain:
                    st.markdown(f'<div class="reasoning-step">{step}</div>', unsafe_allow_html=True)
    elif a and isinstance(a, dict) and "error" in a:
        st.warning(f"AI Error: {a['error']}")
    else:
        st.info("Signal data will appear after analysis.")


def _render_resources_tab():
    dispatch = st.session_state.get("dispatch")
    if dispatch and isinstance(dispatch, dict) and "resources" in dispatch:
        # Show dispatch confidence
        _render_analysis_confidence(dispatch)

        for res in dispatch["resources"]:
            icon = res.get("icon", "")
            rtype = res.get("type", "Unknown")
            priority = res.get("priority", "Medium")
            count = res.get("count", 1)
            reason = res.get("reason", "")

            with st.container(border=True):
                left, right = st.columns([4, 1])
                left.markdown(f"{icon} **{rtype}** x{count}")
                left.markdown(
                    f'<div class="reasoning-why-inline">💡 <em>{reason}</em></div>',
                    unsafe_allow_html=True,
                )
                right.markdown(
                    f'<span class="priority-pill priority-{priority}">{priority}</span>',
                    unsafe_allow_html=True,
                )

        coord_notes = dispatch.get("coordination_notes", "")
        if coord_notes:
            st.info(coord_notes, icon=":material/assignment:")

        # Show reasoning chain
        chain = dispatch.get("reasoning_chain", [])
        if chain:
            with st.expander("🔍 View AI Reasoning Steps (Dispatch)", expanded=False):
                for step in chain:
                    st.markdown(f'<div class="reasoning-step">{step}</div>', unsafe_allow_html=True)
    elif dispatch and isinstance(dispatch, dict) and "error" in dispatch:
        st.warning(f"Dispatch AI: {dispatch['error']}")
    else:
        st.info("Resource dispatch info will appear after analysis.")


def _render_alerts_tab():
    a = st.session_state.analysis
    if a and isinstance(a, dict) and "public_alerts" in a:
        alerts = a["public_alerts"]
        for label, key, icon in [
            ("VMS Sign", "vms_text", ":material/tv:"),
            ("Radio", "radio_script", ":material/radio:"),
            ("Social Media", "social_media", ":material/share:"),
        ]:
            with st.expander(f"{label}", icon=icon):
                st.write(alerts.get(key, "—"))
    elif a and isinstance(a, dict) and "error" in a:
        st.warning(f"AI Error: {a['error']}")
    else:
        st.info("Alert drafts will appear after analysis.")


def _render_congestion_tab():
    congestion = st.session_state.get("congestion")
    if congestion and isinstance(congestion, dict) and "affected_areas" in congestion:
        # Show congestion confidence
        _render_analysis_confidence(congestion)

        c1, c2, c3 = st.columns(3)
        c1.metric("Duration", f"{congestion.get('predicted_congestion_duration_minutes', '?')} min")
        c2.metric("Peak Window", congestion.get("peak_congestion_window", "N/A"))
        c3.metric("Level", congestion.get("congestion_level", "N/A"))

        advice = congestion.get("advice", "")
        if advice:
            st.info(advice)

        for area in congestion.get("affected_areas", []):
            with st.container(border=True):
                st.markdown(f"**{area.get('area', '')}**")
                reason = area.get("reason", "")
                reason_html = f'<div class="reasoning-why-inline">💡 <em>{reason}</em></div>' if reason else ""
                st.markdown(
                    f"Impact: {area.get('impact', '')}  \n"
                    f"Alternative: {area.get('alternative', '')}",
                )
                if reason_html:
                    st.markdown(reason_html, unsafe_allow_html=True)

        # Show reasoning chain
        chain = congestion.get("reasoning_chain", [])
        if chain:
            with st.expander("🔍 View AI Reasoning Steps (Congestion)", expanded=False):
                for step in chain:
                    st.markdown(f'<div class="reasoning-step">{step}</div>', unsafe_allow_html=True)
    elif congestion and isinstance(congestion, dict) and "error" in congestion:
        st.warning(f"Congestion AI: {congestion['error']}")
    else:
        st.info("AI congestion prediction will appear after analysis.")


def _render_notify_tab():
    from services.notifications import send_whatsapp, send_sms

    default_msg = ""
    a = st.session_state.get("analysis")
    if a and isinstance(a, dict) and "public_alerts" in a:
        default_msg = a["public_alerts"].get("social_media", "")
    if not default_msg:
        default_msg = st.session_state.get("incident_context", "Traffic incident reported.")

    if not st.session_state.get("analysis"):
        st.info("Notifications available after analysis.")
        return

    with st.form("notify_form"):
        channel = st.radio("Channel", ["WhatsApp", "SMS", "Both"],
                           horizontal=True)
        recipients = st.text_area(
            "Recipient phone numbers",
            placeholder="+919876543210\n+919876543211",
            help="One number per line with country code",
            height=80,
        )
        message = st.text_area("Message", value=default_msg, height=120)
        send_btn = st.form_submit_button("Send", type="primary",
                                         icon=":material/send:", use_container_width=True)

    if send_btn:
        numbers = [n.strip() for n in recipients.strip().splitlines() if n.strip()]
        if not numbers:
            st.warning("Enter at least one phone number.")
            return
        if not message.strip():
            st.warning("Message cannot be empty.")
            return

        ch = {"WhatsApp": "whatsapp", "SMS": "sms", "Both": "both"}[channel]
        with st.spinner("Sending..."):
            try:
                results = []
                if ch in ("whatsapp", "both"):
                    results += [{"channel": "whatsapp", **r} for r in send_whatsapp(numbers, message)]
                if ch in ("sms", "both"):
                    results += [{"channel": "sms", **r} for r in send_sms(numbers, message)]
                for r in results:
                    if "error" in r:
                        st.error(f"{r.get('channel', '')} to {r.get('number', '?')}: {r['error']}")
                    else:
                        st.success(f"{r.get('channel', '')} to {r.get('number', '?')}: {r.get('status', 'sent')}")
            except Exception as e:
                st.error(f"Notification error: {e}")


def _render_chat_tab():
    a = st.session_state.analysis
    if not a or (isinstance(a, dict) and "error" in a):
        st.info("Chat available after successful analysis.")
        return

    incident_id = st.session_state.get("incident_id")
    if not incident_id:
        st.info("Chat available after analysis.")
        return

    for msg in st.session_state.chat_history:
        role = "user" if msg["role"] == "user" else "assistant"
        with st.chat_message(role):
            st.write(msg["content"])

    user_q = st.chat_input("Ask about the incident...")
    if user_q:
        st.session_state.chat_history.append({"role": "user", "content": user_q})
        with st.spinner("Thinking..."):
            from services.llm_agent import chat_query
            try:
                context = st.session_state.get("incident_context", "")
                reply = chat_query(st.session_state.chat_history[:-1], context, user_q)
            except Exception as e:
                reply = f"Error: {e}"
        st.session_state.chat_history.append({"role": "assistant", "content": reply})
        st.rerun()
