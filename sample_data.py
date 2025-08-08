# Create sample_data.py to generate test data
import pandas as pd
from datetime import datetime, timedelta
import numpy as np

def create_sample_data():
    """Create sample ESG data for testing"""
    
    companies = ['Apple Inc.', 'Microsoft Corp.', 'Tesla Inc.', 'Amazon.com Inc.']
    sources = ['sustainability_report', 'financial_news', 'social_media']
    
    # Sample ESG-related texts
    sample_texts = [
        "Company achieved carbon neutrality through renewable energy initiatives and sustainable practices.",
        "Diversity and inclusion programs resulted in 40% increase in underrepresented groups in leadership.",
        "Board governance enhanced with independent directors and transparent ESG reporting framework.",
        "Environmental violations result in regulatory fines and mandatory cleanup procedures.",
        "Workplace safety incidents raise concerns about employee protection and corporate responsibility.",
        "Executive compensation packages lack alignment with long-term sustainability performance metrics.",
        "Sustainable supply chain reduces environmental impact by 30% through circular economy principles.",
        "Employee wellbeing programs significantly improve workplace satisfaction and retention rates.",
        "Data privacy breaches expose vulnerabilities in cybersecurity and customer information protection.",
        "Community investment programs support local education and environmental conservation initiatives."
    ]
    
    # Generate sample data
    data = []
    np.random.seed(42)  # For reproducible results
    
    for i in range(100):
        company = np.random.choice(companies)
        source = np.random.choice(sources)
        text = np.random.choice(sample_texts)
        date = datetime.now() - timedelta(days=np.random.randint(1, 365))
        
        data.append({
            'company': company,
            'text': text,
            'date': date.strftime('%Y-%m-%d'),
            'source': source
        })
    
    df = pd.DataFrame(data)
    df.to_csv('sample_data.csv', index=False)
    print("✅ Sample data created: sample_data.csv")
    return df

if __name__ == "__main__":
    create_sample_data()