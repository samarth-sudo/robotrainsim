"""
Lovable RoboForge - Isaac Lab Edition
Multi-Camera Visualization, Real-time Metrics, Episode Replay
"""

import streamlit as st
import requests
import json
import time
import os
from typing import Dict, Any, Optional
import base64
from PIL import Image
import io
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Page configuration
st.set_page_config(
    page_title="Lovable RoboForge - Isaac Lab",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        background: linear-gradient(90deg, #1f77b4 0%, #ff6b6b 50%, #4caf50 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        text-align: center;
        color: #666;
        margin-bottom: 1.5rem;
        font-size: 1.1rem;
    }
    .chat-message {
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
    }
    .user-message {
        background-color: #e3f2fd;
        border-left: 4px solid #1976d2;
    }
    .assistant-message {
        background-color: #f5f5f5;
        border-left: 4px solid #4caf50;
    }
    .metric-card {
        background-color: #ffffff;
        padding: 1rem;
        border-radius: 0.5rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        margin-bottom: 0.5rem;
    }
    .camera-view {
        border: 2px solid #ddd;
        border-radius: 0.5rem;
        padding: 0.5rem;
        background: #000;
        margin-bottom: 1rem;
    }
    .camera-label {
        color: #4caf50;
        font-weight: bold;
        font-size: 0.9rem;
        margin-bottom: 0.5rem;
    }
    .stButton>button {
        width: 100%;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "config" not in st.session_state:
    st.session_state.config = None
if "training_active" not in st.session_state:
    st.session_state.training_active = False
if "training_result" not in st.session_state:
    st.session_state.training_result = None
if "preview_frames" not in st.session_state:
    st.session_state.preview_frames = []
if "selected_episode" not in st.session_state:
    st.session_state.selected_episode = None
if "current_view" not in st.session_state:
    st.session_state.current_view = "external"

# Lightning AI Configuration
# TODO: Replace with your Lightning AI Studio URL after deployment
LIGHTNING_API_URL = os.environ.get("LIGHTNING_API_URL", "http://localhost:8000")

# Check Lightning AI connection
try:
    response = requests.get(f"{LIGHTNING_API_URL}/", timeout=5)
    lightning_connected = response.status_code == 200
except Exception as e:
    lightning_connected = False

# Header
st.markdown('<div class="main-header">🤖 Lovable RoboForge - Isaac Lab Edition</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">GPU-Accelerated Robot Training • Multi-Camera Visualization • Isaac Lab Powered</div>', unsafe_allow_html=True)

# Main tabs
main_tab1, main_tab2 = st.tabs(["🎓 Training Dashboard", "📊 Advanced Visualization"])

with main_tab1:
    # Four-column layout
    col1, col2, col3, col4 = st.columns([1, 1, 1.2, 1], gap="medium")

    # ===== COLUMN 1: Chat Interface =====
    with col1:
        st.subheader("💬 Chat")

        # Quick start with more options
        st.markdown("**Quick Start:**")
        col_a, col_b = st.columns(2)

        with col_a:
            if st.button("🦾 Picker", use_container_width=True):
                st.session_state.quick_prompt = "Build a 6-DOF robot arm with gripper to pick red cubes"
            if st.button("🦿 Walker", use_container_width=True):
                st.session_state.quick_prompt = "Create a quadruped robot that can walk on flat terrain"

        with col_b:
            if st.button("🏭 Sorter", use_container_width=True):
                st.session_state.quick_prompt = "Create a 4-DOF SCARA arm to sort colored blocks"
            if st.button("🤸 Humanoid", use_container_width=True):
                st.session_state.quick_prompt = "Build a humanoid robot that can walk and balance"

        st.markdown("---")

        # Display chat (scrollable)
        chat_container = st.container(height=400)
        with chat_container:
            for msg in st.session_state.messages:
                role_class = "user-message" if msg["role"] == "user" else "assistant-message"
                role_icon = "👤" if msg["role"] == "user" else "🤖"
                st.markdown(
                    f'<div class="chat-message {role_class}">'
                    f'<strong>{role_icon} {msg["role"].capitalize()}</strong><br>'
                    f'{msg["content"]}'
                    f'</div>',
                    unsafe_allow_html=True
                )

        # Chat input
        prompt = st.chat_input("Describe your robot...")

        if "quick_prompt" in st.session_state:
            prompt = st.session_state.quick_prompt
            del st.session_state.quick_prompt

        if prompt:
            st.session_state.messages.append({"role": "user", "content": prompt})

            if lightning_connected:
                with st.spinner("🤖 Generating robot configuration..."):
                    try:
                        response_api = requests.post(
                            f"{LIGHTNING_API_URL}/generate_config",
                            json={"prompt": prompt, "provider": "anthropic"},
                            timeout=60
                        )
                        response_api.raise_for_status()
                        config = response_api.json()
                        st.session_state.config = config

                        response = f"""✨ **Robot Created!**

**{config.get('name', 'Robot')}**
- Type: {config.get('robot_type', 'manipulator').title()}
- DOF: {config.get('dof', 6)} joints
- Gripper: {'✅' if config.get('gripper', False) else '❌'}
- Task: {config.get('task', 'Unknown')}
- Environment: Isaac Lab

Ready to train! 🚀"""
                        st.session_state.messages.append({"role": "assistant", "content": response})
                    except Exception as e:
                        st.session_state.messages.append({"role": "assistant", "content": f"❌ Error: {str(e)}"})

            st.rerun()

    # ===== COLUMN 2: Config & Training =====
    with col2:
        st.subheader("⚙️ Configuration")

        if st.session_state.config:
            # Show robot type badge
            robot_type = st.session_state.config.get('robot_type', 'manipulator')
            type_emoji = {"manipulator": "🦾", "quadruped": "🦿", "humanoid": "🤸", "mobile_manipulator": "🤖"}
            st.markdown(f"**Robot Type:** {type_emoji.get(robot_type, '🤖')} {robot_type.title()}")

            with st.expander("📝 View/Edit Config", expanded=False):
                config_str = json.dumps(st.session_state.config, indent=2)
                st.code(config_str, language="json")

            st.markdown("**Training Parameters**")

            timesteps = st.slider("Training Steps", 10000, 500000, 100000, 10000)

            col_v1, col_v2 = st.columns(2)
            with col_v1:
                enable_streaming = st.checkbox("📡 Stream Frames", value=True)
            with col_v2:
                enable_recording = st.checkbox("💾 Record Episodes", value=True)

            st.markdown("---")

            # Training buttons
            if st.button("🚀 Start Training", type="primary", disabled=st.session_state.training_active, use_container_width=True):
                if lightning_connected:
                    st.session_state.training_active = True

                    with st.spinner(f"🎓 Training on L40S GPU... ({timesteps:,} steps)"):
                        try:
                            response_api = requests.post(
                                f"{LIGHTNING_API_URL}/train",
                                json={
                                    "config": st.session_state.config,
                                    "timesteps": timesteps,
                                    "enable_streaming": enable_streaming,
                                    "enable_recording": enable_recording
                                },
                                timeout=7200  # 2 hour timeout for training
                            )
                            response_api.raise_for_status()
                            result = response_api.json()

                            st.session_state.training_result = result
                            st.session_state.preview_frames = result.get("preview_frames", [])
                            st.session_state.training_active = False

                            success_rate = result.get('success_rate', 0)
                            st.session_state.messages.append({
                                "role": "assistant",
                                "content": f"""🎉 **Training Complete!**

**Environment:** {result.get('environment', 'Unknown')}
**Performance:**
- Mean Reward: {result['mean_reward']:.2f} ± {result['std_reward']:.2f}
- Success Rate: {success_rate:.1%}
- Episodes: {result.get('num_episodes_trained', 0)}

**Captured:**
- Total Frames: {result.get('total_frames_captured', 0)}

Ready for deployment! 📦"""
                            })

                            st.rerun()

                        except Exception as e:
                            st.error(f"❌ Error: {e}")
                            st.session_state.training_active = False

            if st.button("🛑 Stop", disabled=not st.session_state.training_active, use_container_width=True):
                st.session_state.training_active = False

        else:
            st.info("👈 Create a robot config via chat first!")

    # ===== COLUMN 3: Live Visualization (ENHANCED) =====
    with col3:
        st.subheader("🎥 Live Visualization")

        if st.session_state.training_active:
            st.info("🎬 Training in progress on Isaac Lab...")

            # Placeholder for live frames
            frame_placeholder = st.empty()

            with st.spinner("Waiting for frames from GPU..."):
                time.sleep(0.5)

        elif st.session_state.preview_frames:
            st.success(f"✅ {len(st.session_state.preview_frames)} frames captured")

            # Camera view selector
            view_tabs = st.tabs(["📹 External View", "📊 Metrics"])

            with view_tabs[0]:
                # Display latest frames
                for idx, frame_data in enumerate(st.session_state.preview_frames[-3:]):
                    if 'cameras' in frame_data and 'external' in frame_data['cameras']:
                        cam_data = frame_data['cameras']['external']

                        # Decode base64 image
                        try:
                            img_bytes = base64.b64decode(cam_data['data'])
                            img = Image.open(io.BytesIO(img_bytes))

                            st.markdown(f'<div class="camera-label">Frame #{cam_data.get("frame_number", idx)}</div>', unsafe_allow_html=True)
                            st.image(img, use_container_width=True)

                            # Show metadata below image
                            if 'metadata' in frame_data:
                                meta = frame_data['metadata']
                                col_m1, col_m2, col_m3 = st.columns(3)
                                with col_m1:
                                    st.metric("Step", f"{meta.get('step', 0):,}")
                                with col_m2:
                                    st.metric("Episode", meta.get('episode', 0))
                                with col_m3:
                                    st.metric("Reward", f"{meta.get('reward', 0):.2f}")

                        except Exception as e:
                            st.error(f"Error decoding frame: {e}")

            with view_tabs[1]:
                # Show training metrics from latest frame
                if st.session_state.preview_frames:
                    latest = st.session_state.preview_frames[-1]

                    if 'metadata' in latest:
                        meta = latest['metadata']
                        col_met1, col_met2 = st.columns(2)

                        with col_met1:
                            st.metric(
                                "Mean Reward (Last 10)",
                                f"{meta.get('mean_reward', 0):.2f}",
                                delta=None
                            )
                            st.metric(
                                "Current Reward",
                                f"{meta.get('reward', 0):.2f}"
                            )

                        with col_met2:
                            st.metric(
                                "Success Rate",
                                f"{meta.get('success_rate', 0):.1%}"
                            )
                            st.metric(
                                "Episodes",
                                meta.get('episode', 0)
                            )

                    if 'stats' in latest:
                        stats = latest['stats']
                        st.markdown("**Stream Performance**")
                        col_st1, col_st2 = st.columns(2)
                        with col_st1:
                            st.metric("Frames Sent", stats.get('frames_sent', 0))
                        with col_st2:
                            st.metric("Avg FPS", f"{stats.get('average_fps', 0):.0f}")

        elif st.session_state.training_result:
            st.success("✅ Training complete!")

            result = st.session_state.training_result

            # Display final metrics
            col_r1, col_r2, col_r3 = st.columns(3)
            with col_r1:
                st.metric("Mean Reward", f"{result['mean_reward']:.2f}")
            with col_r2:
                st.metric("Std Reward", f"{result['std_reward']:.2f}")
            with col_r3:
                st.metric("Success Rate", f"{result.get('success_rate', 0):.1%}")

        else:
            st.info("📊 Visualization will appear during training")
            st.markdown("""
            **Features:**
            - 🎮 Real-time external camera view
            - 📈 Live training metrics
            - 🎯 Success rate tracking
            - 📹 Episode recording
            """)

    # ===== COLUMN 4: Deployment & Replay =====
    with col4:
        st.subheader("📦 Deployment")

        if st.session_state.training_result:
            model_name = st.session_state.config['name'].lower().replace(' ', '_')

            st.markdown("**Generate Packages**")

            package_type = st.selectbox(
                "Package Type",
                ["Both (ROS2 + Standalone)", "ROS2 Only", "Standalone Only"],
                key="pkg_type"
            )

            type_map = {
                "Both (ROS2 + Standalone)": "both",
                "ROS2 Only": "ros2",
                "Standalone Only": "standalone"
            }

            if st.button("🎁 Generate Package", type="primary", use_container_width=True):
                st.info("📦 Deployment package generation coming soon!")

            st.markdown("---")

            # Model download
            if st.button("⬇️ Download Model Only", use_container_width=True):
                try:
                    response_api = requests.get(
                        f"{LIGHTNING_API_URL}/models/{model_name}/download",
                        timeout=120,
                        stream=True
                    )
                    response_api.raise_for_status()
                    model_data = response_api.content

                    st.download_button(
                        label="💾 Save Model (.zip)",
                        data=model_data,
                        file_name=f"{model_name}_policy.zip",
                        mime="application/zip",
                        use_container_width=True
                    )
                except Exception as e:
                    st.error(f"❌ Error: {e}")

            st.markdown("---")
            st.markdown("**📼 Episode Replays**")

            # List recorded episodes
            if lightning_connected:
                try:
                    response_api = requests.get(f"{LIGHTNING_API_URL}/episodes", timeout=30)
                    response_api.raise_for_status()
                    episodes = response_api.json()

                    if episodes:
                        st.success(f"Found {len(episodes)} episodes")

                        for idx, ep in enumerate(episodes[:5]):
                            if st.button(f"▶️ Episode {idx}", key=f"play_{idx}", use_container_width=True):
                                st.session_state.selected_episode = idx

                        # Show selected episode
                        if st.session_state.selected_episode is not None:
                            with st.expander("📹 Video Player", expanded=True):
                                try:
                                    response_api = requests.get(
                                        f"{LIGHTNING_API_URL}/episodes/{st.session_state.selected_episode}/video",
                                        timeout=60
                                    )
                                    response_api.raise_for_status()
                                    video_data = response_api.content
                                    st.video(video_data)
                                except Exception as e:
                                    st.error(f"Video error: {e}")

                    else:
                        st.info("No episodes yet")

                except Exception as e:
                    st.warning(f"Could not load: {e}")

        else:
            st.info("📦 Train a model first")

# ===== ADVANCED VISUALIZATION TAB =====
with main_tab2:
    st.subheader("📊 Advanced Metrics & Performance Graphs")

    if st.session_state.training_result:
        result = st.session_state.training_result

        # Create performance graph
        col_graph1, col_graph2 = st.columns(2)

        with col_graph1:
            st.markdown("**Training Summary**")

            # Create gauge chart for success rate
            success_rate = result.get('success_rate', 0) * 100

            fig = go.Figure(go.Indicator(
                mode="gauge+number+delta",
                value=success_rate,
                domain={'x': [0, 1], 'y': [0, 1]},
                title={'text': "Success Rate (%)"},
                delta={'reference': 50},
                gauge={
                    'axis': {'range': [None, 100]},
                    'bar': {'color': "darkgreen"},
                    'steps': [
                        {'range': [0, 50], 'color': "lightgray"},
                        {'range': [50, 75], 'color': "lightyellow"},
                        {'range': [75, 100], 'color': "lightgreen"}
                    ],
                    'threshold': {
                        'line': {'color': "red", 'width': 4},
                        'thickness': 0.75,
                        'value': 90
                    }
                }
            ))

            st.plotly_chart(fig, use_container_width=True)

        with col_graph2:
            st.markdown("**Reward Distribution**")

            # Create reward visualization
            mean_reward = result.get('mean_reward', 0)
            std_reward = result.get('std_reward', 0)

            fig = go.Figure()

            fig.add_trace(go.Bar(
                x=['Mean Reward', 'Std Deviation'],
                y=[mean_reward, std_reward],
                marker_color=['#4caf50', '#ff6b6b']
            ))

            fig.update_layout(
                yaxis_title="Value",
                showlegend=False,
                height=300
            )

            st.plotly_chart(fig, use_container_width=True)

        # Training details
        st.markdown("---")
        st.markdown("**Training Details**")

        col_det1, col_det2, col_det3, col_det4 = st.columns(4)

        with col_det1:
            st.metric("Total Steps", f"{result.get('training_timesteps', 0):,}")

        with col_det2:
            st.metric("Episodes Trained", result.get('num_episodes_trained', 0))

        with col_det3:
            st.metric("Frames Captured", result.get('total_frames_captured', 0))

        with col_det4:
            st.metric("Eval Episodes", result.get('n_eval_episodes', 0))

        # Environment info
        st.markdown("---")
        st.markdown("**Environment Information**")
        st.code(result.get('environment', 'Unknown'), language=None)

    else:
        st.info("📊 Complete training to see advanced metrics")

        st.markdown("""
        **Available After Training:**
        - 📈 Success rate gauge
        - 📊 Reward distribution
        - 🎯 Training performance metrics
        - 🔍 Environment details
        """)

# Footer
st.markdown("---")
col_f1, col_f2, col_f3 = st.columns([1, 2, 1])
with col_f2:
    st.markdown(
        '<div style="text-align: center; color: #666; font-size: 0.9rem;">'
        '🤖 Lovable RoboForge - Isaac Lab Edition | '
        'Powered by NVIDIA Isaac Sim, Lightning AI, Stable-Baselines3 | '
        'Version 3.0'
        '</div>',
        unsafe_allow_html=True
    )

# Sidebar
with st.sidebar:
    st.title("⚙️ Settings")

    llm_provider = st.selectbox("LLM Provider", ["anthropic", "openai"], key="llm_provider")

    st.info("🖥️ Using Lightning AI L40S GPU")

    st.markdown("---")
    st.markdown("**Isaac Lab Environments:**")
    st.code("""
• Isaac-Lift-Cube-Franka-v0
• Isaac-Reach-Franka-v0
• Isaac-Stack-Cube-Franka-v0
• Isaac-Velocity-Flat-Unitree-A1-v0
• Isaac-Humanoid-v0
""", language=None)

    st.markdown("---")

    if lightning_connected:
        st.success("✅ Lightning AI Connected")
        st.text(f"📡 {LIGHTNING_API_URL}")

        if st.button("🔄 Refresh Models"):
            try:
                response_api = requests.get(f"{LIGHTNING_API_URL}/models", timeout=30)
                response_api.raise_for_status()
                models = response_api.json()
                st.write(f"Found {len(models)} models")
                for m in models:
                    st.text(f"- {m['name']}")
            except Exception as e:
                st.error(f"Error: {e}")

        if st.button("🏥 Health Check"):
            try:
                response_api = requests.get(f"{LIGHTNING_API_URL}/", timeout=10)
                response_api.raise_for_status()
                health = response_api.json()
                st.success(f"✅ Status: {health['status']}")
                st.json(health)
            except Exception as e:
                st.error(f"Error: {e}")
    else:
        st.error("❌ Lightning AI Not Connected")
        st.code(f"Set LIGHTNING_API_URL environment variable\n\nCurrent: {LIGHTNING_API_URL}")
        st.markdown("Deploy to Lightning AI first! See LIGHTNING_SETUP.md")
