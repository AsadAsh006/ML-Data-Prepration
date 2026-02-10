import streamlit as st
import pandas as pd
import numpy as np
from assets.helpers import download_button

class ColumnUtils:
    def __init__(self, df: pd.DataFrame):
        self.df = df

    def get_categorical_column(self):
        return self.df.select_dtypes(include=['object', 'category']).columns.tolist()

    def get_numerical_column(self):
        return self.df.select_dtypes(include=[np.number]).columns.tolist()

    def is_binary(self, column):
        unique_vals = self.df[column].dropna().unique()
        return len(unique_vals) == 2

    def log_transformation(self, column):
        return (self.df[column] >= 0).all()

    def get_column_dtype_summary(self):
        return pd.DataFrame({
            'Column': self.df.columns,
            'Dtype': self.df.dtypes.values
        })


    def render(self):
        st.subheader("🧮 Column Inspector & Utilities")

        st.markdown("Use this tool to explore column types, binary detection, and log transformation suitability.")

        st.write("### 🧾 Column Data Type Summary")
        st.dataframe(self.get_column_dtype_summary(), use_container_width=True)

        # Section: Categorical Columns
        st.write("### 🧩 Categorical Columns")
        cat_cols = self.get_categorical_column()
        if cat_cols:
            st.success(f"Categorical Columns: {', '.join(cat_cols)}")
        else:
            st.warning("No categorical columns found.")

        # Section: Numerical Columns
        st.write("### 🔢 Numerical Columns")
        num_cols = self.get_numerical_column()
        if num_cols:
            st.success(f"Numerical Columns: {', '.join(num_cols)}")
        else:
            st.warning("No numerical columns found.")

        # Section: Binary Column Check
        st.write("### 🧪 Binary Column Check")
        selected_col = st.selectbox("Select a column to check if it's binary", self.df.columns)
        if self.is_binary(selected_col):
            st.info(f"✅ '{selected_col}' is a binary column.")
        else:
            st.error(f"❌ '{selected_col}' is not a binary column.")

        st.write("### 🔍 Log Transformation Suitability")

        num_cols = self.get_numerical_column()

        if num_cols:
            selected_log_col = st.selectbox("Select a numerical column to check for log transform suitability",num_cols)

            if selected_log_col is not None:
                if self.log_transformation(selected_log_col):
                    st.success(f"🟢 Column '{selected_log_col}' is suitable for log transformation (all values ≥ 0).")
                else:
                    st.warning(f"🔴 Column '{selected_log_col}' contains negative values, not suitable for log transformation.")
        else:
            st.info("ℹ️ No numerical columns available for log transformation check.")
        
        st.write("### 💾 Download Modified Data")
        download_button(self.df, "modified_data_column_utils.csv")