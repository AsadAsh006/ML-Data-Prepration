import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
import streamlit as st
from assets.helpers import download_button

class DataVisualizer:
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()
    
    def plot_missing_value(self):
        plt.figure(figsize=(10,6))
        sns.heatmap(self.df.isnull(),cbar=False, cmap='virdis')
        plt.title("Missing values Heatmap")
        plt.xlabel("Columns")
        plt.ylabel("Rows")
        plt.tight_layout()
        plt.show()
        download_button(self.df, "missing_value_heatmap_data.xlsx")

    def plot_class_distribution(self, target_col):
        plt.figure(figsize=(6,4))
        sns.countplot(data=self.df,x = target_col, palette='Set2')
        plt.title(f"Class Distribution of '{target_col}'")
        plt.xlabel(target_col)
        plt.ylabel("Count")
        plt.tight_layout()
        plt.show()
    
    def correlation_matrix(self):
        plt.figure(figsize=(10,8))
        corr = self.df.corr(numeric_only=True)
        sns.heatmap(corr, annot=True, fmt='.2f', cmap='coolwarm')
        plt.title("Correlation Matrix")
        plt.tight_layout()
        plt.show()

    def value_count_plot(self, column):
        plt.figure(figsize=(8,5))
        sns.countplot(data=self.df, x=column, palette='pastel', order=self.df[column].value_counts().index)
        plt.title(f"Value Counts for '{column}'")
        plt.xlabel(column)
        plt.ylabel("Count")
        plt.xticks(rotation = 45)
        plt.tight_layout()
        plt.show()
    
    def plot_numerical_distribution(self, column):
        plt.figure(figsize=(8,5))
        sns.histplot(self.df[column], kde=True, bins=30, color='skyblue')
        plt.title(f"Distribution of '{column}'")
        plt.xlabel(column)
        plt.ylabel('Frequency')
        plt.tight_layout()
        plt.show()
    def render(self):
        st.subheader("📊 Data Visualization")

        plot_type = st.selectbox("Select a Visualization Type", [
            "📉 Missing Value Heatmap",
            "📌 Class Distribution",
            "🧪 Correlation Matrix",
            "📦 Value Count Plot",
            "📈 Numerical Distribution"
        ])

        if plot_type == "📉 Missing Value Heatmap":
            st.write("### Missing Value Heatmap")
            fig, ax = plt.subplots(figsize=(10, 6))
            sns.heatmap(self.df.isnull(), cbar=False, cmap='viridis', ax=ax)
            st.pyplot(fig)

        elif plot_type == "📌 Class Distribution":
            target_col = st.selectbox("Select Target Column", self.df.columns)
            if target_col:
                st.write(f"### Class Distribution of `{target_col}`")
                fig, ax = plt.subplots(figsize=(6, 4))
                sns.countplot(data=self.df, x=target_col, palette='Set2', ax=ax)
                st.pyplot(fig)

        elif plot_type == "🧪 Correlation Matrix":
            st.write("### Correlation Matrix")
            fig, ax = plt.subplots(figsize=(10, 8))
            corr = self.df.corr(numeric_only=True)
            sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", ax=ax)
            st.pyplot(fig)

        elif plot_type == "📦 Value Count Plot":
            col = st.selectbox("Select Column", self.df.columns)
            if col:
                st.write(f"### Value Counts for `{col}`")
                fig, ax = plt.subplots(figsize=(8, 5))
                sns.countplot(data=self.df, x=col, palette='pastel', order=self.df[col].value_counts().index, ax=ax)
                plt.xticks(rotation=45)
                st.pyplot(fig)

        elif plot_type == "📈 Numerical Distribution":
            num_col = st.selectbox("Select Numerical Column", self.df.select_dtypes(include=['float', 'int']).columns)
            if num_col:
                st.write(f"### Distribution of `{num_col}`")
                fig, ax = plt.subplots(figsize=(8, 5))
                sns.histplot(self.df[num_col], kde=True, bins=30, color='skyblue', ax=ax)
                st.pyplot(fig)