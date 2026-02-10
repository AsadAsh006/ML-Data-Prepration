import pandas as pd
import streamlit as st
import io

class CSVMerger:
    def __init__(self):
        self.dataframes = []
        self.merged_df = None
        
    def load_multiple_csvs(self, uploaded_files):
        """Load multiple CSV files into dataframes"""
        self.dataframes = []
        for file in uploaded_files:
            try:
                df = pd.read_csv(file)
                self.dataframes.append({
                    'name': file.name,
                    'df': df,
                    'shape': df.shape
                })
            except Exception as e:
                st.error(f"❌ Error loading {file.name}: {str(e)}")
        return self.dataframes
    
    def concat_dataframes(self, axis=0, ignore_index=True):
        """Concatenate dataframes along specified axis"""
        if len(self.dataframes) < 2:
            st.error("❌ Please upload at least 2 CSV files to merge!")
            return None
        
        try:
            dfs = [item['df'].copy() for item in self.dataframes]
            
            # For horizontal concatenation (axis=1), check for duplicate columns
            if axis == 1:
                all_columns = []
                for df in dfs:
                    all_columns.extend(df.columns.tolist())
                
                # Find duplicates
                seen = set()
                duplicates = set()
                for col in all_columns:
                    if col in seen:
                        duplicates.add(col)
                    seen.add(col)
                
                if duplicates:
                    st.warning(f"⚠️ Warning: Duplicate column names detected: {', '.join([f'`{col}`' for col in duplicates])}")
                    st.info("💡 Consider resolving duplicate column names in the 'Manage Duplicate Columns' section above before concatenating horizontally.")
            
            self.merged_df = pd.concat(dfs, axis=axis, ignore_index=ignore_index)
            return self.merged_df
        except Exception as e:
            st.error(f"❌ Error concatenating dataframes: {str(e)}")
            return None
    
    def merge_dataframes(self, left_idx, right_idx, on=None, left_on=None, right_on=None, how='inner', suffixes=('_x', '_y')):
        """Merge two dataframes on specified columns"""
        if len(self.dataframes) < 2:
            st.error("❌ Please upload at least 2 CSV files to merge!")
            return None
        
        left_df = self.dataframes[left_idx]['df'].copy()
        right_df = self.dataframes[right_idx]['df'].copy()
        
        try:
            if on:
                self.merged_df = pd.merge(left_df, right_df, on=on, how=how, suffixes=suffixes)
            elif left_on and right_on:
                self.merged_df = pd.merge(left_df, right_df, left_on=left_on, right_on=right_on, how=how, suffixes=suffixes)
            else:
                st.error("❌ Please specify merge keys!")
                return None
            return self.merged_df
        except Exception as e:
            error_msg = str(e)
            if "duplicate" in error_msg.lower():
                st.error(f"❌ Error merging dataframes: {error_msg}")
                st.info("💡 Tip: Resolve duplicate column names in the 'Manage Duplicate Columns' section above before merging.")
            else:
                st.error(f"❌ Error merging dataframes: {str(e)}")
            return None
    
    def join_dataframes(self, left_idx, right_idx, how='left', lsuffix='_left', rsuffix='_right'):
        """Join two dataframes on their index"""
        if len(self.dataframes) < 2:
            st.error("❌ Please upload at least 2 CSV files to merge!")
            return None
        
        left_df = self.dataframes[left_idx]['df'].copy()
        right_df = self.dataframes[right_idx]['df'].copy()
        
        try:
            # Check for overlapping columns (excluding index)
            overlapping_cols = set(left_df.columns).intersection(set(right_df.columns))
            
            if overlapping_cols:
                # Check if suffixes would cause conflicts
                for col in overlapping_cols:
                    new_left_name = f"{col}{lsuffix}"
                    new_right_name = f"{col}{rsuffix}"
                    
                    # Check if the suffixed names would conflict with existing columns
                    if new_left_name in left_df.columns or new_left_name in right_df.columns:
                        st.error(f"❌ Suffix conflict: Column '{new_left_name}' already exists. Please use different suffixes.")
                        return None
                    if new_right_name in left_df.columns or new_right_name in right_df.columns:
                        st.error(f"❌ Suffix conflict: Column '{new_right_name}' already exists. Please use different suffixes.")
                        return None
            
            self.merged_df = left_df.join(right_df, how=how, lsuffix=lsuffix, rsuffix=rsuffix)
            return self.merged_df
        except Exception as e:
            error_msg = str(e)
            if "duplicate columns" in error_msg.lower():
                st.error(f"❌ Error joining dataframes: {error_msg}")
                st.info("💡 Tip: Try using different suffix values or resolve duplicate columns before joining.")
            else:
                st.error(f"❌ Error joining dataframes: {str(e)}")
            return None
    
    def detect_duplicate_columns(self):
        """Detect duplicate column names across all loaded dataframes"""
        if len(self.dataframes) < 2:
            return {}
        
        # Create a dictionary to track which columns appear in which files
        column_tracker = {}
        
        for idx, file_info in enumerate(self.dataframes):
            for col in file_info['df'].columns:
                if col not in column_tracker:
                    column_tracker[col] = []
                column_tracker[col].append({
                    'file_idx': idx,
                    'file_name': file_info['name']
                })
        
        # Find columns that appear in multiple files
        duplicates = {col: files for col, files in column_tracker.items() if len(files) > 1}
        
        return duplicates
    
    def rename_column(self, file_idx, old_name, new_name):
        """Rename a column in a specific dataframe"""
        try:
            self.dataframes[file_idx]['df'].rename(columns={old_name: new_name}, inplace=True)
            return True
        except Exception as e:
            st.error(f"❌ Error renaming column: {str(e)}")
            return False
    
    def auto_resolve_duplicates(self, strategy='suffix'):
        """Automatically resolve duplicate column names"""
        duplicates = self.detect_duplicate_columns()
        
        if not duplicates:
            return True
        
        try:
            for col_name, file_list in duplicates.items():
                for idx, file_info in enumerate(file_list):
                    if strategy == 'suffix':
                        # Add file name as suffix (excluding first occurrence)
                        if idx > 0:
                            file_suffix = file_info['file_name'].replace('.csv', '').replace(' ', '_')
                            new_name = f"{col_name}_{file_suffix}"
                            self.rename_column(file_info['file_idx'], col_name, new_name)
                    elif strategy == 'prefix':
                        # Add file name as prefix (excluding first occurrence)
                        if idx > 0:
                            file_prefix = file_info['file_name'].replace('.csv', '').replace(' ', '_')
                            new_name = f"{file_prefix}_{col_name}"
                            self.rename_column(file_info['file_idx'], col_name, new_name)
            return True
        except Exception as e:
            st.error(f"❌ Error auto-resolving duplicates: {str(e)}")
            return False
    
    def render(self):
        st.title("🔗 CSV Merger")
        st.markdown("Upload multiple CSV files and merge them together")
        
        # Info about merger capabilities
        with st.expander("ℹ️ About CSV Merger"):
            st.markdown("""
            **CSV Merger** allows you to combine multiple datasets in various ways:
            
            - **Concatenate (Stack)**: Stack datasets vertically (rows) or horizontally (columns)
            - **Merge (SQL-style)**: Combine datasets using SQL-like joins on specific columns
            - **Join (Index-based)**: Join datasets based on their index values
            
            After merging, the result is automatically saved and can be used in other modules.
            """)
        
        st.markdown("---")
        
        # File upload section
        st.subheader("📤 Upload CSV Files")
        uploaded_files = st.file_uploader(
            "Choose CSV files", 
            type=['csv'], 
            accept_multiple_files=True,
            key="csv_merger_uploader"
        )
        
        if uploaded_files and len(uploaded_files) > 0:
            # Load uploaded files
            loaded_files = self.load_multiple_csvs(uploaded_files)
            
            st.success(f"✅ Successfully loaded {len(loaded_files)} CSV files")
            
            # Display info about loaded files
            st.subheader("📋 Loaded Files")
            for idx, file_info in enumerate(loaded_files):
                with st.expander(f"📄 {file_info['name']} - Shape: {file_info['shape']}"):
                    st.dataframe(file_info['df'].head(10))
            
            st.markdown("---")
            
            # Detect and handle duplicate columns
            duplicates = self.detect_duplicate_columns()
            
            if duplicates:
                st.subheader("⚠️ Duplicate Column Names Detected")
                st.warning(f"Found {len(duplicates)} column name(s) that appear in multiple files. You can rename them below to avoid conflicts.")
                
                # Quick auto-resolve options
                col1, col2, col3 = st.columns([2, 2, 1])
                with col1:
                    auto_strategy = st.selectbox(
                        "Auto-resolve strategy",
                        ["suffix", "prefix"],
                        help="Suffix: Adds file name at the end (e.g., column_file1)\nPrefix: Adds file name at the start (e.g., file1_column)"
                    )
                with col2:
                    if st.button("🔧 Auto-Resolve All Duplicates", key="auto_resolve_btn"):
                        if self.auto_resolve_duplicates(strategy=auto_strategy):
                            st.success("✅ All duplicate columns have been auto-resolved!")
                            st.rerun()
                
                with st.expander("🔧 Manage Duplicate Columns Manually", expanded=False):
                    for col_name, file_list in duplicates.items():
                        st.markdown(f"**Column: `{col_name}`** appears in:")
                        
                        # Show which files contain this column
                        for file_info in file_list:
                            st.text(f"  • {file_info['file_name']}")
                        
                        # Create rename options for each file
                        st.markdown("**Rename options:**")
                        cols = st.columns(len(file_list))
                        
                        for idx, file_info in enumerate(file_list):
                            with cols[idx]:
                                new_name = st.text_input(
                                    f"New name in {file_info['file_name']}",
                                    value=col_name,
                                    key=f"rename_{col_name}_{file_info['file_idx']}"
                                )
                                
                                if new_name != col_name:
                                    if st.button(f"✓ Apply", key=f"apply_{col_name}_{file_info['file_idx']}"):
                                        if self.rename_column(file_info['file_idx'], col_name, new_name):
                                            st.success(f"✅ Renamed '{col_name}' to '{new_name}'")
                                            st.rerun()
                        
                        st.markdown("---")
                
                # Show current column names for all files
                with st.expander("📋 View All Current Column Names"):
                    for idx, file_info in enumerate(loaded_files):
                        st.markdown(f"**{file_info['name']}:**")
                        cols_display = ", ".join([f"`{col}`" for col in file_info['df'].columns])
                        st.markdown(cols_display)
                        st.markdown("")
                
                st.markdown("---")
            else:
                st.success("✅ No duplicate column names found! All columns are unique across files.")
                st.markdown("---")
            
            # Merge options
            st.subheader("⚙️ Merge Options")
            
            merge_type = st.selectbox(
                "Select Merge Type",
                ["Concatenate (Stack)", "Merge (SQL-style)", "Join (Index-based)"]
            )
            
            if merge_type == "Concatenate (Stack)":
                st.markdown("**Concatenate** stacks dataframes vertically (rows) or horizontally (columns)")
                
                axis_option = st.radio(
                    "Select Axis",
                    ["Vertical (Stack Rows)", "Horizontal (Stack Columns)"],
                    horizontal=True
                )
                axis = 0 if axis_option == "Vertical (Stack Rows)" else 1
                
                ignore_index = st.checkbox("Reset Index", value=True)
                
                if st.button("🔗 Concatenate DataFrames", key="concat_btn"):
                    self.merged_df = self.concat_dataframes(axis=axis, ignore_index=ignore_index)
                    if self.merged_df is not None:
                        st.success(f"✅ Successfully concatenated! New shape: {self.merged_df.shape}")
                        st.dataframe(self.merged_df.head(20))
                        
                        # Save to session state
                        st.session_state["uploaded_df"] = self.merged_df
                        st.info("💾 Merged dataset saved! You can now use it in other modules.")
                        
                        # Download button
                        csv = self.merged_df.to_csv(index=False)
                        st.download_button(
                            label="📥 Download Merged CSV",
                            data=csv,
                            file_name="merged_dataset.csv",
                            mime="text/csv",
                            key="download_concat"
                        )
            
            elif merge_type == "Merge (SQL-style)":
                st.markdown("**Merge** combines dataframes using SQL-style join on specified columns")
                
                if len(loaded_files) >= 2:
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        left_idx = st.selectbox(
                            "Select Left DataFrame",
                            range(len(loaded_files)),
                            format_func=lambda x: loaded_files[x]['name']
                        )
                    
                    with col2:
                        right_idx = st.selectbox(
                            "Select Right DataFrame",
                            range(len(loaded_files)),
                            format_func=lambda x: loaded_files[x]['name']
                        )
                    
                    how = st.selectbox(
                        "Select Join Type",
                        ["inner", "left", "right", "outer"]
                    )
                    
                    # Get common columns
                    left_cols = set(loaded_files[left_idx]['df'].columns)
                    right_cols = set(loaded_files[right_idx]['df'].columns)
                    common_cols = list(left_cols.intersection(right_cols))
                    
                    merge_option = st.radio(
                        "Merge on",
                        ["Common Column", "Different Columns"],
                        horizontal=True
                    )
                    
                    if merge_option == "Common Column":
                        if common_cols:
                            on_col = st.selectbox("Select Column", common_cols)
                            
                            if st.button("🔗 Merge DataFrames", key="merge_btn"):
                                self.merged_df = self.merge_dataframes(
                                    left_idx, right_idx, on=on_col, how=how
                                )
                                if self.merged_df is not None:
                                    st.success(f"✅ Successfully merged! New shape: {self.merged_df.shape}")
                                    st.dataframe(self.merged_df.head(20))
                                    
                                    # Save to session state
                                    st.session_state["uploaded_df"] = self.merged_df
                                    st.info("💾 Merged dataset saved! You can now use it in other modules.")
                                    
                                    # Download button
                                    csv = self.merged_df.to_csv(index=False)
                                    st.download_button(
                                        label="📥 Download Merged CSV",
                                        data=csv,
                                        file_name="merged_dataset.csv",
                                        mime="text/csv",
                                        key="download_merge1"
                                    )
                        else:
                            st.warning("⚠️ No common columns found between selected dataframes")
                    
                    else:  # Different Columns
                        col1, col2 = st.columns(2)
                        with col1:
                            left_on = st.selectbox(
                                "Left Column",
                                loaded_files[left_idx]['df'].columns
                            )
                        with col2:
                            right_on = st.selectbox(
                                "Right Column",
                                loaded_files[right_idx]['df'].columns
                            )
                        
                        if st.button("🔗 Merge DataFrames", key="merge_diff_btn"):
                            self.merged_df = self.merge_dataframes(
                                left_idx, right_idx, left_on=left_on, right_on=right_on, how=how
                            )
                            if self.merged_df is not None:
                                st.success(f"✅ Successfully merged! New shape: {self.merged_df.shape}")
                                st.dataframe(self.merged_df.head(20))
                                
                                # Save to session state
                                st.session_state["uploaded_df"] = self.merged_df
                                st.info("💾 Merged dataset saved! You can now use it in other modules.")
                                
                                # Download button
                                csv = self.merged_df.to_csv(index=False)
                                st.download_button(
                                    label="📥 Download Merged CSV",
                                    data=csv,
                                    file_name="merged_dataset.csv",
                                    mime="text/csv",
                                    key="download_merge2"
                                )
            
            elif merge_type == "Join (Index-based)":
                st.markdown("**Join** combines dataframes based on their index")
                
                if len(loaded_files) >= 2:
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        left_idx = st.selectbox(
                            "Select Left DataFrame",
                            range(len(loaded_files)),
                            format_func=lambda x: loaded_files[x]['name'],
                            key="join_left"
                        )
                    
                    with col2:
                        right_idx = st.selectbox(
                            "Select Right DataFrame",
                            range(len(loaded_files)),
                            format_func=lambda x: loaded_files[x]['name'],
                            key="join_right"
                        )
                    
                    how = st.selectbox(
                        "Select Join Type",
                        ["left", "right", "outer", "inner"],
                        key="join_how"
                    )
                    
                    # Check for overlapping columns
                    left_cols = set(loaded_files[left_idx]['df'].columns)
                    right_cols = set(loaded_files[right_idx]['df'].columns)
                    overlapping = list(left_cols.intersection(right_cols))
                    
                    if overlapping:
                        st.info(f"ℹ️ These columns appear in both dataframes: {', '.join([f'`{col}`' for col in overlapping])}")
                        st.markdown("Suffixes will be added to distinguish them.")
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        # Suggest suffix based on file name
                        left_file_suffix = loaded_files[left_idx]['name'].replace('.csv', '').replace(' ', '_')
                        lsuffix = st.text_input(
                            "Left Suffix (for duplicate columns)", 
                            value=f"_{left_file_suffix}",
                            help="This suffix will be added to overlapping column names from the left dataframe"
                        )
                    with col2:
                        right_file_suffix = loaded_files[right_idx]['name'].replace('.csv', '').replace(' ', '_')
                        rsuffix = st.text_input(
                            "Right Suffix (for duplicate columns)", 
                            value=f"_{right_file_suffix}",
                            help="This suffix will be added to overlapping column names from the right dataframe"
                        )
                    
                    if st.button("🔗 Join DataFrames", key="join_btn"):
                        self.merged_df = self.join_dataframes(
                            left_idx, right_idx, how=how, lsuffix=lsuffix, rsuffix=rsuffix
                        )
                        if self.merged_df is not None:
                            st.success(f"✅ Successfully joined! New shape: {self.merged_df.shape}")
                            st.dataframe(self.merged_df.head(20))
                            
                            # Save to session state
                            st.session_state["uploaded_df"] = self.merged_df
                            st.info("💾 Merged dataset saved! You can now use it in other modules.")
                            
                            # Download button
                            csv = self.merged_df.to_csv(index=False)
                            st.download_button(
                                label="📥 Download Merged CSV",
                                data=csv,
                                file_name="merged_dataset.csv",
                                mime="text/csv",
                                key="download_join"
                            )
        
        else:
            st.info("👆 Please upload at least 2 CSV files to start merging")
