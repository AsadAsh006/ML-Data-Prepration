import streamlit as st
import pandas as pd
from assets.helpers import download_button

class DataCleaner:
    def __init__(self, dataframe):
        if dataframe is not None:
            self.df = dataframe
        else:
            raise ValueError("Dataframe must be provided.")


    def fill_missing(self, col, method="mean"):
        if self.df is not None and col in self.df.columns:
            if method == "mean":
                self.df[col].fillna(self.df[col].mean(), inplace=True)
            elif method == "median":
                self.df[col].fillna(self.df[col].median(), inplace=True)
            elif method == "mode":
                self.df[col].fillna(self.df[col].mode()[0], inplace=True)
    
    def drop_duplicate(self):
        if self.df is not None:
            self.df.drop_duplicates(inplace=True)
    
    def drop_missing(self, axis=0):
        if self.df is not None:
            self.df.dropna(axis=axis, inplace=True)
    
    def drop_constant_column(self):
        if self.df is not None:
            nunique = self.df.nunique()
            constant_cols = nunique[nunique == 1].index
            self.df.drop(columns=constant_cols, inplace=True)
    
    def convert_dtypes(self):
        self.df = self.df.convert_dtypes()

    def strip_whitespace_column(self):
        if self.df is not None:
            self.df.columns = self.df.columns.str.strip()

    def drop_irrevelent(self, column):
        if self.df is not None:
            self.df.drop(columns=column, inplace=True) 

    def rename_column(self, mapping_dict):
        if self.df is not None:
            self.df.rename(columns=mapping_dict, inplace=True)
    
    def render(self):
        st.title('🧹 Data Cleaner')

        st.subheader("🔍 Preview Data")
        st.dataframe(self.df)

        st.markdown("---")

    # Fill missing values
        st.subheader("📥 Fill Missing Values")
        col = st.selectbox("Select column to fill missing values", self.df.columns, key="fill_col")
        method = st.radio("Fill method", ("mean", "median", "mode"), key="fill_method")
        if st.button("✅ Apply Fill", key="fill_button"):
            self.fill_missing(col, method)
            st.success(f"Missing values in '{col}' filled using '{method}'")
            st.dataframe(self.df)

        st.markdown("---")

    # Drop missing rows or columns
        st.subheader("🗑️ Drop Missing Data")
        axis_option = st.radio("Drop rows or columns with missing values", ("Rows", "Columns"), key="drop_missing")
        if st.button("🚮 Drop Missing", key="drop_missing_button"):
            axis = 0 if axis_option == "Rows" else 1
            self.drop_missing(axis=axis)
            st.success(f"Dropped {'rows' if axis == 0 else 'columns'} with missing values")
            st.dataframe(self.df)

        st.markdown("---")

    # Drop duplicates
        st.subheader("🧯 Drop Duplicates")
        if st.button("🔥 Drop Duplicate Rows"):
            self.drop_duplicate()
            st.success("Duplicate rows dropped")
            st.dataframe(self.df)

        st.markdown("---")

    # Drop constant columns
        st.subheader("🧱 Drop Constant Columns")
        if st.button("🧽 Drop Columns with Constant Values"):
            self.drop_constant_column()
            st.success("Constant-value columns dropped")
            st.dataframe(self.df)

        st.markdown("---")

    # Convert data types
        st.subheader("🔄 Convert Dtypes Automatically")
        if st.button("🔁 Convert Data Types"):
            self.convert_dtypes()
            st.success("Data types converted automatically")
            st.dataframe(self.df)

        st.markdown("---")

    # Strip whitespace
        st.subheader("✂️ Strip Whitespace in Column Names")
        if st.button("✏️ Strip Column Name Whitespace"):
            self.strip_whitespace_column()
            st.success("Whitespace stripped from column names")
            st.dataframe(self.df)

        st.markdown("---")

    # Drop irrelevant columns
        st.subheader("🚫 Drop Irrelevant Columns")
        cols_to_drop = st.multiselect("Select columns to drop", self.df.columns, key="irrelevant_cols")
        if st.button("❌ Drop Selected Columns", key="drop_cols_button"):
            self.drop_irrevelent(cols_to_drop)
            st.success(f"Dropped columns: {', '.join(cols_to_drop)}")
            st.dataframe(self.df)

        st.markdown("---")

    # Rename columns
        st.subheader("✏️ Rename Columns")
        with st.expander("📝 Rename Multiple Columns"):
            col_names = list(self.df.columns)
            mapping = {}
            for col in col_names:
                new_name = st.text_input(f"Rename column '{col}' to:", value=col, key=f"rename_{col}")
                if new_name != col:
                    mapping[col] = new_name
            if st.button("✅ Rename Columns"):
                self.rename_column(mapping)
                st.success("Columns renamed successfully")
                st.dataframe(self.df)
        st.write("### 💾 Download Modified Data")
        download_button(self.df, "modified_data_column_utils.csv")