import numpy as np
import pandas as pd
import streamlit as st

class FeatureEngineer:
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()

    def create_interaction(self, col1, col2, method='multiply', new_column=None):
        if not new_column:
            new_column = f"{col1}_{method}_{col2}"
        if method == 'multiply':
            self.df[new_column] = self.df[col1] * self.df[col2]
        elif method == 'subtract':
            self.df[new_column] = self.df[col1] - self.df[col2]
        elif method == 'add':
            self.df[new_column] = self.df[col1] + self.df[col2]
        elif method == 'divide':
            self.df[new_column] = self.df[col1] / self.df[col2]
        return self.df

    def extract_date_parts(self, column):
        self.df[column] = pd.to_datetime(self.df[column])
        self.df[f"{column}_day"] = self.df[column].dt.day
        self.df[f"{column}_month"] = self.df[column].dt.month
        self.df[f"{column}_year"] = self.df[column].dt.year
        self.df[f"{column}_weekday"] = self.df[column].dt.weekday
        return self.df

    def bin_numerical_column(self, column, bins, labels=None):
        binned_col = f"{column}_binned"
        self.df[binned_col] = pd.cut(self.df[column], bins=bins, labels=labels)
        return self.df

    def create_ratios(self, col1, col2, new_col_name=None):
        if not new_col_name:
            new_col_name = f"{col1}_per_{col2}"
        self.df[new_col_name] = self.df[col1] / self.df[col2]
        return self.df

    def moving_average(self, column, window=3):
        self.df[f"{column}_ma_{window}"] = self.df[column].rolling(window=window).mean()
        return self.df

    def drop_highly_correlated(self, threshold=0.9):
        corr_matrix = self.df.corr(numeric_only=True)
        upper = corr_matrix.where(np.triu(np.ones(corr_matrix.shape), k=1).astype(bool))
        to_drop = [column for column in upper.columns if any(abs(upper[column]) > threshold)]
        self.df.drop(columns=to_drop, inplace=True)
        return self.df

    def get_df(self):
        return self.df

    def render(self):
        st.title("🧠 Feature Engineering")

        st.subheader("📊 Current Dataset Preview")
        st.dataframe(self.df)

        st.markdown("---")

        # Interaction Features
        st.subheader("🧬 Feature Interaction")
        col1, col2 = st.columns(2)
        with col1:
            interaction_col1 = st.selectbox("First column", self.df.select_dtypes(include=[np.number]).columns, key="interaction_col1")
        with col2:
            interaction_col2 = st.selectbox("Second column", self.df.select_dtypes(include=[np.number]).columns, key="interaction_col2")
        method = st.selectbox("Interaction method", ["add", "subtract", "multiply", "divide"])
        new_col_name = st.text_input("Optional: Name of new column")
        if st.button("⚡ Apply Interaction"):
            self.create_interaction(interaction_col1, interaction_col2, method, new_col_name)
            st.success("✅ Interaction feature created.")
            st.dataframe(self.df)

        st.markdown("---")

        # Extract date parts
        st.subheader("📅 Extract Date Parts")
        date_col = st.selectbox("Select a date column", self.df.columns, key="date_column")
        if st.button("🧩 Extract Date Features"):
            self.extract_date_parts(date_col)
            st.success("✅ Date parts extracted.")
            st.dataframe(self.df)

        st.markdown("---")

        # Binning
        st.subheader("📦 Bin Numerical Column")
        bin_col = st.selectbox("Column to bin", self.df.select_dtypes(include=[np.number]).columns)
        bins = st.text_input("Enter bin edges separated by commas (e.g., 0,10,20,30)")
        labels = st.text_input("Optional: Enter labels separated by commas (e.g., Low,Medium,High)")
        if st.button("📉 Apply Binning"):
            bin_edges = [float(b.strip()) for b in bins.split(',')]
            label_list = [l.strip() for l in labels.split(',')] if labels else None
            self.bin_numerical_column(bin_col, bin_edges, label_list)
            st.success("✅ Column binned.")
            st.dataframe(self.df)

        st.markdown("---")

        # Ratios
        st.subheader("➗ Create Ratio Feature")
        ratio_col1 = st.selectbox("Numerator column", self.df.select_dtypes(include=[np.number]).columns, key="ratio_col1")
        ratio_col2 = st.selectbox("Denominator column", self.df.select_dtypes(include=[np.number]).columns, key="ratio_col2")
        ratio_name = st.text_input("Optional: Name of new ratio column")
        if st.button("🧮 Apply Ratio Feature"):
            self.create_ratios(ratio_col1, ratio_col2, ratio_name)
            st.success("✅ Ratio feature created.")
            st.dataframe(self.df)

        st.markdown("---")

        # Moving Average
        st.subheader("📊 Moving Average")
        ma_col = st.selectbox("Column for moving average", self.df.select_dtypes(include=[np.number]).columns)
        window = st.slider("Select window size", 2, 20, 3)
        if st.button("📈 Apply Moving Average"):
            self.moving_average(ma_col, window)
            st.success(f"✅ Moving average applied with window size {window}.")
            st.dataframe(self.df)

        st.markdown("---")

        # Drop Highly Correlated
        st.subheader("🧹 Drop Highly Correlated Features")
        threshold = st.slider("Correlation threshold", 0.5, 1.0, 0.9)
        if st.button("🚫 Drop Correlated Columns"):
            self.drop_highly_correlated(threshold)
            st.success("✅ Highly correlated features dropped.")
            st.dataframe(self.df)
