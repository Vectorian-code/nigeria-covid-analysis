# config.py
import datetime
import os

# Data Sources - use environment variable for flexibility
DATA_SOURCES = [
    "https://raw.githubusercontent.com/owid/covid-19-data/master/public/data/owid-covid-data.csv",
]

# Nigeria Specific
NIGERIA_ISO_CODE = "NGA"
COUNTRY_NAME = "Nigeria"

# Date Range
START_DATE = datetime.datetime(2020, 1, 1)
END_DATE = datetime.datetime(2022, 12, 31)

# Streamlit Config
PAGE_TITLE = "Nigeria COVID-19 Trend Analysis System"
PAGE_ICON = "🦠"
LAYOUT = "wide"