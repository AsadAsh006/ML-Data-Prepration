import streamlit as st
import pandas as pd
import chardet
import io

class CSVHandler:
    def __init__(self, csvfile=None, dataframe=None, skiprow=None):
        self.df = None
        self.original_df = None
        # If dataframe is provided, use it
        if dataframe is not None:
            self.df = dataframe
            self.original_df = dataframe.copy()
        # If csvfile is provided, load the file
        elif csvfile is not None:
            self.load_csv(csvfile, skiprow)
        else:
            raise ValueError("Either csvfile or dataframe must be provided.")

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
            return  # prevent further execution
        except Exception as e:
            st.error(f"❌ Failed to load CSV: {e}")
            return

    def get_shape(self):
        if self.df is not None:
            return self.df.shape
        return (0, 0)

    def get_info_df(self):
        if self.df is not None:
            info_df = pd.DataFrame({
                'Column': self.df.columns,
                'Non-Null Count': self.df.count(),
                'Null Count': self.df.isnull().sum(),
                'Dtype': self.df.dtypes
            }).reset_index(drop=True)
            return info_df
        return pd.DataFrame()

    def null_val(self):
        return self.df.isnull().sum()

    def total_null(self):
        return self.df.isnull().sum().sum()

    def show_head(self, val):
        return self.df.head(val)

    def save_xlsx(self, filename):
        if self.df is not None:
            if not filename.endswith('.xlsx'):
                filename += '.xlsx'
            self.df.to_excel(filename, index=False)
            st.success(f"File has been saved with the name of {filename}")
        else:
            st.warning("No data found to save")

    def save_csv(self, filename):
        if self.df is not None:
            if not filename.endswith('.csv'):
                filename += '.csv'
            self.df.to_csv(filename, index=False)
            st.success(f"File has been saved with the name of {filename}")
        else:
            st.warning("No data found to save")

    def reset_dataframe(self):
        if self.original_df is not None:
            self.df = self.original_df.copy()
            st.success("Data has been reset to original.")
        else:
            st.warning("No original data to reset.")

    def render(self):
        st.header("🗃️ Data Handler")

        if "uploaded_df" not in st.session_state:
            st.warning("📂 Please upload a CSV file from the Home tab.")
            return

        self.df = st.session_state["uploaded_df"]
        self.original_df = self.df.copy()

        # Display metrics
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric(label='📄 Rows', value=self.get_shape()[0])
        with col2:
            st.metric(label='📊 Columns', value=self.get_shape()[1])
        with col3:
            st.metric(label="🧩 Null Values", value=self.total_null())

        # Display head of the DataFrame
        max_rows = self.get_shape()[0]
        default_value = min(5, max_rows)
        head_input = st.number_input(
            '🔢 Enter number of rows to display',
            min_value=0,
            max_value=max_rows,
            value=default_value,
            step=1
        )

        if st.button('📋 Show Head'):
            st.dataframe(self.show_head(int(head_input)))

        # Show null values
        if st.button("📉 Show Null Values"):
            st.write(self.null_val())

        # Show dataframe info
        if st.button("ℹ️ Show Data Info"):
            st.dataframe(self.get_info_df())

        # File save options
        st.write("💾 Save Current DataFrame")
        filename = st.text_input("Enter filename (no extension)")
        col_save_csv, col_save_xlsx = st.columns(2)
        with col_save_csv:
            if st.button("⬇️ Save as CSV"):
                if filename:
                    self.save_csv(filename)
                else:
                    st.warning("Please enter a filename.")
        with col_save_xlsx:
            if st.button("⬇️ Save as XLSX"):
                if filename:
                    self.save_xlsx(filename)
                else:
                    st.warning("Please enter a filename.")

        # Reset data
        if st.button("🔄 Reset to Original"):
            self.reset_dataframe()