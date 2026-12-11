import os
import re
import ast
import streamlit as st
import plotly.graph_objects as go

# 1. Dashboard Layout & Cyberpunk Theme
st.set_page_config(page_title="3D Multi-Language Codebase Inspector", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
    .stApp { background-color: #0b0f19; color: #c9d1d9; }
    div[data-testid="stSidebar"] { background-color: #111827; border-right: 1px solid #1f2937; }
    .metric-card { 
        background: linear-gradient(135deg, #111827 0%, #1f2937 100%); 
        padding: 14px; 
        border-radius: 10px; 
        border: 1px solid #374151; 
        text-align: center;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.5);
    }
    .metric-card h3 { margin: 5px 0 0 0; color: #38bdf8; font-size: 22px; }
    .alert-card { background: #3f1216; padding: 12px; border-radius: 8px; border: 1px solid #f85149; color: #fca5a5; margin-bottom: 15px; }
    
    .legend-badge {
        display: inline-block;
        width: 14px;
        height: 14px;
        border-radius: 3px;
        margin-right: 8px;
        vertical-align: middle;
    }
    .legend-item {
        margin-bottom: 8px;
        font-size: 14px;
    }
</style>
""", unsafe_allow_html=True)

st.title("🌆 Universal Multi-Language 3D Code Inspector")
st.caption("Universal Code Analysis • Polyglot Architecture Dependency Mapping • 3D City Visualizer")

# Supported file extensions and syntax mapping
SUPPORTED_EXTENSIONS = {
    '.py': 'python',
    '.js': 'javascript',
    '.jsx': 'javascript',
    '.ts': 'typescript',
    '.tsx': 'typescript',
    '.html': 'html',
    '.css': 'css',
    '.json': 'json',
    '.java': 'java',
    '.cpp': 'cpp',
    '.c': 'c',
    '.h': 'c',
    '.go': 'go',
    '.rs': 'rust',
    '.php': 'php',
    '.md': 'markdown'
}

# 2. Multi-Language Code Analysis Engine
def analyze_codebase(dir_path):
    files_data = []
    file_map = {}
    ignore_folders = {'.git', '.venv', 'venv', 'env', '__pycache__', 'node_modules', 'build', 'dist', '.idea', '.vscode', 'out', '.next'}

    if os.path.exists(dir_path):
        for root, dirs, files in os.walk(dir_path):
            dirs[:] = [d for d in dirs if d not in ignore_folders]
            
            for file in files:
                ext = os.path.splitext(file)[1].lower()
                if ext in SUPPORTED_EXTENSIONS:
                    full_path = os.path.join(root, file)
                    rel_path = os.path.relpath(full_path, dir_path)
                    try:
                        with open(full_path, 'r', encoding='utf-8', errors='ignore') as f:
                            code = f.read()
                        
                        lines = code.splitlines()
                        loc = len(lines)
                        if loc == 0: continue

                        # General function and class counts via regex for multi-language support
                        functions = len(re.findall(r'\b(def|function|const\s+\w+\s*=\s*\(|class\s+\w+|\bvoid\b|\bint\b|\bstring\b)\b', code))
                        classes = len(re.findall(r'\b(class|interface|type|struct)\s+\w+', code))
                        
                        # General import mapping across languages
                        imports = re.findall(r'(?:import|from|require|include)\s+[\'"]?([^\'"\s;]+)[\'"]?', code)

                        node_data = {
                            "id": len(files_data),
                            "filename": file,
                            "path": rel_path,
                            "loc": loc,
                            "ext": ext,
                            "lang": SUPPORTED_EXTENSIONS[ext],
                            "functions": functions,
                            "classes": classes,
                            "imports": imports,
                            "code": code,
                            "is_used": False
                        }
                        files_data.append(node_data)
                        
                        # Map base name without extension and full name
                        base_name = os.path.splitext(file)[0]
                        file_map[base_name.lower()] = node_data["id"]
                        file_map[file.lower()] = node_data["id"]
                    except Exception:
                        continue

    # Connections Mapping across files
    connections = []
    if files_data:
        for f in files_data:
            if any(main_file in f["filename"].lower() for main_file in ["index", "app", "main", "server"]):
                f["is_used"] = True

        for f in files_data:
            for imp in f["imports"]:
                imp_clean = os.path.basename(imp).replace("'", "").replace('"', '').split('.')[0].lower()
                if imp_clean in file_map:
                    target_id = file_map[imp_clean]
                    if target_id != f["id"]:
                        connections.append({"source": f["id"], "target": target_id})
                        files_data[target_id]["is_used"] = True

    return files_data, connections

# 3. Enhanced 3D City Renderer
def create_3d_city(files_data, connections, search_term="", camera_view="Isometric"):
    fig = go.Figure()
    
    grid_size = int(len(files_data) ** 0.5) + 1
    building_w = 1.2
    gap = 1.4

    positions = {}

    for idx, f in enumerate(files_data):
        row = idx // grid_size
        col = idx % grid_size

        x0 = col * (building_w + gap)
        y0 = row * (building_w + gap)
        x1 = x0 + building_w
        y1 = y0 + building_w
        
        height = max(f['loc'] * 0.12, 1.2)
        positions[f['id']] = ((x0 + x1)/2, (y0 + y1)/2, height)

        clean_search = search_term.strip().lower()
        is_matched = clean_search in f['filename'].lower() if clean_search else True
        opacity = 0.95 if is_matched else 0.15

        # Colors matching the legend
        if clean_search and is_matched:
            color = "#00f0ff"  # Cyan
            status_text = "🎯 SEARCH MATCHED MODULE"
        elif f['loc'] > 300:
            color = "#ff2a6d"  # Red/Pink
            status_text = "🔥 High Complexity Candidate"
        elif f['loc'] > 100:
            color = "#ffb703"  # Yellow
            status_text = "🟡 Moderate Architectural Size"
        else:
            color = "#05ffa1"  # Emerald Green
            status_text = "🟢 Clean & Modularized"

        x = [x0, x1, x1, x0, x0, x1, x1, x0]
        y = [y0, y0, y1, y1, y0, y0, y1, y1]
        z = [0, 0, 0, 0, height, height, height, height]

        i = [7, 0, 0, 0, 4, 4, 2, 6, 4, 0, 3, 7]
        j = [4, 5, 1, 2, 5, 6, 3, 7, 1, 5, 2, 6]
        k = [0, 1, 2, 3, 6, 7, 6, 5, 0, 4, 7, 3]

        hover_text = (
            f"<b>🏢 File:</b> {f['filename']}<br>"
            f"<b>Language:</b> {f['lang'].upper()}<br>"
            f"<b>Status:</b> {status_text}<br>"
            f"<b>Lines of Code:</b> {f['loc']}<br>"
            f"<b>Path:</b> {f['path']}"
        )

        fig.add_trace(go.Mesh3d(
            x=x, y=y, z=z,
            i=i, j=j, k=k,
            color=color,
            opacity=opacity,
            hoverinfo="text",
            text=hover_text,
            name=f['filename'],
            lighting=dict(ambient=0.6, diffuse=0.8, specular=0.5, roughness=0.3)
        ))

    # Connection Lines
    for conn in connections:
        if conn['source'] in positions and conn['target'] in positions:
            p1 = positions[conn['source']]
            p2 = positions[conn['target']]

            fig.add_trace(go.Scatter3d(
                x=[p1[0], (p1[0]+p2[0])/2, p2[0]],
                y=[p1[1], (p1[1]+p2[1])/2, p2[1]],
                z=[p1[2], max(p1[2], p2[2]) + 3.5, p2[2]],
                mode='lines',
                line=dict(color='#a855f7', width=6),
                hoverinfo='none',
                showlegend=False
            ))

    camera_presets = {
        "Isometric": dict(eye=dict(x=1.8, y=-1.8, z=1.5)),
        "Top View": dict(eye=dict(x=0.01, y=0.01, z=3.2)),
        "Side View": dict(eye=dict(x=2.5, y=0.01, z=0.5))
    }

    fig.update_layout(
        scene=dict(
            xaxis=dict(visible=False),
            yaxis=dict(visible=False),
            zaxis=dict(title="LOC Depth", backgroundcolor="#0b0f19", gridcolor="#1f2937", showbackground=True),
            bgcolor="#0b0f19",
            camera=camera_presets.get(camera_view, camera_presets["Isometric"])
        ),
        paper_bgcolor="#0b0f19",
        font=dict(color="#e5e7eb"),
        margin=dict(l=0, r=0, b=0, t=10),
        height=580
    )
    return fig

# 4. Control Panel & Sidebar
st.sidebar.header("⚙️ Inspector Settings")
target_dir = st.sidebar.text_input("📁 Directory Path:", value=os.getcwd(), key="dir_input")
search_term = st.sidebar.text_input("🔍 Search File in 3D Map:", value="", key="map_search")
camera_view = st.sidebar.selectbox("🎥 3D Camera Perspective:", ["Isometric", "Top View", "Side View"])

st.sidebar.markdown("---")
st.sidebar.markdown("### 🎨 Visual Legend")
st.sidebar.markdown('''
<div class="legend-item"><span class="legend-badge" style="background-color: #05ffa1;"></span><b>Green:</b> Optimal Code (&lt;100 LOC)</div>
<div class="legend-item"><span class="legend-badge" style="background-color: #ffb703;"></span><b>Yellow:</b> Moderate Size (100-300 LOC)</div>
<div class="legend-item"><span class="legend-badge" style="background-color: #ff2a6d;"></span><b>Pink/Red:</b> Refactor Needed (&gt;300 LOC)</div>
<div class="legend-item"><span class="legend-badge" style="background-color: #00f0ff;"></span><b>Cyan:</b> Active Search Highlight</div>
<div class="legend-item"><span class="legend-badge" style="background-color: #a855f7;"></span><b>Purple:</b> Import Dependency Beams</div>
''', unsafe_allow_html=True)

run_btn = st.sidebar.button("🚀 Re-Analyze Codebase")

# Re-analyze on button click or folder path change
if run_btn or 'f_data' not in st.session_state or st.session_state.get('last_dir') != target_dir:
    files_data, connections = analyze_codebase(target_dir)
    st.session_state['f_data'] = files_data
    st.session_state['c_data'] = connections
    st.session_state['last_dir'] = target_dir

files_data = st.session_state.get('f_data', [])
connections = st.session_state.get('c_data', [])

# Validation & Display Logic
if not os.path.exists(target_dir):
    st.error(f"❌ Directory path not found: `{target_dir}`. Please enter a valid path.")
elif not files_data:
    st.warning(f"⚠️ No code files found in directory: `{target_dir}`. Supported formats: JS, TS, HTML, CSS, C++, Java, Python, Go, Rust, PHP, etc.")
else:
    # High Risk Warning Banner (>300 LOC)
    high_risk_files = [f['filename'] for f in files_data if f['loc'] > 300]
    if high_risk_files:
        st.markdown(f'<div class="alert-card"><b>🚨 Complexity Warning:</b> Files exceeding 300 LOC: <b>{", ".join(high_risk_files)}</b></div>', unsafe_allow_html=True)

    # Top Metric Summary Cards
    m1, m2, m3, m4 = st.columns(4)
    m1.markdown(f'<div class="metric-card">Total Modules<h3>{len(files_data)}</h3></div>', unsafe_allow_html=True)
    m2.markdown(f'<div class="metric-card">Total LOC<h3>{sum(f["loc"] for f in files_data)}</h3></div>', unsafe_allow_html=True)
    m3.markdown(f'<div class="metric-card">Unique Languages<h3>{len(set(f["lang"] for f in files_data))}</h3></div>', unsafe_allow_html=True)
    m4.markdown(f'<div class="metric-card">Active Connections<h3>{len(connections)}</h3></div>', unsafe_allow_html=True)

    st.write("")

    col_map, col_code = st.columns([1.9, 1.1])

    with col_map:
        st.subheader("3D Procedural Code Map")
        fig = create_3d_city(files_data, connections, search_term, camera_view)
        st.plotly_chart(fig, width="stretch")

    with col_code:
        st.subheader("📄 Source Code Inspector")
        all_file_names = [f['filename'] for f in files_data]
        filtered_names = [f for f in all_file_names if search_term.strip().lower() in f.lower()] if search_term.strip() else all_file_names
        
        if not filtered_names:
            filtered_names = all_file_names

        selected_filename = st.selectbox("Select file to inspect:", filtered_names, index=0)
        selected_file = next((f for f in files_data if f['filename'] == selected_filename), None)
        
        if selected_file:
            st.info(f"📍 Path: `{selected_file['path']}` | 🔤 Lang: {selected_file['lang'].upper()} | 📏 LOC: {selected_file['loc']}")
            st.code(selected_file['code'], language=selected_file['lang'], height=420)