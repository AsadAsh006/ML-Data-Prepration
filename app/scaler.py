import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler, StandardScaler, RobustScaler
import streamlit as st

class FeatureScaler:
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()

    def normalize(self, columns):
        # Convert to numeric and handle non-numeric values
        for col in columns:
            self.df[col] = pd.to_numeric(self.df[col], errors='coerce')
        scaler = MinMaxScaler()
        self.df[columns] = scaler.fit_transform(self.df[columns])
        return self.df
    
    def standarize(self, columns):
        # Convert to numeric and handle non-numeric values
        for col in columns:
            self.df[col] = pd.to_numeric(self.df[col], errors='coerce')
        scaler = StandardScaler()
        self.df[columns] = scaler.fit_transform(self.df[columns])
        return self.df
    
    def robust_scale(self, columns):
        # Convert to numeric and handle non-numeric values
        for col in columns:
            self.df[col] = pd.to_numeric(self.df[col], errors='coerce')
        scaler = RobustScaler()
        self.df[columns] = scaler.fit_transform(self.df[columns])
        return self.df

    def log_transformation(self, columns):
        for col in columns:
            # Convert to numeric and handle non-numeric values
            self.df[col] = pd.to_numeric(self.df[col], errors='coerce')
            self.df[col] = np.log1p(self.df[col])
        return self.df
    
    def custom_scale(self, columns, scale_by):
        for col in columns:
            # Convert to numeric and handle non-numeric values
            self.df[col] = pd.to_numeric(self.df[col], errors='coerce')
            self.df[col] = self.df[col] / scale_by[col]
        return self.df

    def render(self):
        st.title("📊 Feature Scaler")

        # Display the dataframe for preview
        st.subheader("Dataset Preview")
        st.dataframe(self.df)

        st.markdown("---")
        
        # Select columns for scaling (only numeric columns)
        numeric_columns = self.df.select_dtypes(include=[np.number]).columns.tolist()
        if len(numeric_columns) == 0:
            st.error("❌ No numeric columns found in the dataset!")
            return
        
        columns = st.multiselect("Select columns to scale", numeric_columns, default=numeric_columns)
        
        if len(columns) == 0:
            st.warning("⚠️ Please select at least one column to scale.")
            return
        
        st.markdown("---")
        
        # Normalization (Min-Max Scaling)
        st.subheader("🔢 Normalize (Min-Max Scaling)")
        if st.button("Apply Min-Max Scaling", key="normalize_btn"):
            self.df = self.normalize(columns)
            st.success("✅ Min-Max Scaling applied successfully!")
            st.dataframe(self.df)

        st.markdown("---")

        # Standardization (Z-score Scaling)
        st.subheader("🔧 Standardize (Z-Score Scaling)")
        if st.button("Apply Standardization", key="standardize_btn"):
            self.df = self.standarize(columns)
            st.success("✅ Standardization applied successfully!")
            st.dataframe(self.df)

        st.markdown("---")

        # Robust Scaling
        st.subheader("🔨 Robust Scaling")
        if st.button("Apply Robust Scaling", key="robust_scale_btn"):
            self.df = self.robust_scale(columns)
            st.success("✅ Robust Scaling applied successfully!")
            st.dataframe(self.df)

        st.markdown("---")

        # Log Transformation
        st.subheader("📉 Log Transformation")
        if st.button("Apply Log Transformation", key="log_transform_btn"):
            self.df = self.log_transformation(columns)
            st.success("✅ Log Transformation applied successfully!")
            st.dataframe(self.df)

        st.markdown("---")

        # Custom Scaling (by user-defined scale values)
        st.subheader("⚙️ Custom Scaling")
        scale_by = {}
        for col in columns:
            scale_by[col] = st.number_input(f"Scale factor for {col}", value=1.0, min_value=0.0, step=0.1)

        if st.button("Apply Custom Scaling", key="custom_scale_btn"):
            self.df = self.custom_scale(columns, scale_by)
            st.success("✅ Custom Scaling applied successfully!")
            st.dataframe(self.df)

        st.markdown("---")
