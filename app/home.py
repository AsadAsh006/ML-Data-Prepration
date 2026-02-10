import pandas as pd
import numpy as np
import chardet
import streamlit as st

class CSVReader:
    def __init__(self, csvfile=None, dataframe=None, skiprow=None):
        self.df = None
        self.original_df = None

        # Do not raise error; just wait until file is uploaded in render()
        if dataframe is not None:
            self.df = dataframe
            self.original_df = dataframe.copy()
        elif csvfile is not None:
            self.load_csv(csvfile, skiprow)

    def detect_encoding(self, file):
        rawdata = file.read(1024)
        result = chardet.detect(rawdata)
        encoding = result['encoding']
        file.seek(0)  # reset for reading later
        return encoding

    def load_csv(self, csvfile, skiprow=None):
        try:
            encoding = self.detect_encoding(csvfile)
            csvfile.seek(0)
            self.original_df = pd.read_csv(csvfile, skiprows=skiprow, encoding=encoding, engine='python')
            self.df = self.original_df.copy()
        except UnicodeDecodeError:
            st.error("❌ File encoding issue. Try using ISO-8859-1 or another encoding.")
        except Exception as e:
            st.error(f"❌ Failed to load CSV: {e}")
        
    def render(self):
        st.header("📂 Upload Your CSV")

        # File uploader
        file = st.file_uploader("Import your CSV File", type=["csv"])

        if file is not None:
            self.load_csv(file)
            if self.df is not None:
                # Save in session state
                st.session_state["uploaded_df"] = self.df
                st.success("✔ File has been selected successfully")
                st.dataframe(self.df)  # Optional: preview uploaded data
