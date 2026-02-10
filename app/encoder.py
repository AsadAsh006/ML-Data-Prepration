import pandas as pd
from sklearn.preprocessing import LabelEncoder
import streamlit as st
from assets.helpers import download_button

class DataEncoder:
    def __init__(self, df):
        self.df = df
        self.label_encoders = {}  # changed from `label_encoder` to avoid name conflict

    def apply_label_encoding(self, column):
        if column in self.df.columns:
            le = LabelEncoder()
            self.df[column] = le.fit_transform(self.df[column])
            self.label_encoders[column] = le

    def one_hot_encode(self, columns):
        if all(col in self.df.columns for col in columns):
            self.df = pd.get_dummies(self.df, columns=columns)

    def binary_code(self, column):
        if column in self.df.columns:
            unique_vals = self.df[column].dropna().unique()
            if len(unique_vals) == 2:
                mapping = {unique_vals[0]: 0, unique_vals[1]: 1}
                self.df[column] = self.df[column].map(mapping)

    def ordinal_code(self, column, order_list):
        if column in self.df.columns:
            mapping = {category: i for i, category in enumerate(order_list)}
            self.df[column] = self.df[column].map(mapping)

    def get_encoded_df(self):
        return self.df

    def render(self):
        st.title("🧠 Data Encoder")

        st.subheader("📊 Preview Your Dataset")
        st.dataframe(self.df)

        st.markdown("---")

        # Label Encoding
        st.subheader("🔤 Label Encoding")
        label_col = st.selectbox("Select a column for Label Encoding", self.df.select_dtypes(include=['object', 'category']).columns, key="label_encode_col")
        if st.button("🎯 Apply Label Encoding", key="label_encode_btn"):
            self.apply_label_encoding(label_col)
            st.success(f"Label Encoding applied to '{label_col}'")
            st.dataframe(self.df)

        st.markdown("---")

        # One-Hot Encoding
        st.subheader("🎯 One-Hot Encoding")
        one_hot_cols = st.multiselect("Select column(s) for One-Hot Encoding", self.df.select_dtypes(include=['object', 'category']).columns, key="one_hot_cols")
        if st.button("🔥 Apply One-Hot Encoding", key="one_hot_btn"):
            self.one_hot_encode(one_hot_cols)
            st.success(f"One-Hot Encoding applied to: {', '.join(one_hot_cols)}")
            st.dataframe(self.df)

        st.markdown("---")

        # Binary Encoding
        st.subheader("⚙️ Binary Encoding (For 2 unique values)")
        binary_col = st.selectbox("Select a column for Binary Encoding", self.df.select_dtypes(include=['object', 'category']).columns, key="binary_col")
        if st.button("💡 Apply Binary Encoding", key="binary_btn"):
            self.binary_code(binary_col)
            st.success(f"Binary Encoding applied to '{binary_col}'")
            st.dataframe(self.df)

        st.markdown("---")

        # Ordinal Encoding
        st.subheader("🔢 Ordinal Encoding")
        ordinal_col = st.selectbox("Select column for Ordinal Encoding", self.df.select_dtypes(include=['object', 'category']).columns, key="ordinal_col")
        unique_vals = list(self.df[ordinal_col].dropna().unique()) if ordinal_col in self.df.columns else []
        custom_order = st.multiselect("Define the order manually", unique_vals, default=unique_vals, key="ordinal_order")
        if st.button("📈 Apply Ordinal Encoding", key="ordinal_btn"):
            if set(custom_order) == set(unique_vals):
                self.ordinal_code(ordinal_col, custom_order)
                st.success(f"Ordinal Encoding applied to '{ordinal_col}' with order {custom_order}")
                st.dataframe(self.df)
            else:
                st.warning("⚠️ Please include all unique values in your custom order.")

        st.markdown("---")
        st.subheader("📥 Download Encoded Data")
        csv = self.df.to_csv(index=False).encode('utf-8')
        st.download_button("⬇️ Download as CSV", data=csv, file_name="encoded_data.csv", mime="text/csv")

