#!/usr/bin/env python3
"""
Standalone script for collecting ESG data
Run this to gather data before using the Streamlit app
"""

import sys
from pathlib import Path
from datetime import datetime
import pandas as pd

# Add project root to path
sys.path.append(str(Path(__file__).parent))

from esg_data_collector import ESGDataCollector
from config import COMPANIES, API_KEYS, DATA_CONFIG, RAW_DATA_DIR

def main():
    """Main data collection function"""
    print("🌱 Starting ESG Data Collection Pipeline")
    print("=" * 50)
    
    # Initialize collector
    collector = ESGDataCollector()
    
    # Merge configuration
    config = {**API_KEYS, **DATA_CONFIG}
    
    # Collect data
    try:
        print(f"Collecting data for {len(COMPANIES)} companies...")
        esg_data = collector.collect_all_esg_data(COMPANIES, config)
        
        if not esg_data.empty:
            # Save raw data
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            output_file = RAW_DATA_DIR / f"esg_data_{timestamp}.csv"
            esg_data.to_csv(output_file, index=False)
            
            print(f"✅ Successfully collected {len(esg_data)} ESG data points")
            print(f"📁 Data saved to: {output_file}")
            print(f"📊 Data sources: {', '.join(esg_data['source'].unique())}")
            print(f"🏢 Companies: {', '.join(esg_data['company'].unique())}")
            
            # Display summary
            print("\nData Summary:")
            print("-" * 30)
            summary = esg_data.groupby(['company', 'source']).size().unstack(fill_value=0)
            print(summary)
            
        else:
            print("❌ No data collected. Please check your configuration and API keys.")
            
    except Exception as e:
        print(f"❌ Error during data collection: {e}")
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)