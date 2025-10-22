# notebooks/test_data.py
import sys
import os

# Add the parent directory to Python path so it can find utils
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.data_loader import load_covid_data, get_summary_statistics


def test_data_loading():
    print("🧪 Testing Nigeria data loader...")

    # We need to handle Streamlit context for caching
    import streamlit as st

    df = load_covid_data()

    print(f"✅ Data loaded successfully!")
    print(f"📊 Shape: {df.shape}")
    print(f"📅 Date range: {df.index.min()} to {df.index.max()}")

    if 'location' in df.columns:
        print(f"📍 Location: {df['location'].iloc[0]}")

    summary = get_summary_statistics(df)
    print(f"📈 Total cases: {summary.get('total_cases', 'N/A'):,}")
    print(f"💀 Total deaths: {summary.get('total_deaths', 'N/A'):,}")

    # Show first few rows
    print(f"\n📋 First 3 records:")
    print(df.head(3))

    return df


if __name__ == "__main__":
    test_data_loading()