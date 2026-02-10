import streamlit as st
import pandas as pd
from io import BytesIO

def download_button(df: pd.DataFrame, filename: str = "modified_data.xlsx"):
    towrite = BytesIO()
    df.to_excel(towrite, index=False, engine='xlsxwriter')
    towrite.seek(0)
    st.download_button(
        label="📥 Download Modified Data",
        data=towrite,
        file_name=filename,
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
