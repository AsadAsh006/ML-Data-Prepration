import streamlit as st

# Set page config before anything else
st.set_page_config(page_title="ML CSV Tool", layout='centered')

def side_bar():
    # Sidebar Content
    st.sidebar.markdown("""
    <style>
    .sidebar-title {
        font-size:28px;
        font-weight:bold;
        color:#4CAF50;
        margin-bottom:15px;
    }
    .sidebar-link {
        font-size:18px;
        padding:8px;  
        color: white;  
        border-radius:10px;
        color:'red';
        transition: all 0.3s ease;
    }
    /* Sidebar background color */
    [data-testid="stSidebar"] {
        background-color: lightgreen; /* Change to your preferred color */
    }

    /* Sidebar text color */
    [data-testid="stSidebar"] .css-1v3fvcr {
        color: red;
    }
    .sidebar-link:hover {
        background-color: #e8f5e9;
        cursor: pointer;
    }
    </style>
    """, unsafe_allow_html=True)

    # --- Sidebar Content ---
    st.sidebar.markdown('<div class="sidebar-title">🔧 ML Data Toolbox</div>', unsafe_allow_html=True)

    selected_tool = st.sidebar.radio("📂 Select Module", [
        "🏠 Home",
        "🔗 CSV Merger",
        "📁 Data Handler", 
        "🧹 Data Cleaner", 
        "🔡 Encoder", 
        "📏 Feature Scaler", 
        "🧠 Feature Engineering", 
        "📊 Visualizer", 
        "🧰 Utils"
    ])

    st.sidebar.markdown("---")
    st.sidebar.info("💡 Tip: Select a module to begin working on your dataset")
    return selected_tool
