"""
Lovable RoboForge - Streamlit UI
Multi-panel chat interface with HD simulation visualization
"""

import streamlit as st
import modal
import json
import time
from typing import Dict, Any, Optional

# Page configuration
st.set_page_config(
    page_title="Lovable RoboForge",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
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

# Connect to Modal app
try:
    modal_app = modal.App.lookup("lovable-roboforge", create_if_missing=False)
    modal_connected = True
except Exception as e:
    modal_connected = False
    st.error(f"⚠️ Modal app not deployed yet. Run: `modal deploy modal_app.py`")

# Header
st.markdown('<div class="main-header">🤖 Lovable RoboForge</div>', unsafe_allow_html=True)
st.markdown("**Train robots through natural language conversation with real-time HD visualization**")
st.markdown("---")

# Three-column layout
col1, col2, col3 = st.columns([1, 1.5, 1], gap="medium")

# ===== LEFT COLUMN: Chat Interface =====
with col1:
    st.subheader("💬 Chat")

    # Quick start buttons
    st.markdown("**Quick Start:**")
    col_a, col_b = st.columns(2)

    with col_a:
        if st.button("🦾 6-DOF Picker", use_container_width=True):
            st.session_state.quick_prompt = "Build a 6-DOF robot arm with gripper to pick red cubes"

    with col_b:
        if st.button("🏭 4-DOF Sorter", use_container_width=True):
            st.session_state.quick_prompt = "Create a 4-DOF SCARA arm to sort colored blocks"

    # Display chat history
    chat_container = st.container()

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
    prompt = st.chat_input("Describe your robot task...")

    # Handle quick prompt
    if "quick_prompt" in st.session_state:
        prompt = st.session_state.quick_prompt
        del st.session_state.quick_prompt

    if prompt:
        # Add user message
        st.session_state.messages.append({
            "role": "user",
            "content": prompt
        })

        # Generate config using Modal
        if modal_connected:
            with st.spinner("🤖 Generating robot configuration..."):
                try:
                    # Call Modal function
                    generate_fn = modal_app.lookup("generate_robot_config")
                    config = generate_fn.remote(prompt, provider="openai")

                    st.session_state.config = config

                    # Add assistant response
                    response = f"""✨ **Robot Created!**

**Name:** {config.get('name', 'Unknown')}
**DOF:** {config.get('dof', 0)} joints
**Gripper:** {'Yes' if config.get('gripper', False) else 'No'}
**Task:** {config.get('task', 'Unknown')}
**Objects:** {', '.join(config.get('objects', []))}

Configuration is ready! You can review it in the center panel and start training when ready. 🚀"""

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": response
                    })

                except Exception as e:
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": f"❌ Error generating config: {str(e)}"
                    })
        else:
            st.session_state.messages.append({
                "role": "assistant",
                "content": "⚠️ Modal app not connected. Please deploy first."
            })

        st.rerun()

# ===== CENTER COLUMN: Configuration & Controls =====
with col2:
    st.subheader("⚙️ Configuration & Training")

    if st.session_state.config:
        # Configuration tabs
        tab1, tab2 = st.tabs(["📝 Config JSON", "🎛️ Visual Editor"])

        with tab1:
            # Editable JSON
            config_str = json.dumps(st.session_state.config, indent=2)
            edited_config_str = st.text_area(
                "Edit Configuration",
                value=config_str,
                height=300,
                help="You can manually edit the robot configuration here"
            )

            if st.button("💾 Save Config Changes"):
                try:
                    st.session_state.config = json.loads(edited_config_str)
                    st.success("✅ Configuration updated!")
                except json.JSONDecodeError as e:
                    st.error(f"❌ Invalid JSON: {e}")

        with tab2:
            # Visual config editor
            st.markdown("**Robot Parameters**")

            col_x, col_y = st.columns(2)
            with col_x:
                dof = st.number_input("DOF (Joints)", min_value=2, max_value=12,
                                     value=st.session_state.config.get('dof', 6))
            with col_y:
                gripper = st.checkbox("Gripper",
                                     value=st.session_state.config.get('gripper', True))

            task = st.selectbox("Task Type",
                               ["pick_and_place", "sorting", "assembly", "reaching"],
                               index=0)

            st.markdown("**Rewards**")
            rewards = st.session_state.config.get('rewards', {})

            col_r1, col_r2 = st.columns(2)
            with col_r1:
                grasp_reward = st.number_input("Grasp Success",
                                               value=rewards.get('grasp_success', 5.0))
            with col_r2:
                place_reward = st.number_input("Place Success",
                                               value=rewards.get('place_success', 10.0))

            # Update config with visual editor changes
            st.session_state.config['dof'] = dof
            st.session_state.config['gripper'] = gripper
            st.session_state.config['task'] = task
            st.session_state.config['rewards']['grasp_success'] = grasp_reward
            st.session_state.config['rewards']['place_success'] = place_reward

        st.markdown("---")

        # Training Controls
        st.markdown("**🎓 Training Controls**")

        timesteps = st.slider(
            "Training Steps",
            min_value=10000,
            max_value=500000,
            value=100000,
            step=10000,
            help="More steps = better performance but longer training time"
        )

        enable_viz = st.checkbox("Enable Real-Time Visualization (30 FPS)", value=True,
                                help="Live HD video stream of training")

        col_btn1, col_btn2 = st.columns(2)

        with col_btn1:
            if st.button("🚀 Start Training", type="primary", disabled=st.session_state.training_active):
                if modal_connected:
                    st.session_state.training_active = True

                    with st.spinner(f"🎓 Training on Modal GPU... ({timesteps:,} steps)"):
                        try:
                            # Call Modal training function
                            train_fn = modal_app.lookup("train_robot_on_gpu")
                            result = train_fn.remote(
                                st.session_state.config,
                                timesteps=timesteps,
                                enable_rendering=enable_viz,
                                render_fps=30
                            )

                            st.session_state.training_result = result
                            st.session_state.training_active = False

                            # Add success message to chat
                            st.session_state.messages.append({
                                "role": "assistant",
                                "content": f"""🎉 **Training Complete!**

**Mean Reward:** {result['mean_reward']:.2f} ± {result['std_reward']:.2f}
**Episodes:** {result['n_eval_episodes']}
**Model:** {result['model_path']}

Your robot is ready for deployment! 📦"""
                            })

                            st.rerun()

                        except Exception as e:
                            st.error(f"❌ Training failed: {e}")
                            st.session_state.training_active = False

        with col_btn2:
            if st.button("🛑 Stop Training", disabled=not st.session_state.training_active):
                st.session_state.training_active = False
                st.warning("Training stopped by user")

    else:
        st.info("👈 Start by chatting to create a robot configuration!")

        # Show example
        with st.expander("💡 Example Prompts"):
            st.markdown("""
            Try these example prompts:

            - "Build a 6-DOF robot arm with gripper to pick red cubes and place them in a box"
            - "Create a 4-DOF SCARA arm to sort colored blocks by color"
            - "Design a 7-DOF humanoid arm for assembly tasks"
            - "Make a simple 3-DOF arm to reach target positions"
            """)

# ===== RIGHT COLUMN: Visualization & Metrics =====
with col3:
    st.subheader("📊 Visualization")

    if st.session_state.training_active:
        st.info("🎥 Live simulation feed will appear here during training...")

        # Placeholder for live visualization
        viz_placeholder = st.empty()

        # Live metrics
        st.markdown("**Live Metrics**")
        col_m1, col_m2 = st.columns(2)

        with col_m1:
            st.metric("Current Step", "0", help="Training progress")
            st.metric("FPS", "30", help="Rendering frame rate")

        with col_m2:
            st.metric("GPU Util", "0%", help="GPU utilization")
            st.metric("Reward", "0.0", help="Current episode reward")

    elif st.session_state.training_result:
        st.success("✅ Training completed successfully!")

        # Display results
        result = st.session_state.training_result

        col_r1, col_r2 = st.columns(2)

        with col_r1:
            st.metric("Mean Reward", f"{result['mean_reward']:.2f}")
            st.metric("Std Reward", f"{result['std_reward']:.2f}")

        with col_r2:
            st.metric("Episodes", result['n_eval_episodes'])
            st.metric("Timesteps", f"{result['training_timesteps']:,}")

        st.markdown("---")

        # Download section
        st.markdown("**📦 Download Model**")

        if st.button("⬇️ Download Trained Model", type="primary", use_container_width=True):
            if modal_connected:
                try:
                    model_name = st.session_state.config['name'].lower().replace(' ', '_')
                    download_fn = modal_app.lookup("download_model")
                    model_data = download_fn.remote(model_name)

                    st.download_button(
                        label="💾 Save Model (.zip)",
                        data=model_data,
                        file_name=f"{model_name}_policy.zip",
                        mime="application/zip"
                    )

                except Exception as e:
                    st.error(f"❌ Download failed: {e}")

        # Generate deployment package button
        if st.button("📦 Generate Deployment Package", use_container_width=True):
            st.info("🚧 Deployment package generation coming soon!")

    else:
        st.info("📊 Metrics and visualization will appear here during training")

        # Show some help info
        with st.expander("ℹ️ What you'll see"):
            st.markdown("""
            **During Training:**
            - 🎥 Live 30 FPS HD simulation
            - 👁️ Robot POV camera with CV overlay
            - 📈 Real-time metrics and graphs

            **After Training:**
            - 📊 Performance statistics
            - 💾 Download trained model
            - 📦 Generate deployment packages
            """)

# Footer
st.markdown("---")
st.markdown(
    '<div style="text-align: center; color: #666; font-size: 0.9rem;">'
    '🤖 Lovable RoboForge | Powered by Modal, MuJoCo, and Stable-Baselines3 | '
    '<a href="https://github.com" target="_blank">GitHub</a> | '
    '<a href="#" target="_blank">Docs</a>'
    '</div>',
    unsafe_allow_html=True
)

# Sidebar (minimal, collapsed by default)
with st.sidebar:
    st.title("⚙️ Settings")

    st.markdown("**LLM Provider**")
    llm_provider = st.selectbox("Select Provider", ["openai", "anthropic"])

    st.markdown("**GPU Type**")
    gpu_type = st.selectbox("Select GPU", ["T4 (Recommended)", "A10G (Faster)"])

    st.markdown("**Debug Mode**")
    debug_mode = st.checkbox("Enable Debug Logging")

    if debug_mode and modal_connected:
        st.markdown("**Modal Connection**")
        st.success("✅ Connected to Modal")

        if st.button("🔄 Refresh Models"):
            try:
                list_fn = modal_app.lookup("list_trained_models")
                models = list_fn.remote()
                st.write(f"Found {len(models)} trained models")
                for model in models:
                    st.text(f"- {model['name']}")
            except Exception as e:
                st.error(f"Error: {e}")
