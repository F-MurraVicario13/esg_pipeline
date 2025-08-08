import os
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables
load_dotenv()

# Project paths
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
EXPORTS_DIR = DATA_DIR / "exports"

# Create directories if they don't exist
for dir_path in [DATA_DIR, RAW_DATA_DIR, PROCESSED_DATA_DIR, EXPORTS_DIR]:
    dir_path.mkdir(exist_ok=True)

# API Configuration
API_KEYS = {
    'news_api_key': os.getenv('NEWS_API_KEY'),
    'twitter_bearer_token': os.getenv('TWITTER_BEARER_TOKEN'),
    'alpha_vantage_key': os.getenv('ALPHA_VANTAGE_KEY'),
    'polygon_key': os.getenv('POLYGON_KEY')
}

# Data Collection Settings
DATA_CONFIG = {
    'days_back': 30,
    'max_articles_per_company': 50,
    'rate_limit_delay': 1.0,
    'use_sec_data': True,
    'use_yahoo_finance': True,
    'use_rss_feeds': True,
    'use_web_scraping': True
}

# Companies to analyze
COMPANIES = [
    {
        'company_name': 'Apple Inc.',
        'ticker': 'AAPL',
        'website': 'https://www.apple.com',
        'cik': 320193
    },
    {
        'company_name': 'Microsoft Corporation',
        'ticker': 'MSFT',
        'website': 'https://www.microsoft.com',
        'cik': 789019
    },
    {
        'company_name': 'Tesla Inc.',
        'ticker': 'TSLA',
        'website': 'https://www.tesla.com',
        'cik': 1318605
    },
    {
        'company_name': 'Amazon.com Inc.',
        'ticker': 'AMZN',
        'website': 'https://www.amazon.com',
        'cik': 1018724
    },
    {
        'company_name': 'Alphabet Inc.',
        'ticker': 'GOOGL',
        'website': 'https://www.google.com',
        'cik': 1652044
    }
]

# ESG Scoring Weights
ESG_WEIGHTS = {
    'environmental': 0.35,
    'social': 0.35,
    'governance': 0.30
}

# Streamlit Configuration
STREAMLIT_CONFIG = {
    'page_title': 'ESG Signal Scoring Pipeline',
    'page_icon': '🌱',
    'layout': 'wide',
    'initial_sidebar_state': 'expanded'
}