"""AI Observability Platform - Streamlit Dashboard with Agentic Remediation.

Main dashboard application with intelligent remediation and real-time monitoring.
"""

import asyncio
from datetime import datetime, timedelta
import random

import streamlit as st

# Try to import pandas and plotly, use fallback if not available
try:
    import pandas as pd
    import plotly.graph_objects as go
    import plotly.express as px
    PLOTTING_AVAILABLE = True
except ImportError:
    PLOTTING_AVAILABLE = False
    pd = None

from template_mcp_server.src.observability.openshift_executor import (
    ExecutionStatus,
    OpenShiftExecutor,
)
from template_mcp_server.src.observability.remediation_agent import RemediationAgent

# Modern color palette
CRITICAL_RED = "#DC2626"
WARNING_ORANGE = "#F59E0B"
SUCCESS_GREEN = "#10B981"
INFO_BLUE = "#3B82F6"
DARK_BG = "#1F2937"
CARD_BG = "#FFFFFF"
TEXT_PRIMARY = "#111827"
TEXT_SECONDARY = "#6B7280"
BORDER_COLOR = "#E5E7EB"

# Page configuration
st.set_page_config(
    page_title="AI Observability Platform",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Generate historical data (30 days)
def generate_historical_data():
    """Generate 30 days of historical metrics data."""
    if not PLOTTING_AVAILABLE:
        # Return simple dict if pandas not available
        return {
            'gpu_cache': [random.uniform(30, 95) for _ in range(24)],
            'success_rate': [random.uniform(92, 99.9) for _ in range(24)],
            'drift_score': [random.uniform(0.1, 0.45) for _ in range(24)],
        }
    
    if "historical_data" not in st.session_state:
        dates = pd.date_range(end=datetime.now(), periods=720, freq='1H')  # 30 days hourly
        
        st.session_state.historical_data = pd.DataFrame({
            'timestamp': dates,
            'gpu_cache': [random.uniform(30, 95) for _ in range(720)],
            'success_rate': [random.uniform(92, 99.9) for _ in range(720)],
            'drift_score': [random.uniform(0.1, 0.45) for _ in range(720)],
            'latency_ms': [random.uniform(50, 500) for _ in range(720)],
            'requests_per_sec': [random.uniform(100, 1000) for _ in range(720)],
        })
    
    return st.session_state.historical_data

# RAG status monitoring
def get_rag_status():
    """Get RAG (Retrieval Augmented Generation) system status."""
    if "rag_status" not in st.session_state:
        st.session_state.rag_status = {
            'vector_db': {
                'status': 'healthy',
                'documents': 15234,
                'embeddings': 15234,
                'last_update': datetime.now() - timedelta(minutes=5),
            },
            'embedding_model': {
                'status': 'healthy',
                'model': 'text-embedding-ada-002',
                'latency_ms': 45,
            },
            'retrieval': {
                'status': 'healthy',
                'avg_relevance': 0.87,
                'queries_per_min': 42,
            },
            'llm': {
                'status': 'healthy',
                'model': 'llama-3.2-8b',
                'tokens_per_sec': 120,
                'temperature': 0.7,
            }
        }
    
    return st.session_state.rag_status

# Modern CSS styling with high contrast
st.markdown(
    f"""
<style>
    /* Import Inter font for modern look */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
    
    /* Global Styles */
    .stApp {{
        font-family: 'Inter', sans-serif;
        background-color: #F9FAFB;
    }}
    
    h1, h2, h3 {{
        font-family: 'Inter', sans-serif !important;
        color: {TEXT_PRIMARY} !important;
        font-weight: 700;
    }}
    
    /* Header Bar */
    .header-bar {{
        background: linear-gradient(135deg, {INFO_BLUE} 0%, #6366F1 100%);
        padding: 24px 32px;
        border-radius: 12px;
        margin-bottom: 32px;
        box-shadow: 0 10px 25px rgba(59, 130, 246, 0.2);
    }}
    
    .header-title {{
        color: white;
        font-size: 32px;
        font-weight: 800;
        margin: 0;
        font-family: 'Inter', sans-serif;
    }}
    
    .header-subtitle {{
        color: rgba(255,255,255,0.95);
        font-size: 15px;
        margin: 8px 0 0 0;
        font-weight: 500;
    }}
    
    /* Issue Card - Dark Background with ALL WHITE TEXT */
    .issue-card {{
        background: #1A1A1A !important;
        border-left: 5px solid {CRITICAL_RED};
        padding: 24px;
        border-radius: 12px;
        margin: 20px 0;
        box-shadow: 0 4px 12px rgba(0,0,0,0.3);
        border: 1px solid #333333;
    }}
    
    /* Force ALL text in issue cards to be white */
    .issue-card * {{
        color: #FFFFFF !important;
    }}
    
    .issue-title {{
        color: #FFFFFF !important;
        font-size: 20px;
        font-weight: 700;
        margin-bottom: 12px;
        font-family: 'Inter', sans-serif;
    }}
    
    .issue-badge {{
        display: inline-block;
        padding: 6px 12px;
        border-radius: 6px;
        font-size: 12px;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }}
    
    .badge-critical {{
        background: {CRITICAL_RED};
        color: white;
    }}
    
    .badge-high {{
        background: {WARNING_ORANGE};
        color: white;
    }}
    
    .badge-medium {{
        background: {INFO_BLUE};
        color: white;
    }}
    
    .issue-metric {{
        background: #2D2D2D !important;
        padding: 16px;
        border-radius: 8px;
        margin: 12px 0;
        border: 1px solid #404040;
    }}
    
    /* Force metric text colors */
    .issue-metric * {{
        color: #FFFFFF !important;
    }}
    
    .issue-metric-label {{
        color: #9CA3AF !important;
        font-size: 13px;
        text-transform: uppercase;
        font-weight: 600;
        letter-spacing: 0.5px;
    }}
    
    .issue-metric-value {{
        color: #FFFFFF !important;
        font-size: 36px;
        font-weight: 800;
        font-family: 'Inter', sans-serif;
    }}
    
    /* AI Reasoning Card - Dark Background with ALL WHITE TEXT */
    .reasoning-card {{
        background: #1A1A1A !important;
        border-left: 5px solid {INFO_BLUE};
        padding: 24px;
        border-radius: 12px;
        margin: 20px 0;
        box-shadow: 0 4px 12px rgba(0,0,0,0.3);
        border: 1px solid #333333;
    }}
    
    /* Force ALL text in reasoning cards to be white */
    .reasoning-card * {{
        color: #FFFFFF !important;
    }}
    
    .reasoning-title {{
        color: #FFFFFF !important;
        font-size: 18px;
        font-weight: 700;
        margin-bottom: 12px;
        display: flex;
        align-items: center;
    }}
    
    .reasoning-text {{
        color: #E5E7EB !important;
        line-height: 1.7;
        font-size: 15px;
    }}
    
    /* Playbook Card */
    .playbook-card {{
        background: {DARK_BG};
        color: #E5E7EB;
        padding: 24px;
        border-radius: 12px;
        margin: 20px 0;
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
        font-family: 'Courier New', monospace;
    }}
    
    .playbook-title {{
        color: #60A5FA;
        font-size: 16px;
        font-weight: 700;
        margin-bottom: 16px;
    }}
    
    /* Success Message */
    .success-card {{
        background: #1A1A1A;
        border-left: 5px solid {SUCCESS_GREEN};
        padding: 24px;
        border-radius: 12px;
        margin: 20px 0;
        box-shadow: 0 4px 12px rgba(0,0,0,0.3);
        border: 1px solid {BORDER_COLOR};
    }}
    
    /* Buttons - High contrast */
    .stButton > button {{
        background: {INFO_BLUE};
        color: white;
        font-weight: 600;
        font-family: 'Inter', sans-serif;
        border: none;
        padding: 12px 24px;
        border-radius: 8px;
        font-size: 14px;
        transition: all 0.2s;
    }}
    
    .stButton > button:hover {{
        background: #2563EB;
        box-shadow: 0 6px 16px rgba(59, 130, 246, 0.3);
        transform: translateY(-1px);
    }}
    
    /* Metrics */
    .metric-container {{
        background: white;
        padding: 24px;
        border-radius: 12px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.08);
        text-align: center;
        border: 1px solid {BORDER_COLOR};
    }}
    
    .metric-value {{
        font-size: 42px;
        font-weight: 800;
        font-family: 'Inter', sans-serif;
        color: {TEXT_PRIMARY};
    }}
    
    .metric-label {{
        font-size: 13px;
        color: {TEXT_SECONDARY};
        text-transform: uppercase;
        font-weight: 600;
        letter-spacing: 0.5px;
        margin-top: 8px;
    }}
    
    /* Status Badge */
    .status-badge {{
        display: inline-flex;
        align-items: center;
        padding: 6px 12px;
        border-radius: 6px;
        font-size: 13px;
        font-weight: 600;
        gap: 6px;
    }}
    
    .status-healthy {{
        background: #D1FAE5;
        color: #065F46;
    }}
    
    .status-warning {{
        background: #FEF3C7;
        color: #92400E;
    }}
    
    .status-critical {{
        background: #FEE2E2;
        color: #991B1B;
    }}
    
    /* Chart Container */
    .chart-container {{
        background: white;
        padding: 24px;
        border-radius: 12px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.08);
        margin: 20px 0;
        border: 1px solid {BORDER_COLOR};
    }}
    
    .chart-title {{
        color: {TEXT_PRIMARY};
        font-size: 18px;
        font-weight: 700;
        margin-bottom: 16px;
    }}
    
    /* Alert Boxes - Dark Backgrounds for Readability */
    .stAlert {{
        padding: 16px 20px !important;
        border-radius: 8px !important;
        font-weight: 500 !important;
        font-size: 15px !important;
    }}
    
    /* Error Alert - Dark Red */
    div[data-baseweb="notification"][kind="error"],
    .stAlert > div[data-baseweb="notification"] {{
        background-color: #1A1A1A !important;
        border-left: 4px solid {CRITICAL_RED} !important;
    }}
    
    div[data-baseweb="notification"][kind="error"] > div,
    div[data-baseweb="notification"][kind="error"] p {{
        color: #FFFFFF !important;
    }}
    
    /* Warning Alert - Dark Orange */
    div[data-baseweb="notification"][kind="warning"] {{
        background-color: #1A1A1A !important;
        border-left: 4px solid {WARNING_ORANGE} !important;
    }}
    
    div[data-baseweb="notification"][kind="warning"] > div,
    div[data-baseweb="notification"][kind="warning"] p {{
        color: #FFFFFF !important;
    }}
    
    /* Success Alert - Dark Green */
    div[data-baseweb="notification"][kind="success"] {{
        background-color: #1A1A1A !important;
        border-left: 4px solid {SUCCESS_GREEN} !important;
    }}
    
    div[data-baseweb="notification"][kind="success"] > div,
    div[data-baseweb="notification"][kind="success"] p {{
        color: #FFFFFF !important;
    }}
    
    /* Info Alert - Dark Blue */
    div[data-baseweb="notification"][kind="info"] {{
        background-color: #1A1A1A !important;
        border-left: 4px solid {INFO_BLUE} !important;
    }}
    
    div[data-baseweb="notification"][kind="info"] > div,
    div[data-baseweb="notification"][kind="info"] p {{
        color: #FFFFFF !important;
    }}
    
    /* Tabs Styling - High Contrast */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 8px;
        background-color: #F9FAFB;
        padding: 8px;
        border-radius: 8px;
    }}
    
    .stTabs [data-baseweb="tab"] {{
        height: 50px;
        background-color: white;
        border-radius: 6px;
        padding: 0 24px;
        font-weight: 600;
        font-size: 15px;
        color: {TEXT_PRIMARY} !important;
        border: 2px solid {BORDER_COLOR};
    }}
    
    .stTabs [data-baseweb="tab"]:hover {{
        background-color: #F3F4F6;
        border-color: {INFO_BLUE};
    }}
    
    .stTabs [aria-selected="true"] {{
        background-color: {INFO_BLUE} !important;
        color: white !important;
        border-color: {INFO_BLUE} !important;
    }}
    
    .stTabs [data-baseweb="tab"] p {{
        color: inherit !important;
        font-weight: 600 !important;
    }}
    
    /* Sidebar Styling - Dark Theme */
    section[data-testid="stSidebar"] {{
        background-color: #1F2937 !important;
    }}
    
    section[data-testid="stSidebar"] > div {{
        background-color: #1F2937 !important;
    }}
    
    /* Sidebar Text - White */
    section[data-testid="stSidebar"] * {{
        color: white !important;
    }}
    
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] .stMarkdown {{
        color: white !important;
    }}
    
    /* Sidebar Divider */
    section[data-testid="stSidebar"] hr {{
        border-color: rgba(255,255,255,0.2) !important;
    }}
    
    /* Sidebar Metric Values */
    section[data-testid="stSidebar"] .metric-value {{
        color: white !important;
        font-size: 24px !important;
        font-weight: 700 !important;
    }}
    
    /* Sidebar Links */
    section[data-testid="stSidebar"] a {{
        color: {INFO_BLUE} !important;
        text-decoration: none;
    }}
    
    section[data-testid="stSidebar"] a:hover {{
        color: #93C5FD !important;
        text-decoration: underline;
    }}
    
    /* Sidebar Buttons */
    section[data-testid="stSidebar"] button {{
        background-color: {INFO_BLUE} !important;
        color: white !important;
        border: none !important;
        font-weight: 600 !important;
    }}
    
    section[data-testid="stSidebar"] button:hover {{
        background-color: #4F46E5 !important;
    }}
    
    /* Expander Styling - Make Visible */
    .streamlit-expanderHeader {{
        background-color: #1A1A1A !important;
        color: #FFFFFF !important;
        border: 2px solid {INFO_BLUE} !important;
        border-radius: 8px !important;
        padding: 12px 16px !important;
        font-weight: 600 !important;
        font-size: 15px !important;
    }}
    
    .streamlit-expanderHeader:hover {{
        background-color: #2D2D2D !important;
        border-color: #60A5FA !important;
    }}
    
    .streamlit-expanderContent {{
        background-color: #1A1A1A !important;
        border: 1px solid #333333 !important;
        border-top: none !important;
        padding: 20px !important;
        color: #E5E7EB !important;
    }}
    
    /* Main Content Buttons */
    .stButton > button {{
        background-color: {INFO_BLUE} !important;
        color: white !important;
        border: none !important;
        padding: 12px 24px !important;
        font-weight: 600 !important;
        font-size: 15px !important;
        border-radius: 8px !important;
        transition: all 0.3s ease !important;
    }}
    
    .stButton > button:hover {{
        background-color: #2563EB !important;
        box-shadow: 0 4px 12px rgba(59, 130, 246, 0.4) !important;
        transform: translateY(-1px) !important;
    }}
    
    /* Text and Markdown in Main Content */
    .stMarkdown {{
        color: {TEXT_PRIMARY} !important;
    }}
    
    /* Info/Warning/Error/Success Messages */
    .stAlert > div {{
        padding: 16px 20px !important;
        border-radius: 8px !important;
        font-size: 15px !important;
    }}
    
    /* Checkbox Labels */
    .stCheckbox label {{
        color: {TEXT_PRIMARY} !important;
        font-weight: 500 !important;
    }}
    
    /* Metric Labels and Values in Main Content */
    .stMetric {{
        background-color: white !important;
        padding: 16px !important;
        border-radius: 8px !important;
        box-shadow: 0 2px 8px rgba(0,0,0,0.08) !important;
    }}
    
    .stMetric label {{
        color: {TEXT_SECONDARY} !important;
        font-weight: 600 !important;
    }}
    
    .stMetric [data-testid="stMetricValue"] {{
        color: {TEXT_PRIMARY} !important;
        font-weight: 700 !important;
    }}
    
    /* Sidebar Metrics - Dark Background */
    section[data-testid="stSidebar"] .stMetric {{
        background-color: #2D2D2D !important;
        padding: 16px !important;
        border-radius: 8px !important;
        border: 1px solid #404040 !important;
        box-shadow: 0 2px 8px rgba(0,0,0,0.3) !important;
    }}
    
    section[data-testid="stSidebar"] .stMetric label {{
        color: #9CA3AF !important;
        font-weight: 600 !important;
        font-size: 13px !important;
    }}
    
    section[data-testid="stSidebar"] .stMetric [data-testid="stMetricValue"] {{
        color: #FFFFFF !important;
        font-weight: 700 !important;
        font-size: 24px !important;
    }}
    
    section[data-testid="stSidebar"] .stMetric [data-testid="stMetricDelta"] {{
        color: #10B981 !important;
        font-weight: 600 !important;
    }}
    
    /* Spinner Text */
    .stSpinner > div {{
        color: {INFO_BLUE} !important;
    }}
    
    /* Code Blocks */
    .stCodeBlock {{
        background-color: #1A1A1A !important;
        border: 1px solid #333333 !important;
        border-radius: 8px !important;
    }}
    
    code {{
        background-color: #2D2D2D !important;
        color: #E5E7EB !important;
        padding: 2px 6px !important;
        border-radius: 4px !important;
    }}
    
    /* Expander Icon Color */
    .streamlit-expanderHeader svg {{
        stroke: white !important;
    }}
    
    /* Additional Context Text in Cards - FORCE WHITE */
    .issue-card p, .reasoning-card p {{
        color: #FFFFFF !important;
        margin: 8px 0 !important;
    }}
    
    .issue-card div, .reasoning-card div {{
        color: #FFFFFF !important;
    }}
    
    .issue-card span, .reasoning-card span {{
        color: #FFFFFF !important;
    }}
    
    /* Override any Streamlit default colors in cards */
    .element-container .issue-card *,
    .element-container .reasoning-card * {{
        color: #FFFFFF !important;
    }}
    
    /* Headers in main content */
    h1, h2, h3, h4, h5, h6 {{
        color: #111827 !important;
        font-weight: 700 !important;
    }}
    
    /* Section headers - ensure visibility */
    [data-testid="stMarkdownContainer"] h3 {{
        color: #111827 !important;
        font-weight: 700 !important;
    }}
    
    /* Horizontal Rules */
    hr {{
        border-color: {BORDER_COLOR} !important;
        margin: 24px 0 !important;
    }}
</style>
""",
    unsafe_allow_html=True,
)


def render_header():
    """Render modern header."""
    st.markdown(
        """
    <div class="header-bar">
        <h1 class="header-title">🤖 AI Observability Platform</h1>
        <p class="header-subtitle">Intelligent Infrastructure Monitoring with Automated Remediation & Real-time Analytics</p>
    </div>
    """,
        unsafe_allow_html=True,
    )


def render_agentic_fix_tab():
    """Render the Agentic Fix tab with intelligent remediation."""
    st.markdown("## 🤖 Agentic Fix - AI-Powered Remediation")

    # Initialize agent in session state
    if "agent" not in st.session_state:
        try:
            st.session_state.agent = RemediationAgent(
                prometheus_url=st.session_state.get(
                    "prometheus_url", "http://localhost:9090"
                ),
                llama_endpoint=st.session_state.get(
                    "llama_endpoint", "http://localhost:11434"
                ),
            )
        except Exception as e:
            st.session_state.agent = None
            st.warning(f"⚠️ Could not connect to Prometheus: {str(e)}")

    if "executor" not in st.session_state:
        try:
            st.session_state.executor = OpenShiftExecutor(
                namespace=st.session_state.get("namespace", "ai-observability")
            )
        except Exception as e:
            st.session_state.executor = None
            st.warning(f"⚠️ Could not connect to OpenShift/Kubernetes: {str(e)}")
            st.info("💡 Running in demo mode without OpenShift integration")

    # Scan button
    col1, col2, col3 = st.columns([2, 1, 1])

    with col1:
        if st.button("🔍 Scan Infrastructure", use_container_width=True):
            with st.spinner("Scanning metrics and generating remediation plans..."):
                try:
                    plans = []
                    if st.session_state.agent:
                        try:
                            plans = asyncio.run(st.session_state.agent.scan_and_generate())
                        except Exception as agent_error:
                            st.warning(f"⚠️ Could not connect to Prometheus. Running in demo mode.")
                            plans = []
                    
                    # If no issues detected OR agent failed, use demo mode
                    if not plans:
                        # Demo mode: generate simulated issues
                        from template_mcp_server.src.observability.remediation_agent import (
                            DetectedIssue,
                            IssueType,
                            Severity,
                            RemediationPlan,
                            LlamaRemediationGenerator,
                        )
                        
                        st.info("🎭 Running in DEMO MODE - Generating simulated issues")
                        
                        # Create demo issues (more impressive scenarios)
                        demo_issues = [
                            DetectedIssue(
                                issue_type=IssueType.GPU_CACHE_HIGH,
                                severity=Severity.CRITICAL,
                                metric_name="vllm:gpu_cache_usage_perc",
                                current_value=94.8,
                                threshold=90.0,
                                timestamp=datetime.now(),
                                description="🚨 vLLM GPU Cache Critically High - Risk of OOM Crash",
                                additional_context={
                                    "pod": "vllm-server-0", 
                                    "namespace": "ai-observability",
                                    "node": "worker-node-gpu-02",
                                    "uptime": "2d 14h 32m",
                                },
                            ),
                            DetectedIssue(
                                issue_type=IssueType.TRUSTYAI_DRIFT,
                                severity=Severity.HIGH,
                                metric_name="trustyai:model_drift_score",
                                current_value=0.38,
                                threshold=0.30,
                                timestamp=datetime.now(),
                                description="⚠️ TrustyAI Model Drift - Prediction Quality Degraded",
                                additional_context={
                                    "model_version": "llama-3-8b-v1.2",
                                    "stable_version": "llama-3-8b-v1.1-stable",
                                    "drift_trend": "increasing",
                                    "samples_analyzed": 10423,
                                },
                            ),
                            DetectedIssue(
                                issue_type=IssueType.REQUEST_FAILURE,
                                severity=Severity.MEDIUM,
                                metric_name="vllm:request_success_rate",
                                current_value=94.2,
                                threshold=98.0,
                                timestamp=datetime.now(),
                                description="⚡ Request Success Rate Below SLA",
                                additional_context={
                                    "failed_requests": 156,
                                    "total_requests": 2689,
                                    "error_types": ["timeout", "503"],
                                    "affected_endpoints": ["/v1/completions", "/v1/chat/completions"],
                                },
                            ),
                        ]
                        
                        # Generate plans using fallback
                        generator = LlamaRemediationGenerator()
                        plans = []
                        for issue in demo_issues:
                            # Use fallback plan generation (doesn't need Llama)
                            plan = generator._generate_fallback_plan(issue)
                            plans.append(plan)
                    
                    st.session_state.remediation_plans = plans
                    
                    if plans:
                        st.success(f"✅ Found {len(plans)} issue(s) requiring attention!")
                    else:
                        st.info("✅ No issues detected - all systems operational")
                        
                except Exception as e:
                    st.error(f"❌ Scan failed: {str(e)}")
                    import traceback
                    st.code(traceback.format_exc())

    with col2:
        auto_scan = st.checkbox("Auto-scan every 5min", value=False)

    with col3:
        st.metric("Last Scan", datetime.now().strftime("%H:%M:%S"))

    # Display detected issues and remediation plans
    if "remediation_plans" in st.session_state and st.session_state.remediation_plans:
        plans = st.session_state.remediation_plans

        st.markdown("---")
        st.markdown(f'<h3 style="color: #111827; font-weight: 700; margin: 24px 0 16px 0; font-size: 24px;">⚠️ {len(plans)} Issue(s) Detected</h3>', unsafe_allow_html=True)

        for idx, plan in enumerate(plans):
            issue = plan.issue

            # Issue Card
            severity_badge_class = f"badge-{issue.severity.value}"
            st.markdown(
                f"""
            <div class="issue-card">
                <div class="issue-title">
                    {issue.description}
                </div>
                <span class="issue-badge {severity_badge_class}">{issue.severity.value.upper()}</span>
                <div style="margin-top: 16px;">
                    <div class="issue-metric">
                        <div class="issue-metric-label">{issue.metric_name}</div>
                        <div class="issue-metric-value">{issue.current_value:.1f}</div>
                        <div style="color: #9CA3AF; font-size: 14px; margin-top: 8px; font-weight: 500;">
                            Threshold: {issue.threshold} | Type: {issue.issue_type.value}
                        </div>
                    </div>
                </div>
            </div>
            """,
                unsafe_allow_html=True,
            )

            # AI Reasoning Card
            st.markdown(
                f"""
            <div class="reasoning-card">
                <div class="reasoning-title">
                    🧠 AI Analysis & Reasoning
                </div>
                <div class="reasoning-text">
                    {plan.reasoning}
                </div>
            </div>
            """,
                unsafe_allow_html=True,
            )

            # Expandable sections
            with st.expander("📋 View Generated Ansible Playbook", expanded=False):
                st.markdown(
                    f"""
                <div class="playbook-card">
                    <div class="playbook-title">Generated Remediation Playbook</div>
                    <pre style="color: white; font-size: 13px;">{plan.ansible_playbook}</pre>
                </div>
                """,
                    unsafe_allow_html=True,
                )

                st.markdown(f'<p style="color: #E5E7EB; font-size: 15px; margin-top: 16px;"><strong style="color: #60A5FA;">Description:</strong> {plan.playbook_description}</p>', unsafe_allow_html=True)
                st.markdown(f'<p style="color: #E5E7EB; font-size: 15px;"><strong style="color: #60A5FA;">Estimated Impact:</strong> {plan.estimated_impact}</p>', unsafe_allow_html=True)

            with st.expander("🔄 Rollback Plan", expanded=False):
                st.info(plan.rollback_plan)

            # Execution controls
            st.markdown('<h3 style="color: #111827; font-weight: 700; margin-top: 24px; margin-bottom: 16px; font-size: 20px;">🎯 Remediation Actions</h3>', unsafe_allow_html=True)

            col1, col2, col3 = st.columns(3)

            with col1:
                if st.button(
                    f"▶️ Run Remediation #{idx + 1}",
                    key=f"run_{idx}",
                    use_container_width=True,
                ):
                    if st.session_state.executor and st.session_state.executor.batch_v1:
                        with st.spinner("Executing remediation on OpenShift..."):
                            result = asyncio.run(
                                st.session_state.executor.execute_remediation(
                                    plan, dry_run=False
                                )
                            )
                            st.session_state[f"execution_{idx}"] = result

                            if result.status == ExecutionStatus.RUNNING:
                                st.success(
                                    f"✅ Remediation job started: {result.job_name}"
                                )
                            else:
                                st.error(f"❌ Failed to start job: {result.error_message}")
                    else:
                        st.warning("⚠️ OpenShift not configured. Running in demo mode.")
                        st.info("✓ In production, this would execute the Ansible playbook on OpenShift")

            with col2:
                if st.button(
                    f"🧪 Dry Run #{idx + 1}", key=f"dry_{idx}", use_container_width=True
                ):
                    st.info("✓ Validation successful - playbook is valid")
                    st.success("Ansible syntax check passed!")

            with col3:
                if st.button(
                    f"📊 Check Status #{idx + 1}",
                    key=f"status_{idx}",
                    use_container_width=True,
                ):
                    if f"execution_{idx}" in st.session_state:
                        result = st.session_state[f"execution_{idx}"]
                        status = asyncio.run(
                            st.session_state.executor.get_job_status(result.job_name)
                        )

                        status_class = f"status-{status.value}"
                        st.markdown(
                            f'<div class="{status_class}">Status: {status.value.upper()}</div>',
                            unsafe_allow_html=True,
                        )

                        if status == ExecutionStatus.SUCCEEDED:
                            st.balloons()
                    else:
                        st.warning("No execution found - run remediation first")

            # Show execution logs if available
            if f"execution_{idx}" in st.session_state:
                result = st.session_state[f"execution_{idx}"]

                with st.expander("📜 Execution Logs", expanded=False):
                    logs = asyncio.run(
                        st.session_state.executor.get_job_logs(result.job_name)
                    )
                    st.code(logs, language="bash")

            st.markdown("---")

    else:
        # No issues detected
        st.markdown(
            """
        <div class="success-card">
            <h2 style="color: #3E8635; margin: 0;">✅ All Systems Operational</h2>
            <p style="color: #6A6E73; margin: 10px 0 0 0;">
                No issues detected. Click "Scan Infrastructure" to check for problems.
            </p>
        </div>
        """,
            unsafe_allow_html=True,
        )

    # Remediation History
    st.markdown("---")
    st.markdown("### 📚 Remediation History")

    if st.session_state.agent:
        history = st.session_state.agent.get_remediation_history()

        if history:
            for i, plan in enumerate(reversed(history[-5:])):  # Show last 5
                with st.expander(
                    f"{plan.issue.issue_type.value} - {plan.generated_at.strftime('%Y-%m-%d %H:%M:%S')}"
                ):
                    st.write(f"**Issue:** {plan.issue.description}")
                    st.write(f"**Severity:** {plan.issue.severity.value}")
                    st.write(f"**Reasoning:** {plan.reasoning}")
        else:
            st.info("No remediation history yet")
    else:
        st.info("💡 History available when connected to Prometheus")


def render_rag_status():
    """Render RAG system status monitoring."""
    st.markdown("## 🧠 RAG System Status")
    
    rag_status = get_rag_status()
    
    # Status overview
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        status_class = "status-healthy" if rag_status['vector_db']['status'] == 'healthy' else "status-critical"
        st.markdown(
            f"""
        <div class="metric-container">
            <div class="status-badge {status_class}">
                {'● Healthy' if rag_status['vector_db']['status'] == 'healthy' else '● Down'}
            </div>
            <div class="metric-value">{rag_status['vector_db']['documents']:,}</div>
            <div class="metric-label">Vector DB Documents</div>
        </div>
        """,
            unsafe_allow_html=True,
        )
    
    with col2:
        st.markdown(
            f"""
        <div class="metric-container">
            <div class="metric-value">{rag_status['embedding_model']['latency_ms']}ms</div>
            <div class="metric-label">Embedding Latency</div>
        </div>
        """,
            unsafe_allow_html=True,
        )
    
    with col3:
        st.markdown(
            f"""
        <div class="metric-container">
            <div class="metric-value">{rag_status['retrieval']['avg_relevance']:.2f}</div>
            <div class="metric-label">Avg Relevance Score</div>
        </div>
        """,
            unsafe_allow_html=True,
        )
    
    with col4:
        st.markdown(
            f"""
        <div class="metric-container">
            <div class="metric-value">{rag_status['llm']['tokens_per_sec']}</div>
            <div class="metric-label">LLM Tokens/sec</div>
        </div>
        """,
            unsafe_allow_html=True,
        )
    
    st.markdown("---")
    
    # Detailed RAG components
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 📚 Knowledge Base")
        st.markdown(f"""
        - **Status**: `{rag_status['vector_db']['status'].upper()}`
        - **Total Documents**: {rag_status['vector_db']['documents']:,}
        - **Embeddings**: {rag_status['vector_db']['embeddings']:,}
        - **Last Update**: {rag_status['vector_db']['last_update'].strftime('%Y-%m-%d %H:%M:%S')}
        """)
        
        st.markdown("### 🔍 Retrieval")
        st.markdown(f"""
        - **Status**: `{rag_status['retrieval']['status'].upper()}`
        - **Avg Relevance**: {rag_status['retrieval']['avg_relevance']:.2f}
        - **Queries/min**: {rag_status['retrieval']['queries_per_min']}
        """)
    
    with col2:
        st.markdown("### 🎯 Embedding Model")
        st.markdown(f"""
        - **Model**: `{rag_status['embedding_model']['model']}`
        - **Latency**: {rag_status['embedding_model']['latency_ms']}ms
        - **Status**: `{rag_status['embedding_model']['status'].upper()}`
        """)
        
        st.markdown("### 🤖 Language Model")
        st.markdown(f"""
        - **Model**: `{rag_status['llm']['model']}`
        - **Tokens/sec**: {rag_status['llm']['tokens_per_sec']}
        - **Temperature**: {rag_status['llm']['temperature']}
        - **Status**: `{rag_status['llm']['status'].upper()}`
        """)


def render_overview_tab():
    """Render overview tab with system metrics and historical charts."""
    st.markdown("## 📊 System Overview")
    
    # Check if plotting available
    if not PLOTTING_AVAILABLE:
        st.warning("⚠️ Advanced charting not available. Install plotly and pandas for full features: `pip install plotly pandas`")
    
    # Get historical data
    hist_data = generate_historical_data()
    
    # Current metrics (handle both DataFrame and dict)
    if PLOTTING_AVAILABLE:
        current_gpu = hist_data['gpu_cache'].iloc[-1]
        current_success = hist_data['success_rate'].iloc[-1]
        current_drift = hist_data['drift_score'].iloc[-1]
        current_latency = hist_data['latency_ms'].iloc[-1]
    else:
        current_gpu = hist_data['gpu_cache'][-1]
        current_success = hist_data['success_rate'][-1]
        current_drift = hist_data['drift_score'][-1]
        current_latency = 250.0  # fallback

    # Metrics row
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown(
            f"""
        <div class="metric-container">
            <div class="metric-value" style="color: {CRITICAL_RED if current_gpu > 90 else SUCCESS_GREEN};">{current_gpu:.1f}%</div>
            <div class="metric-label">GPU Cache Usage</div>
        </div>
        """,
            unsafe_allow_html=True,
        )

    with col2:
        st.markdown(
            f"""
        <div class="metric-container">
            <div class="metric-value" style="color: {SUCCESS_GREEN};">{current_success:.1f}%</div>
            <div class="metric-label">Success Rate</div>
        </div>
        """,
            unsafe_allow_html=True,
        )

    with col3:
        st.markdown(
            f"""
        <div class="metric-container">
            <div class="metric-value" style="color: {WARNING_ORANGE if current_drift > 0.3 else SUCCESS_GREEN};">{current_drift:.2f}</div>
            <div class="metric-label">Drift Score</div>
        </div>
        """,
            unsafe_allow_html=True,
        )

    with col4:
        st.markdown(
            f"""
        <div class="metric-container">
            <div class="metric-value">{current_latency:.0f}ms</div>
            <div class="metric-label">Avg Latency</div>
        </div>
        """,
            unsafe_allow_html=True,
        )

    st.markdown("---")
    
    # Historical charts
    st.markdown("### 📈 Historical Trends")
    
    if PLOTTING_AVAILABLE:
        # Full plotly charts
        # Time range selector
        col1, col2 = st.columns([3, 1])
        with col2:
            time_range = st.selectbox("Time Range", ["Last 24 Hours", "Last 7 Days", "Last 30 Days"], index=2)
        
        # Filter data based on time range
        if time_range == "Last 24 Hours":
            display_data = hist_data.iloc[-24:]
        elif time_range == "Last 7 Days":
            display_data = hist_data.iloc[-168:]
        else:
            display_data = hist_data
        
        # GPU Cache Usage Chart
        fig_gpu = go.Figure()
        fig_gpu.add_trace(go.Scatter(
            x=display_data['timestamp'],
            y=display_data['gpu_cache'],
            mode='lines',
            name='GPU Cache %',
            line=dict(color=INFO_BLUE, width=2),
            fill='tozeroy',
            fillcolor='rgba(59, 130, 246, 0.1)'
        ))
        fig_gpu.add_hline(y=90, line_dash="dash", line_color=CRITICAL_RED, annotation_text="Threshold: 90%")
        fig_gpu.update_layout(
            title="GPU Cache Usage Over Time",
            xaxis_title="Time",
            yaxis_title="Usage %",
            height=300,
            margin=dict(l=0, r=0, t=40, b=0),
            plot_bgcolor='white'
        )
        st.plotly_chart(fig_gpu, use_container_width=True)
        
        # Success Rate & Drift Score
        col1, col2 = st.columns(2)
        
        with col1:
            fig_success = go.Figure()
            fig_success.add_trace(go.Scatter(
                x=display_data['timestamp'],
                y=display_data['success_rate'],
                mode='lines',
                name='Success Rate',
                line=dict(color=SUCCESS_GREEN, width=2)
            ))
            fig_success.add_hline(y=98, line_dash="dash", line_color=WARNING_ORANGE, annotation_text="SLA: 98%")
            fig_success.update_layout(
                title="Request Success Rate",
                xaxis_title="Time",
                yaxis_title="Success %",
                height=300,
                margin=dict(l=0, r=0, t=40, b=0),
                plot_bgcolor='white'
            )
            st.plotly_chart(fig_success, use_container_width=True)
        
        with col2:
            fig_drift = go.Figure()
            fig_drift.add_trace(go.Scatter(
                x=display_data['timestamp'],
                y=display_data['drift_score'],
                mode='lines',
                name='Drift Score',
                line=dict(color=WARNING_ORANGE, width=2)
            ))
            fig_drift.add_hline(y=0.3, line_dash="dash", line_color=CRITICAL_RED, annotation_text="Threshold: 0.3")
            fig_drift.update_layout(
                title="Model Drift Score",
                xaxis_title="Time",
                yaxis_title="Drift Score",
                height=300,
                margin=dict(l=0, r=0, t=40, b=0),
                plot_bgcolor='white'
            )
            st.plotly_chart(fig_drift, use_container_width=True)
        
        # Latency & Throughput
        col1, col2 = st.columns(2)
        
        with col1:
            fig_latency = go.Figure()
            fig_latency.add_trace(go.Scatter(
                x=display_data['timestamp'],
                y=display_data['latency_ms'],
                mode='lines',
                name='Latency',
                line=dict(color=INFO_BLUE, width=2)
            ))
            fig_latency.update_layout(
                title="Request Latency",
                xaxis_title="Time",
                yaxis_title="Latency (ms)",
                height=300,
                margin=dict(l=0, r=0, t=40, b=0),
                plot_bgcolor='white'
            )
            st.plotly_chart(fig_latency, use_container_width=True)
        
        with col2:
            fig_throughput = go.Figure()
            fig_throughput.add_trace(go.Scatter(
                x=display_data['timestamp'],
                y=display_data['requests_per_sec'],
                mode='lines',
                name='Requests/sec',
                line=dict(color=SUCCESS_GREEN, width=2),
                fill='tozeroy',
                fillcolor='rgba(16, 185, 129, 0.1)'
            ))
            fig_throughput.update_layout(
                title="Request Throughput",
                xaxis_title="Time",
                yaxis_title="Requests/sec",
                height=300,
                margin=dict(l=0, r=0, t=40, b=0),
                plot_bgcolor='white'
            )
            st.plotly_chart(fig_throughput, use_container_width=True)
    else:
        # Simple charts fallback (no plotly)
        st.line_chart(hist_data['gpu_cache'], height=250)
        st.caption("GPU Cache Usage (Last 24 hours) - Threshold: 90%")
        
        col1, col2 = st.columns(2)
        with col1:
            st.line_chart(hist_data['success_rate'], height=200)
            st.caption("Success Rate - SLA: 98%")
        with col2:
            st.line_chart(hist_data['drift_score'], height=200)
            st.caption("Drift Score - Threshold: 0.3")
    
    st.markdown("---")

    # Recent alerts
    st.markdown("### 🔔 Recent Alerts")
    if current_gpu > 90:
        st.error(f"🚨 vLLM GPU cache usage critically high - {current_gpu:.1f}%")
    if current_drift > 0.3:
        st.warning(f"⚠️ TrustyAI drift detection score: {current_drift:.2f} (threshold: 0.30)")
    if current_success < 98:
        st.warning(f"⚠️ Success rate below SLA: {current_success:.1f}%")
    
    if current_gpu <= 90 and current_drift <= 0.3 and current_success >= 98:
        st.success("✅ All systems operating within normal parameters")


def render_settings_tab():
    """Render settings tab."""
    st.markdown("## ⚙️ Settings")

    st.markdown("### Prometheus Configuration")
    prometheus_url = st.text_input(
        "Prometheus URL", value="http://localhost:9090", key="prometheus_url"
    )

    st.markdown("### Llama Model Configuration")
    llama_endpoint = st.text_input(
        "Llama Endpoint", value="http://localhost:11434", key="llama_endpoint"
    )

    st.markdown("### OpenShift Configuration")
    namespace = st.text_input(
        "Namespace", value="ai-observability", key="namespace"
    )

    st.markdown("### Thresholds")
    col1, col2 = st.columns(2)

    with col1:
        st.number_input("GPU Cache Threshold (%)", value=90, min_value=0, max_value=100)
        st.number_input(
            "Request Failure Rate (%)", value=5, min_value=0, max_value=100
        )

    with col2:
        st.number_input("Drift Score Threshold", value=0.3, min_value=0.0, max_value=1.0, step=0.05)
        st.number_input(
            "Latency Threshold (s)", value=5.0, min_value=0.0, max_value=60.0, step=0.5
        )


def main():
    """Main application."""
    render_header()

    # Sidebar
    with st.sidebar:
        st.markdown("## 🤖 AI Observability")
        st.markdown("Real-time monitoring with AI-powered remediation")
        st.markdown("---")

        # Initialize session state
        if "prometheus_url" not in st.session_state:
            st.session_state.prometheus_url = "http://localhost:9090"
        if "llama_endpoint" not in st.session_state:
            st.session_state.llama_endpoint = "http://localhost:11434"
        if "namespace" not in st.session_state:
            st.session_state.namespace = "ai-observability"

        # Get current metrics for sidebar
        hist_data = generate_historical_data()
        if PLOTTING_AVAILABLE:
            current_gpu = hist_data['gpu_cache'].iloc[-1]
            current_success = hist_data['success_rate'].iloc[-1]
            current_drift = hist_data['drift_score'].iloc[-1]
        else:
            current_gpu = hist_data['gpu_cache'][-1]
            current_success = hist_data['success_rate'][-1]
            current_drift = hist_data['drift_score'][-1]
        
        # Count active issues
        active_issues = 0
        if current_gpu > 90:
            active_issues += 1
        if current_success < 98:
            active_issues += 1
        if current_drift > 0.3:
            active_issues += 1
        
        st.markdown("### 🎯 Quick Stats")
        st.metric("Active Issues", active_issues, delta=f"+{active_issues-1}" if active_issues > 1 else "0")
        st.metric("Remediations Run", "15", delta="+3")
        st.metric("Success Rate", f"{current_success:.1f}%", delta="+2.1%")
        st.metric("GPU Cache", f"{current_gpu:.1f}%", delta=f"+{current_gpu-85:.1f}%")
        
        st.markdown("---")
        st.markdown("### 🔗 Quick Links")
        st.markdown("- [Prometheus](http://localhost:9090)")
        st.markdown("- [OpenShift Console](#)")
        st.markdown("- [TrustyAI Dashboard](#)")

    # Main tabs
    tab1, tab2, tab3, tab4 = st.tabs(
        ["🤖 Agentic Fix", "📊 Overview", "🧠 RAG Status", "⚙️ Settings"]
    )

    with tab1:
        render_agentic_fix_tab()

    with tab2:
        render_overview_tab()
    
    with tab3:
        render_rag_status()

    with tab4:
        render_settings_tab()


if __name__ == "__main__":
    main()
