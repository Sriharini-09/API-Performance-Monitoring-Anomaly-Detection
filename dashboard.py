import streamlit as st
import requests
import pandas as pd


API_URL = "http://127.0.0.1:8000"


st.set_page_config(
    page_title="API Performance Monitor",
    page_icon="📊",
    layout="wide"
)

st.title("📊 API Performance Monitoring System")
st.caption(
    "Monitor API health, response time, failures and AI troubleshooting."
)


def get_api_data(endpoint):

    try:
        response = requests.get(
            f"{API_URL}/{endpoint}",
            timeout=10
        )

        response.raise_for_status()

        return response.json()

    except requests.exceptions.RequestException as error:

        st.error(f"Backend connection failed: {error}")

        return None


# Get backend data

registered_data = get_api_data("registered-apis")
scheduler_data = get_api_data("scheduler-status")
history_data = get_api_data("history")


# Prepare history data

if history_data:

    if isinstance(history_data, dict):

        history = (
            history_data.get("history")
            or history_data.get("data")
            or []
        )

    else:

        history = history_data

    if isinstance(history, list):

        df = pd.DataFrame(
            history,
            columns=[
                "id",
                "name",
                "url",
                "checked_at",
                "status_code",
                "response_ms",
                "outcome",
                "error"
            ]
        )

    else:

        df = pd.DataFrame()

else:

    df = pd.DataFrame()


# --------------------------------
# Register API
# --------------------------------

st.subheader("➕ Register New API")

with st.form("register_api"):

    api_name = st.text_input("API Name")
    api_url = st.text_input("API URL")

    submitted = st.form_submit_button(
        "Register API",
        use_container_width=True
    )

    if submitted:

        if not api_name or not api_url:

            st.warning("Enter both API name and URL.")

        else:

            try:

                response = requests.post(
                    f"{API_URL}/register-api",
                    json={
                        "name": api_name,
                        "url": api_url
                    },
                    timeout=10
                )

                if response.status_code == 409:

                    st.warning(
                        "This API is already registered."
                    )

                else:

                    response.raise_for_status()

                    st.success(
                        "API registered successfully."
                    )

                    st.rerun()

            except requests.exceptions.RequestException as error:

                st.error(
                    f"Registration failed: {error}"
                )


st.divider()


# --------------------------------
# Monitoring Status
# --------------------------------

st.subheader("⚙️ Monitoring Status")

if isinstance(scheduler_data, dict):

    col1, col2, col3 = st.columns(3)

    running = scheduler_data.get(
        "running",
        False
    )

    col1.metric(
        "Scheduler",
        "Running" if running else "Stopped"
    )

    col2.metric(
        "Interval",
        f"{scheduler_data.get('interval_seconds', 60)} sec"
    )

    if isinstance(registered_data, dict):

        registered_count = registered_data.get(
            "total_apis",
            0
        )

    else:

        registered_count = 0

    col3.metric(
        "Registered APIs",
        registered_count
    )

else:

    st.info(
        "Scheduler information unavailable."
    )


st.divider()


# --------------------------------
# Latest API Status
# --------------------------------

st.subheader("🌐 Latest API Status")

if (
    not df.empty
    and "name" in df.columns
    and "checked_at" in df.columns
):

    latest = (
        df.sort_values("checked_at")
        .groupby("name")
        .tail(1)
    )

    for _, row in latest.iterrows():

        st.write(
            f"### {row.get('name', 'Unknown API')}"
        )

        col1, col2, col3, col4 = st.columns(4)

        outcome = row.get(
            "outcome",
            "N/A"
        )

        col1.write(
            f"**Outcome:** {outcome}"
        )

        response_time = row.get(
            "response_ms"
        )

        if pd.notna(response_time):

            try:

                col2.write(
                    f"**Response:** {float(response_time):.2f} ms"
                )

            except (ValueError, TypeError):

                col2.write(
                    "**Response:** N/A"
                )

        else:

            col2.write(
                "**Response:** N/A"
            )

        status_code = row.get(
            "status_code"
        )

        if pd.notna(status_code):

            try:

                col3.write(
                    f"**HTTP:** {int(status_code)}"
                )

            except (ValueError, TypeError):

                col3.write(
                    "**HTTP:** N/A"
                )

        else:

            col3.write(
                "**HTTP:** N/A"
            )

        anomaly = row.get(
            "is_anomaly",
            False
        )

        col4.write(
            f"**Anomaly:** {'Yes' if anomaly else 'No'}"
        )

        error = row.get("error")

        if pd.notna(error) and error:

            st.write(
                f"Error: {error}"
            )

        st.divider()

else:

    st.info(
        "No monitoring data available yet."
    )


# --------------------------------
# Response Time
# --------------------------------

st.subheader("📈 Response Time")

if (
    not df.empty
    and "checked_at" in df.columns
    and "response_ms" in df.columns
    and "name" in df.columns
):

    chart_df = df[
        [
            "checked_at",
            "response_ms",
            "name"
        ]
    ].copy()

    chart_df["response_ms"] = pd.to_numeric(
        chart_df["response_ms"],
        errors="coerce"
    )

    chart_df = chart_df.dropna(
        subset=[
            "checked_at",
            "response_ms"
        ]
    )

    if not chart_df.empty:

        chart_df = chart_df.pivot_table(
            index="checked_at",
            columns="name",
            values="response_ms",
            aggfunc="last"
        )

        st.line_chart(chart_df)

    else:

        st.info(
            "No response time data available."
        )

else:

    st.info(
        "No response time data available."
    )


# --------------------------------
# Monitoring History
# --------------------------------

st.subheader("📋 Monitoring History")

if not df.empty:

    display_df = df.copy()

    if "checked_at" in display_df.columns:

        display_df = display_df.sort_values(
            "checked_at",
            ascending=False
        )

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )

else:

    st.info(
        "No monitoring records found."
    )


# --------------------------------
# Manual API Check
# --------------------------------

st.sidebar.header("🧪 Manual API Check")

manual_name = st.sidebar.text_input(
    "API Name",
    value="JSONPlaceholder"
)

manual_url = st.sidebar.text_input(
    "API URL",
    value="https://jsonplaceholder.typicode.com/posts/1"
)


if st.sidebar.button(
    "Check API",
    use_container_width=True
):

    try:

        response = requests.post(
            f"{API_URL}/monitor",
            json={
                "name": manual_name,
                "url": manual_url
            },
            timeout=30
        )

        response.raise_for_status()

        st.session_state["manual_result"] = (
            response.json()
        )

    except requests.exceptions.RequestException as error:

        st.sidebar.error(
            f"Monitoring failed: {error}"
        )


# --------------------------------
# Manual Result
# --------------------------------

if "manual_result" in st.session_state:

    result = st.session_state["manual_result"]

    st.divider()

    st.subheader(
        "🧪 Manual API Result"
    )

    col1, col2, col3, col4 = st.columns(4)

    status_code = result.get(
        "status_code",
        "N/A"
    )

    col1.metric(
        "HTTP Status",
        status_code
    )

    outcome = result.get(
        "outcome",
        "N/A"
    )

    col2.metric(
        "Outcome",
        outcome
    )

    response_time = result.get(
        "response_ms"
    )

    if response_time is not None:

        try:

            response_display = (
                f"{float(response_time):.2f} ms"
            )

        except (ValueError, TypeError):

            response_display = "N/A"

    else:

        response_display = "N/A"

    col3.metric(
        "Response Time",
        response_display
    )

    col4.metric(
        "Anomaly",
        "Yes" if result.get("is_anomaly") else "No"
    )


    # --------------------------------
    # Rule-based Analysis
    # --------------------------------

    analysis = result.get(
        "analysis",
        {}
    )

    st.subheader(
        "🔍 Troubleshooting Analysis"
    )

    col1, col2 = st.columns(2)

    with col1:

        st.write("**Severity**")

        st.info(
            analysis.get(
                "severity",
                "Unknown"
            )
        )

        st.write("**Problem**")

        st.write(
            analysis.get(
                "problem",
                "No problem information available."
            )
        )

    with col2:

        st.write("**Possible Cause**")

        st.write(
            analysis.get(
                "possible_cause",
                "No cause information available."
            )
        )

        st.write("**Recommendation**")

        st.write(
            analysis.get(
                "recommendation",
                "No recommendation available."
            )
        )


    # --------------------------------
    # Gemini AI Analysis
    # --------------------------------

    ai_analysis = result.get(
        "ai_analysis",
        {}
    )

    st.subheader(
        "🤖 Gemini AI Analysis"
    )

    ai_status = ai_analysis.get(
        "ai_status",
        "unavailable"
    )

    if ai_status == "success":

        st.success(
            "Gemini analysis completed."
        )

        st.write(
            ai_analysis.get(
                "ai_explanation",
                "No AI explanation available."
            )
        )

    elif ai_status == "skipped":

        st.info(
            ai_analysis.get(
                "ai_explanation",
                "No AI analysis required."
            )
        )

    else:

        st.warning(
            ai_analysis.get(
                "ai_explanation",
                "Gemini analysis is currently unavailable."
            )
        )


st.divider()

st.caption(
    "Automatic monitoring runs every 60 seconds. "
    "Monitoring results are stored in SQLite."
)