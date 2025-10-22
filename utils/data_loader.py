# utils/data_loader.py
import pandas as pd
import numpy as np
import requests
from io import StringIO
import streamlit as st
from config import DATA_SOURCES, NIGERIA_ISO_CODE, START_DATE, END_DATE


@st.cache_data(ttl=3600)  # Cache for 1 hour
def load_covid_data():
    """
    Main function to load Nigeria COVID-19 data
    """
    st.info("🌐 Loading Nigeria COVID-19 data...")

    # Try online sources first
    for i, url in enumerate(DATA_SOURCES, 1):
        try:
            st.write(f"📥 Attempting source {i}/{len(DATA_SOURCES)}...")
            df = try_load_data(url)

            if df is not None and not df.empty:
                st.success("✅ Data loaded successfully!")
                nigeria_df = process_nigeria_data(df)
                return nigeria_df

        except Exception as e:
            st.warning(f"Source {i} failed: {e}")
            continue

    # Fallback to sample data
    st.error("🚨 Online sources failed. Using sample data.")
    return create_sample_nigeria_data()


def try_load_data(url):
    """Attempt to load data from a URL"""
    response = requests.get(url, timeout=30)
    response.raise_for_status()  # Raise error if bad response

    # Load the CSV data
    df = pd.read_csv(StringIO(response.text))

    # Basic validation
    required_cols = ['date', 'location', 'new_cases', 'total_cases']
    if not all(col in df.columns for col in required_cols):
        raise ValueError("Missing required columns")

    return df


def process_nigeria_data(df):
    """Extract and process Nigeria data"""
    # Filter for Nigeria
    nigeria_df = df[df['location'] == 'Nigeria'].copy()

    if nigeria_df.empty:
        raise ValueError("No Nigeria data found in dataset")

    # Convert and filter dates
    nigeria_df['date'] = pd.to_datetime(nigeria_df['date'])
    mask = (nigeria_df['date'] >= START_DATE) & (nigeria_df['date'] <= END_DATE)
    nigeria_df = nigeria_df.loc[mask]

    # Set index and sort
    nigeria_df.set_index('date', inplace=True)
    nigeria_df.sort_index(inplace=True)

    # Create derived metrics
    nigeria_df = create_derived_metrics(nigeria_df)

    return nigeria_df


def create_derived_metrics(df):
    """Create analysis metrics"""
    # Rolling averages
    df['new_cases_7day_avg'] = df['new_cases'].rolling(window=7, min_periods=1).mean()
    df['new_deaths_7day_avg'] = df['new_deaths'].rolling(window=7, min_periods=1).mean()

    # Case fatality rate
    df['case_fatality_rate'] = (df['total_deaths'] / df['total_cases']) * 100
    df['case_fatality_rate'] = df['case_fatality_rate'].replace([np.inf, -np.inf], np.nan)

    # Fill missing values
    df.ffill(inplace=True)
    df.fillna(0, inplace=True)

    return df


def create_sample_nigeria_data():
    """Create realistic sample data for Nigeria"""
    st.info("📊 Generating realistic Nigeria sample data...")

    # Create date range
    dates = pd.date_range(start='2020-02-27', end='2022-12-31', freq='D')

    # Create sample data
    data = []
    for i, date in enumerate(dates):
        # Simple wave pattern
        day_of_year = date.dayofyear

        # Simulate waves
        wave1 = 200 * np.exp(-((day_of_year - 180) ** 2) / 2000)
        wave2 = 800 * np.exp(-((day_of_year - 380) ** 2) / 3000)
        wave3 = 400 * np.exp(-((day_of_year - 560) ** 2) / 2500)

        new_cases = max(10, int(wave1 + wave2 + wave3 + np.random.poisson(20)))

        if i == 0:
            total_cases = new_cases
            total_deaths = max(1, int(new_cases * 0.02))
        else:
            total_cases = data[-1]['total_cases'] + new_cases
            fatality_rate = 0.02 * (0.8 ** (i / 100))
            new_deaths = max(0, int(new_cases * fatality_rate))
            total_deaths = data[-1]['total_deaths'] + new_deaths

        data.append({
            'date': date,
            'location': 'Nigeria',
            'new_cases': new_cases,
            'total_cases': total_cases,
            'new_deaths': new_deaths,
            'total_deaths': total_deaths,
        })

    df = pd.DataFrame(data)
    df.set_index('date', inplace=True)
    df = create_derived_metrics(df)

    return df


def get_summary_statistics(df):
    """Calculate key summary stats"""
    if df.empty:
        return {}

    return {
        'total_cases': df['total_cases'].max(),
        'total_deaths': df['total_deaths'].max(),
        'peak_cases': df['new_cases'].max(),
        'peak_cases_date': df['new_cases'].idxmax().strftime('%Y-%m-%d'),
        'avg_fatality_rate': df['case_fatality_rate'].mean(),
        'data_start': df.index.min().strftime('%Y-%m-%d'),
        'data_end': df.index.max().strftime('%Y-%m-%d')
    }


def detect_infection_waves(df):
    """
    Detect and characterize COVID-19 infection waves in Nigeria
    """
    if df.empty or 'new_cases' not in df.columns:
        return {}

    # Define wave periods based on Nigeria's actual pandemic timeline
    waves = {
        'first_wave': {'start': '2020-06-01', 'end': '2020-08-31', 'name': 'First Wave (Mid-2020)'},
        'second_wave': {'start': '2020-12-01', 'end': '2021-02-28', 'name': 'Second Wave (Delta Variant)'},
        'third_wave': {'start': '2021-07-01', 'end': '2021-09-30', 'name': 'Third Wave (Mid-2021)'},
        'fourth_wave': {'start': '2021-12-01', 'end': '2022-01-31', 'name': 'Fourth Wave (Omicron)'}
    }

    wave_analysis = {}

    for wave_key, wave_info in waves.items():
        try:
            wave_data = df.loc[wave_info['start']:wave_info['end']]

            if not wave_data.empty and wave_data['new_cases'].max() > 0:
                wave_analysis[wave_key] = {
                    'name': wave_info['name'],
                    'period': f"{wave_info['start']} to {wave_info['end']}",
                    'peak_cases': int(wave_data['new_cases'].max()),
                    'peak_date': wave_data['new_cases'].idxmax().strftime('%Y-%m-%d'),
                    'total_cases': int(wave_data['new_cases'].sum()),
                    'total_deaths': int(wave_data['new_deaths'].sum()) if 'new_deaths' in wave_data.columns else 0,
                    'duration_days': len(wave_data)
                }

                # Calculate fatality rate if available
                if 'case_fatality_rate' in wave_data.columns:
                    wave_analysis[wave_key]['avg_fatality_rate'] = round(wave_data['case_fatality_rate'].mean(), 2)

        except Exception as e:
            print(f"Warning: Could not analyze {wave_key}: {e}")
            continue

    return wave_analysis


def analyze_vaccination_impact(df):
    """
    Analyze the impact of vaccination on COVID-19 trends
    """
    if df.empty:
        return {}

    # Nigeria started vaccinations in March 2021
    vaccination_start = '2021-03-01'

    # Split data into pre-vaccination and post-vaccination periods
    pre_vaccine = df[df.index < vaccination_start]
    post_vaccine = df[df.index >= vaccination_start]

    if pre_vaccine.empty or post_vaccine.empty:
        return {}

    analysis = {
        'vaccination_start': vaccination_start,
        'pre_vaccine_period': f"{pre_vaccine.index.min().strftime('%Y-%m-%d')} to {pre_vaccine.index.max().strftime('%Y-%m-%d')}",
        'post_vaccine_period': f"{post_vaccine.index.min().strftime('%Y-%m-%d')} to {post_vaccine.index.max().strftime('%Y-%m-%d')}",
    }

    # Compare key metrics
    if 'new_cases' in df.columns:
        analysis['pre_vaccine_avg_cases'] = pre_vaccine['new_cases'].mean()
        analysis['post_vaccine_avg_cases'] = post_vaccine['new_cases'].mean()
        analysis['cases_change_pct'] = ((analysis['post_vaccine_avg_cases'] - analysis['pre_vaccine_avg_cases']) /
                                        analysis['pre_vaccine_avg_cases']) * 100

    if 'new_deaths' in df.columns:
        analysis['pre_vaccine_avg_deaths'] = pre_vaccine['new_deaths'].mean()
        analysis['post_vaccine_avg_deaths'] = post_vaccine['new_deaths'].mean()
        analysis['deaths_change_pct'] = ((analysis['post_vaccine_avg_deaths'] - analysis['pre_vaccine_avg_deaths']) /
                                         analysis['pre_vaccine_avg_deaths']) * 100

    if 'case_fatality_rate' in df.columns:
        analysis['pre_vaccine_avg_cfr'] = pre_vaccine['case_fatality_rate'].mean()
        analysis['post_vaccine_avg_cfr'] = post_vaccine['case_fatality_rate'].mean()
        analysis['cfr_change_pct'] = ((analysis['post_vaccine_avg_cfr'] - analysis['pre_vaccine_avg_cfr']) / analysis[
            'pre_vaccine_avg_cfr']) * 100

    # Vaccination progress if available
    vaccine_columns = [col for col in df.columns if 'vaccin' in col.lower() and not df[col].isna().all()]
    if vaccine_columns:
        analysis['vaccination_metrics'] = {}
        for col in vaccine_columns:
            analysis['vaccination_metrics'][col] = df[col].max()

    return analysis

