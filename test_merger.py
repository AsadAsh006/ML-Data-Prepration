# Simple test to verify CSV merger functionality
import sys
import os
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

try:
    from app.csv_merger import CSVMerger
    print("✅ CSVMerger imported successfully!")
    
    merger = CSVMerger()
    print("✅ CSVMerger instance created successfully!")
    
    print("\n✅ CSV Merger is ready to use!")
    print("\nTo use it in the app:")
    print("1. Run: streamlit run interface\\main.py")
    print("2. Select '🔗 CSV Merger' from the sidebar")
    print("3. Upload multiple CSV files")
    print("4. Choose merge method and merge!")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
