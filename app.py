import matplotlib.pyplot as plt
import streamlit.components.v1 as components
import time
from memory_manager import MemoryManager  # You must implement or import this
import re
import streamlit as st

st.set_page_config(layout="wide")
st.title("🧠 Virtual Memory Management Simulator")

# Scroll position preservation
scroll_script = """
<script>
window.addEventListener("beforeunload", function () {
    localStorage.setItem("scrollY", window.scrollY);
});
window.addEventListener("load", function () {
    const y = localStorage.getItem("scrollY");
    if (y) window.scrollTo(0, parseInt(y));
});
</script>
"""
components.html(scroll_script, height=0)

# Sidebar
with st.sidebar:
    st.header("Configuration")
    reference_string_input = st.text_input("🔢 Process Id's (space-separated integers)")
    algorithm = st.selectbox("⚙ Page Replacement Algorithm", ["FIFO", "LRU", "Optimal"])
    frame_count = st.slider("🗂 Number of Frames", 1, 10, 3)
    use_tlb = st.checkbox("🧮 Enable TLB")
    use_segmentation = st.checkbox("📦 Enable Segmentation")
    use_step_mode = st.checkbox("🦶 Step-by-Step Mode")
    auto_play = st.checkbox("⏩ Auto Play")
    animation_speed_ms = st.slider("🐢 Speed (ms)", 10, 10000, 3000, 10)
    simulate = st.button("▶ Run Simulation")

def validate_process_ids(process_ids):
    pattern = r'^\d{1,3}$'
    return all(re.match(pattern, pid) for pid in process_ids)

# Run simulation
if simulate:
    if not reference_string_input or not reference_string_input.strip():
        st.error("❌ Please enter the Reference String before running the simulation.")
    else:
        process_ids = reference_string_input.strip().split()
        if not validate_process_ids(process_ids):
            st.error("❌ All Process IDs must be between 1 and 3 digits!")
        else:
            try:
                reference_string = list(map(int, process_ids))
                manager = MemoryManager(frame_count)
                result, page_faults, page_table_steps = manager.simulate(
                    reference_string, algorithm, use_tlb, use_segmentation
                )

                st.session_state.step_index = 1
                st.session_state.page_table_steps = page_table_steps
                st.session_state.ref_string = reference_string
                st.session_state.frame_count = frame_count
                st.session_state.result = result
                st.session_state.page_faults = page_faults
                st.session_state.manager = manager

            except ValueError:
                st.error("❌ Invalid input! Please enter space-separated integers.")

# Session state setup
if "step_index" not in st.session_state:
    st.session_state.step_index = 1
if "page_table_steps" not in st.session_state:
    st.session_state.page_table_steps = []
if "ref_string" not in st.session_state:
    st.session_state.ref_string = []
if "frame_count" not in st.session_state:
    st.session_state.frame_count = 0

# Display results
if st.session_state.page_table_steps:
    result = st.session_state.result
    page_faults = st.session_state.page_faults
    manager = st.session_state.manager
    reference_string = st.session_state.ref_string
    page_table_steps = st.session_state.page_table_steps
    frame_count = st.session_state.frame_count
    step_index = st.session_state.step_index

    col1, col2 = st.columns([2, 1])

    with col1:
        st.subheader("📄 Page Table Evolution")

        prev_frame = []
        shown_steps = step_index if use_step_mode else len(page_table_steps)

        html = """
        <style>
        @keyframes slideIn {
            from { transform: translateY(-20px); opacity: 0; }
            to { transform: translateY(0); opacity: 1; }
        }
        .frame-box {
            border: 1px solid black;
            width: 50px;
            height: 40px;
            margin: 2px auto;
            line-height: 40px;
            font-weight: bold;
            text-align: center;
            color: white;
        }
        .animated-in {
            background-color: #4CAF50;
            animation: slideIn 0.5s ease-out;
        }
        .replaced-page {
            background-color: #FF4B4B;
        }
        .default-box {
            background-color: #6c757d;
        }
        .ref-box {
            border: 1px solid #444;
            padding: 4px 8px;
            margin: 2px;
            color: white;
            background-color: #007bff;
            display: inline-block;
            font-weight: bold;
        }
        .fade-out {
            opacity: 0.3;
        }
        .step-block {
            display: inline-block;
            vertical-align: top;
            margin-right: 30px;
        }
        .scrollable-container {
    width: 100%;
    overflow-x: scroll;
    white-space: nowrap;
    margin-top: 20px;
    scrollbar-width: none; /* Firefox */
    -ms-overflow-style: none;  /* IE 10+ */
}
.scrollable-container::-webkit-scrollbar {
    display: none; /* Chrome, Safari, Edge */
}

        </style>
        <div id="scroll-anchor">
        """

        html += "<div class='scrollable-container'>"

        html += "<div class='step-block'>"
        html += "<div><div style='text-align:center'><b style='color:red;'>Step 0</b></div><div>"
        for _ in range(frame_count):
            html += "<div class='frame-box default-box'></div>"
        html += "</div></div></div>"

        for i in range(shown_steps):
            current = page_table_steps[i]
            filled = current.copy()
            while len(filled) < frame_count:
                filled.insert(0, "")

            added = [p for p in current if p not in prev_frame]
            removed = [p for p in prev_frame if p not in current]

            html += "<div class='step-block'>"
            html += f"<div><div style='text-align:center'><b style='color:red;'>Step {i+1}</b></div><div>"

            for val in filled:
                if val == "":
                    classes = "frame-box default-box"
                elif val in added:
                    classes = "frame-box animated-in"
                elif val in removed:
                    classes = "frame-box replaced-page"
                else:
                    classes = "frame-box default-box"
                html += f"<div class='{classes}'>{val}</div>"

            html += "</div></div>"

            html += "<div><div style='text-align:center'><b style='color: red;'>Remaining Ref</b></div>"
            html += "<div style='display:flex;gap:5px;flex-wrap:wrap;'>"
            for j, r in enumerate(reference_string[i+1:]):
                fade = " fade-out" if j == 0 and use_step_mode else ""
                html += f"<div class='ref-box{fade}'>{r}</div>"
            html += "</div></div></div>"

            prev_frame = current

        html += """
        <a id="bottom"></a>
        <script>
        setTimeout(() => {
            const el = document.getElementById("bottom");
            if (el) el.scrollIntoView({ behavior: "smooth", block: "end" });
        }, 150);
        </script>
        </div>
        """

        components.html(html, height=260, scrolling=True)

        if use_step_mode and step_index < len(page_table_steps):
            if auto_play:
                time.sleep(animation_speed_ms / 1000.0)
                st.session_state.step_index += 1
                st.rerun()
            else:
                if st.button("➡ Next Step", key="next_btn", use_container_width=True):
                    st.session_state.step_index += 1

    with col2:
        st.subheader("📋 Simulation Output")
        st.text_area("", result, height=300)