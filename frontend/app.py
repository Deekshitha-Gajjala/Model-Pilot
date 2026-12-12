import os

import httpx
import pandas as pd
import plotly.express as px
import streamlit as st

from frontend.api_client import get_backend_url

BACKEND_URL = get_backend_url()

st.set_page_config(
    page_title="ModelPilot",
    page_icon="MP",
    layout="wide",
)

st.markdown(
    """
    <style>
    .stApp { background: #0b1020; }
    section[data-testid="stSidebar"] { background: #10172a; }
    .metric-card {
        padding: 1rem;
        border: 1px solid #23304d;
        border-radius: 12px;
        background: #111827;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def api_get(path: str, params: dict | None = None):
    try:
        with httpx.Client(timeout=20.0) as client:
            response = client.get(f"{BACKEND_URL}{path}", params=params)
            response.raise_for_status()
            return response.json()
    except httpx.HTTPError as exc:
        st.error(f"Could not reach the ModelPilot backend: {exc}")
        return None


def api_post(path: str, payload: dict):
    try:
        with httpx.Client(timeout=30.0) as client:
            response = client.post(f"{BACKEND_URL}{path}", json=payload)
            response.raise_for_status()
            return response.json()
    except httpx.HTTPError as exc:
        st.error(f"Request failed: {exc}")
        return None


st.sidebar.title("ModelPilot")
st.sidebar.caption("Intelligent LLMOps & Agent Evaluation")
page = st.sidebar.radio(
    "Navigate",
    ["Overview", "Model Router", "Agent Evaluation", "LLMOps Monitoring"],
)


if page == "Overview":
    st.title("Overview")
    data = api_get("/api/monitoring/overview")
    if data is not None:
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total AI requests", data["total_ai_requests"])
        col2.metric("Successful", data["successful_requests"])
        col3.metric("Failed", data["failed_requests"])
        col4.metric("Average latency", f"{data['average_latency_ms']:.2f} ms")

        col5, col6, col7 = st.columns(3)
        col5.metric("Total tokens", data["total_tokens"])
        col6.metric("Estimated cost", f"${data['estimated_api_cost']:.6f}")
        col7.metric("Evaluation score", f"{data['evaluation_score']:.2f}%")

        st.subheader("Recent executions")
        recent = data["recent_executions"]
        if recent:
            st.dataframe(pd.DataFrame(recent), use_container_width=True)
        else:
            st.info("No execution history yet. Run the model router or agent to begin.")


elif page == "Model Router":
    st.title("Intelligent Model Router")
    query = st.text_area(
        "User query",
        placeholder="Ask a simple question or a complex engineering prompt...",
        max_chars=2000,
    )
    if st.button("Route query", type="primary"):
        if not query.strip():
            st.warning("Enter a query first.")
        else:
            data = api_post("/api/router/route", {"query": query})
            if data:
                col1, col2, col3 = st.columns(3)
                col1.metric("Complexity", data["category"])
                col2.metric("Selected model", data["selected_model"])
                col3.metric("Response time", f"{data['latency_ms']:.2f} ms")

                st.caption(data["explanation"])
                st.subheader("AI response")
                st.write(data["response"] or "No response was returned.")

                col4, col5, col6 = st.columns(3)
                col4.metric("Input tokens", data["input_tokens"])
                col5.metric("Output tokens", data["output_tokens"])
                col6.metric("Estimated cost", f"${data['estimated_cost']:.6f}")

    st.subheader("Routing history")
    history = api_get("/api/router/history")
    if history:
        st.dataframe(pd.DataFrame(history), use_container_width=True)
    elif history == []:
        st.info("No routing requests have been recorded.")


elif page == "Agent Evaluation":
    st.title("AI Agent Evaluation")

    task = st.text_input(
        "Agent task",
        placeholder="Calculate 12 * 4",
    )
    if st.button("Execute task"):
        if not task.strip():
            st.warning("Enter an agent task.")
        else:
            data = api_post("/api/agent/execute", {"task": task})
            if data:
                st.success("Agent execution completed" if data["task_completed"] else "Agent execution failed")
                st.write(f"Selected tool: `{data['selected_tool']}`")
                st.write(f"Final answer: {data['final_answer'] or 'No answer'}")
                if data["error_category"]:
                    st.caption(f"Error category: {data['error_category']}")

    st.subheader("Evaluation suite")
    suite = st.selectbox("Select suite", ["core"])
    if st.button("Run evaluation", type="primary"):
        data = api_post("/api/evaluation/run", {"suite": suite})
        if data:
            metrics = data["metrics"]
            col1, col2, col3 = st.columns(3)
            col1.metric("Overall score", f"{metrics['overall_score']:.2f}%")
            col2.metric("Task completion", f"{metrics['task_completion_rate']:.2f}%")
            col3.metric("Tool accuracy", f"{metrics['tool_selection_accuracy']:.2f}%")

            st.subheader("Expected versus actual")
            st.dataframe(pd.DataFrame(data["results"]), use_container_width=True)

            st.subheader("Failed test cases")
            if data["failed_cases"]:
                st.dataframe(pd.DataFrame(data["failed_cases"]), use_container_width=True)
            else:
                st.success("No failed test cases.")

    st.subheader("Evaluation history")
    history = api_get("/api/evaluation/results")
    if history:
        st.dataframe(pd.DataFrame(history), use_container_width=True)
    elif history == []:
        st.info("No evaluation runs have been recorded.")


else:
    st.title("LLMOps Monitoring")
    col1, col2 = st.columns(2)
    start = col1.date_input("Start date")
    end = col2.date_input("End date")

    params = {}
    if start:
        params["start"] = start.isoformat()
    if end:
        params["end"] = end.isoformat()

    usage = api_get("/api/monitoring/usage", params)
    costs = api_get("/api/monitoring/costs", params)
    latency = api_get("/api/monitoring/latency", params)
    overview = api_get("/api/monitoring/overview", params)

    if overview is not None:
        col1, col2, col3 = st.columns(3)
        col1.metric("Total requests", overview["total_ai_requests"])
        col2.metric("Failed requests", overview["failed_requests"])
        col3.metric("Average latency", f"{overview['average_latency_ms']:.2f} ms")

    if usage and usage["models"]:
        model_usage = pd.DataFrame(usage["models"])
        st.subheader("Model usage")
        st.plotly_chart(
            px.bar(model_usage, x="model", y="requests", title="Requests by model"),
            use_container_width=True,
        )
        st.plotly_chart(
            px.bar(model_usage, x="model", y=["input_tokens", "output_tokens"], title="Token consumption"),
            use_container_width=True,
        )
    else:
        st.info("No model usage recorded for the selected date range.")

    if costs and costs["by_model"]:
        st.subheader("Estimated cost")
        st.plotly_chart(
            px.bar(pd.DataFrame(costs["by_model"]), x="model", y="estimated_cost", title="Cost by model"),
            use_container_width=True,
        )
    else:
        st.info("No cost data available for the selected date range.")

    if latency and latency["by_model"]:
        st.subheader("Latency")
        st.plotly_chart(
            px.bar(pd.DataFrame(latency["by_model"]), x="model", y="average_latency_ms", title="Average latency by model"),
            use_container_width=True,
        )
    else:
        st.info("No latency data available for the selected date range.")

    st.subheader("Request history")
    if overview is not None:
        recent = overview["recent_executions"]
        if recent:
            st.dataframe(pd.DataFrame(recent), use_container_width=True)
        else:
            st.info("No request history available.")
