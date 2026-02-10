# interface/main.py
import streamlit as st
import sys
import os
import importlib
import pandas as pd

# Add app directory to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

# Import modules
from sidebar import side_bar
import app.data_handler as data_handler_module
import app.data_cleaner as data_cleaner_module
import app.home as home_module
import app.encoder as encoder_module
import app.scaler as scaler_module
import app.feature_engineer as feature_eng_module
import app.visualizer as visualizer_module
import app.utils as utils_module
import app.csv_merger as csv_merger_module

# Reload module to reflect changes without restarting server
importlib.reload(data_handler_module)
importlib.reload(home_module)
importlib.reload(data_cleaner_module)
importlib.reload(encoder_module)
importlib.reload(scaler_module)
importlib.reload(feature_eng_module)
importlib.reload(visualizer_module)
importlib.reload(utils_module)
importlib.reload(csv_merger_module)

from app.data_handler import CSVHandler
from app.data_cleaner import DataCleaner
from app.home import CSVReader
from app.encoder import DataEncoder
from app.scaler import FeatureScaler
from app.feature_engineer import FeatureEngineer
from app.visualizer import DataVisualizer
from app.utils import ColumnUtils
from app.csv_merger import CSVMerger

def main():
    # 🚀 Main Title
    st.title("🚀 Smart ML Dataset Prep & Modifier")

    # 📦 Sidebar tool selection
    selected_tool = side_bar()

    # 🏠 Home
    if selected_tool == "🏠 Home":
        # optional: clear previously uploaded file for a fresh start
        st.session_state.pop("uploaded_file", None)
        home_handler = CSVReader()
        home_handler.render()

    # 🔗 CSV Merger
    if selected_tool == "🔗 CSV Merger":
        csv_merger = CSVMerger()
        csv_merger.render()

    # 📁 Data Handler
    if selected_tool == "📁 Data Handler":
        if "uploaded_df" in st.session_state:
            data_handler = CSVHandler(dataframe=st.session_state["uploaded_df"])
            data_handler.render()
        else:
            st.warning("📂 Please upload a CSV file in the Home tab first.")

    # 🧹 Data Cleaner
    if selected_tool == "🧹 Data Cleaner":
        if "uploaded_df" in st.session_state:
            data_cleaner = DataCleaner(dataframe=st.session_state["uploaded_df"])
            data_cleaner.render()
        else:
            st.warning("📂 Please upload a CSV file in the Home tab first.")

    if selected_tool == "🔡 Encoder":
        if "uploaded_df" in st.session_state:
            Encoder = DataEncoder(df = st.session_state["uploaded_df"])
            Encoder.render()

    if selected_tool == "📏 Feature Scaler":
        if "uploaded_df" in st.session_state:  # Corrected typo here from 'upload_df' to 'uploaded_df'
            scaler = FeatureScaler(df=st.session_state["uploaded_df"])  # Pass 'df' instead of 'dataframe'
            scaler.render()

    if selected_tool == "🧠 Feature Engineering":
        if "uploaded_df" in st.session_state:
            fe = FeatureEngineer(df=st.session_state["uploaded_df"])
            fe.render()
        else:
            st.warning("📂 Please upload a CSV file in the Home tab first.")

    if selected_tool == "📊 Visualizer":
        if "uploaded_df" in st.session_state:
            visualizer = DataVisualizer(df=st.session_state["uploaded_df"])
            visualizer.render()
        else:
            st.warning("📂 Please upload a CSV file in the Home tab first.")
    if selected_tool == "🧰 Utils":
        if "uploaded_df" in st.session_state:
            col_utils = ColumnUtils(df=st.session_state["uploaded_df"])
            col_utils.render()
        else:
            st.warning("📂 Please upload a CSV file in the Home tab first.")

if __name__ == "__main__":
    main()
