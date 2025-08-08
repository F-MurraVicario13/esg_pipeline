# ESG Signal Scoring Pipeline for Public Equities
# A comprehensive system for evaluating ESG performance through NLP and ML

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import re
import requests
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# NLP and ML imports
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
import nltk
from textblob import TextBlob

# Download NLTK data (run once)
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt', quiet=True)

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords', quiet=True)

from nltk.corpus import stopwords
from nltk.tokenize import sent_tokenize, word_tokenize

class ESGTextProcessor:
    """Advanced text processing for ESG content analysis"""
    
    def __init__(self):
        self.stop_words = set(stopwords.words('english'))
        self.esg_keywords = {
            'environmental': [
                'carbon', 'emission', 'climate', 'renewable', 'sustainable', 'pollution',
                'waste', 'water', 'energy', 'green', 'biodiversity', 'ecosystem',
                'deforestation', 'recycling', 'solar', 'wind', 'greenhouse'
            ],
            'social': [
                'diversity', 'inclusion', 'employee', 'community', 'safety', 'training',
                'human rights', 'labor', 'workplace', 'equity', 'gender', 'minority',
                'philanthropy', 'volunteer', 'education', 'health', 'wellbeing'
            ],
            'governance': [
                'board', 'transparency', 'ethics', 'compliance', 'audit', 'risk',
                'executive', 'compensation', 'shareholder', 'disclosure', 'integrity',
                'accountability', 'cybersecurity', 'data privacy', 'regulation'
            ]
        }
        
    def preprocess_text(self, text):
        """Clean and preprocess text"""
        if not isinstance(text, str):
            return ""
        
        # Convert to lowercase
        text = text.lower()
        
        # Remove special characters and digits
        text = re.sub(r'[^a-zA-Z\s]', '', text)
        
        # Remove extra whitespace
        text = ' '.join(text.split())
        
        return text
    
    def extract_esg_signals(self, text):
        """Extract ESG-related signals from text"""
        if not text:
            return {'environmental': 0, 'social': 0, 'governance': 0}
        
        text_lower = text.lower()
        signals = {}
        
        for category, keywords in self.esg_keywords.items():
            count = sum(1 for keyword in keywords if keyword in text_lower)
            signals[category] = count
            
        return signals
    
    def calculate_sentiment(self, text):
        """Calculate sentiment using TextBlob"""
        if not text:
            return 0
        
        try:
            blob = TextBlob(text)
            return blob.sentiment.polarity
        except:
            return 0

class ESGDataGenerator:
    """Generate synthetic ESG data for demonstration"""
    
    def __init__(self):
        self.companies = [
            'Apple Inc.', 'Microsoft Corp.', 'Amazon.com Inc.', 'Tesla Inc.',
            'ExxonMobil Corp.', 'Johnson & Johnson', 'Walmart Inc.',
            'JPMorgan Chase & Co.', 'Berkshire Hathaway Inc.', 'UnitedHealth Group Inc.'
        ]
        
        self.text_templates = {
            'positive': [
                "Company achieved carbon neutrality ahead of schedule with renewable energy initiatives.",
                "Diversity and inclusion programs resulted in 40% increase in underrepresented groups.",
                "Board governance enhanced with independent directors and transparent reporting.",
                "Sustainable supply chain reduces environmental impact by 30%.",
                "Employee wellbeing programs improve workplace satisfaction significantly."
            ],
            'negative': [
                "Environmental violations result in regulatory fines and cleanup costs.",
                "Workplace safety incidents raise concerns about employee protection.",
                "Executive compensation packages lack alignment with performance metrics.",
                "Data privacy breaches expose customer information security gaps.",
                "Labor practices in international operations face human rights scrutiny."
            ],
            'neutral': [
                "Company reports quarterly earnings in line with market expectations.",
                "Management discusses strategic initiatives during investor conference.",
                "Annual sustainability report provides updates on ESG metrics.",
                "Board approves dividend increase following strong financial performance.",
                "New product launches target growing market segments."
            ]
        }
    
    def generate_sample_data(self, n_samples=100):
        """Generate synthetic ESG data"""
        np.random.seed(42)
        data = []
        
        for i in range(n_samples):
            company = np.random.choice(self.companies)
            sentiment_type = np.random.choice(['positive', 'negative', 'neutral'], 
                                            p=[0.4, 0.3, 0.3])
            
            text = np.random.choice(self.text_templates[sentiment_type])
            
            # Add some noise to make it more realistic
            if np.random.random() > 0.7:
                text += " " + np.random.choice(self.text_templates['neutral'])
            
            data.append({
                'company': company,
                'text': text,
                'date': datetime.now() - timedelta(days=np.random.randint(1, 365)),
                'source': np.random.choice(['sustainability_report', 'financial_news', 'social_media']),
                'sentiment_type': sentiment_type
            })
        
        return pd.DataFrame(data)

class ESGScorer:
    """Main ESG scoring engine"""
    
    def __init__(self):
        self.text_processor = ESGTextProcessor()
        self.vectorizer = TfidfVectorizer(max_features=1000, stop_words='english')
        self.anomaly_detector = IsolationForest(contamination=0.1, random_state=42)
        self.scaler = StandardScaler()
        
    def process_documents(self, df):
        """Process documents and calculate ESG scores"""
        results = []
        
        for idx, row in df.iterrows():
            # Preprocess text
            clean_text = self.text_processor.preprocess_text(row['text'])
            
            # Extract ESG signals
            esg_signals = self.text_processor.extract_esg_signals(clean_text)
            
            # Calculate sentiment
            sentiment = self.text_processor.calculate_sentiment(clean_text)
            
            # Combine into result
            result = {
                'company': row['company'],
                'date': row['date'],
                'source': row['source'],
                'text_length': len(row['text']),
                'environmental_signals': esg_signals['environmental'],
                'social_signals': esg_signals['social'],
                'governance_signals': esg_signals['governance'],
                'sentiment_score': sentiment,
                'original_text': row['text']
            }
            
            results.append(result)
        
        return pd.DataFrame(results)
    
    def calculate_esg_scores(self, processed_df):
        """Calculate composite ESG scores"""
        # Weight ESG signals by sentiment
        processed_df['weighted_env'] = processed_df['environmental_signals'] * (1 + processed_df['sentiment_score'])
        processed_df['weighted_social'] = processed_df['social_signals'] * (1 + processed_df['sentiment_score'])
        processed_df['weighted_gov'] = processed_df['governance_signals'] * (1 + processed_df['sentiment_score'])
        
        # Calculate composite score
        processed_df['esg_composite'] = (
            processed_df['weighted_env'] * 0.35 +
            processed_df['weighted_social'] * 0.35 +
            processed_df['weighted_gov'] * 0.30
        )
        
        # Normalize scores (0-100 scale)
        for col in ['weighted_env', 'weighted_social', 'weighted_gov', 'esg_composite']:
            if processed_df[col].max() > 0:
                processed_df[f'{col}_normalized'] = (processed_df[col] / processed_df[col].max()) * 100
            else:
                processed_df[f'{col}_normalized'] = 0
        
        return processed_df
    
    def detect_greenwashing(self, processed_df):
        """Detect potential greenwashing using anomaly detection"""
        # Features for anomaly detection
        features = [
            'environmental_signals', 'social_signals', 'governance_signals',
            'sentiment_score', 'text_length'
        ]
        
        # Prepare data
        X = processed_df[features].fillna(0)
        X_scaled = self.scaler.fit_transform(X)
        
        # Detect anomalies
        anomaly_labels = self.anomaly_detector.fit_predict(X_scaled)
        processed_df['is_anomaly'] = anomaly_labels == -1
        
        # Calculate anomaly score (distance from normal behavior)
        anomaly_scores = self.anomaly_detector.decision_function(X_scaled)
        processed_df['anomaly_score'] = anomaly_scores
        
        return processed_df

def create_visualizations(df):
    """Create comprehensive ESG visualizations"""
    
    # Company ESG Scores
    company_scores = df.groupby('company').agg({
        'weighted_env_normalized': 'mean',
        'weighted_social_normalized': 'mean',
        'weighted_gov_normalized': 'mean',
        'esg_composite_normalized': 'mean'
    }).round(2)
    
    # 1. ESG Scores by Company
    fig1 = px.bar(
        company_scores.reset_index(),
        x='company',
        y=['weighted_env_normalized', 'weighted_social_normalized', 'weighted_gov_normalized'],
        title='ESG Scores by Company and Category',
        labels={'value': 'ESG Score (0-100)', 'variable': 'ESG Category'},
        color_discrete_map={
            'weighted_env_normalized': '#2E8B57',
            'weighted_social_normalized': '#4169E1', 
            'weighted_gov_normalized': '#DAA520'
        }
    )
    fig1.update_layout(xaxis_tickangle=-45, height=500)
    
    # 2. Composite ESG Ranking
    company_scores_sorted = company_scores.sort_values('esg_composite_normalized', ascending=True)
    fig2 = px.bar(
        x=company_scores_sorted['esg_composite_normalized'],
        y=company_scores_sorted.index,
        orientation='h',
        title='ESG Composite Score Ranking',
        labels={'x': 'Composite ESG Score', 'y': 'Company'},
        color=company_scores_sorted['esg_composite_normalized'],
        color_continuous_scale='RdYlGn'
    )
    fig2.update_layout(height=500)
    
    # 3. Sentiment vs ESG Signals
    fig3 = px.scatter(
        df,
        x='sentiment_score',
        y='esg_composite_normalized',
        color='company',
        size='text_length',
        title='Sentiment vs ESG Performance',
        labels={'sentiment_score': 'Sentiment Score', 'esg_composite_normalized': 'ESG Score'},
        hover_data=['source']
    )
    
    # 4. Anomaly Detection Results
    fig4 = px.scatter(
        df,
        x='environmental_signals',
        y='sentiment_score',
        color='is_anomaly',
        title='Greenwashing Detection - Environmental Claims vs Sentiment',
        labels={'is_anomaly': 'Potential Greenwashing'},
        color_discrete_map={True: 'red', False: 'blue'}
    )
    
    # 5. Time Series Analysis
    df['date'] = pd.to_datetime(df['date'])
    monthly_scores = df.set_index('date').resample('M').agg({
        'esg_composite_normalized': 'mean'
    }).reset_index()
    
    fig5 = px.line(
        monthly_scores,
        x='date',
        y='esg_composite_normalized',
        title='ESG Performance Trend Over Time',
        labels={'esg_composite_normalized': 'Average ESG Score'}
    )
    
    return fig1, fig2, fig3, fig4, fig5, company_scores

def main():
    """Main Streamlit application"""
    
    st.set_page_config(page_title="ESG Signal Scoring Pipeline", layout="wide")
    
    st.title("🌱 ESG Signal Scoring Pipeline")
    st.markdown("**Advanced NLP-based ESG Performance Analysis for Public Equities**")
    
    # Sidebar
    st.sidebar.header("Pipeline Configuration")
    
    # Initialize components
    if 'scorer' not in st.session_state:
        st.session_state.scorer = ESGScorer()
        st.session_state.data_generator = ESGDataGenerator()
    
    # Data source selection
    data_source = st.sidebar.selectbox(
        "Data Source",
        ["Generate Synthetic Data", "Upload CSV File"]
    )
    
    if data_source == "Generate Synthetic Data":
        n_samples = st.sidebar.slider("Number of Samples", 50, 500, 100)
        
        if st.sidebar.button("Generate Data"):
            with st.spinner("Generating synthetic ESG data..."):
                raw_data = st.session_state.data_generator.generate_sample_data(n_samples)
                st.session_state.raw_data = raw_data
    
    else:
        uploaded_file = st.sidebar.file_uploader("Upload CSV file", type=['csv'])
        if uploaded_file:
            st.session_state.raw_data = pd.read_csv(uploaded_file)
    
    # Process data if available
    if 'raw_data' in st.session_state:
        
        # Display raw data stats
        st.header("📊 Data Overview")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Documents", len(st.session_state.raw_data))
        with col2:
            st.metric("Unique Companies", st.session_state.raw_data['company'].nunique())
        with col3:
            st.metric("Date Range", f"{(st.session_state.raw_data['date'].max() - st.session_state.raw_data['date'].min()).days} days")
        with col4:
            st.metric("Data Sources", st.session_state.raw_data['source'].nunique())
        
        # Process documents
        if st.button("🚀 Run ESG Analysis Pipeline"):
            
            with st.spinner("Processing documents and calculating ESG scores..."):
                # Step 1: Process documents
                processed_data = st.session_state.scorer.process_documents(st.session_state.raw_data)
                
                # Step 2: Calculate ESG scores
                scored_data = st.session_state.scorer.calculate_esg_scores(processed_data)
                
                # Step 3: Detect greenwashing
                final_data = st.session_state.scorer.detect_greenwashing(scored_data)
                
                st.session_state.final_data = final_data
            
            st.success("✅ ESG analysis pipeline completed!")
        
        # Display results
        if 'final_data' in st.session_state:
            
            st.header("📈 ESG Analysis Results")
            
            # Create visualizations
            fig1, fig2, fig3, fig4, fig5, company_scores = create_visualizations(st.session_state.final_data)
            
            # Display charts
            tab1, tab2, tab3, tab4, tab5 = st.tabs([
                "ESG Scores by Category", 
                "Company Rankings", 
                "Sentiment Analysis", 
                "Greenwashing Detection",
                "Time Trends"
            ])
            
            with tab1:
                st.plotly_chart(fig1, use_container_width=True)
                
                # Top performers table
                st.subheader("Top ESG Performers")
                top_performers = company_scores.nlargest(5, 'esg_composite_normalized')
                st.dataframe(top_performers, use_container_width=True)
            
            with tab2:
                st.plotly_chart(fig2, use_container_width=True)
                
                # ESG category analysis
                st.subheader("ESG Category Analysis")
                category_avg = {
                    'Environmental': company_scores['weighted_env_normalized'].mean(),
                    'Social': company_scores['weighted_social_normalized'].mean(),
                    'Governance': company_scores['weighted_gov_normalized'].mean()
                }
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Environmental Avg", f"{category_avg['Environmental']:.1f}")
                with col2:
                    st.metric("Social Avg", f"{category_avg['Social']:.1f}")
                with col3:
                    st.metric("Governance Avg", f"{category_avg['Governance']:.1f}")
            
            with tab3:
                st.plotly_chart(fig3, use_container_width=True)
                
                # Sentiment insights
                st.subheader("Sentiment Insights")
                sentiment_stats = st.session_state.final_data.groupby('company')['sentiment_score'].agg(['mean', 'std']).round(3)
                st.dataframe(sentiment_stats, use_container_width=True)
            
            with tab4:
                st.plotly_chart(fig4, use_container_width=True)
                
                # Greenwashing alerts
                st.subheader("🚨 Greenwashing Alerts")
                anomalies = st.session_state.final_data[st.session_state.final_data['is_anomaly']]
                
                if len(anomalies) > 0:
                    for idx, row in anomalies.iterrows():
                        with st.expander(f"⚠️ {row['company']} - Anomalous ESG Signal"):
                            st.write(f"**Source:** {row['source']}")
                            st.write(f"**Anomaly Score:** {row['anomaly_score']:.3f}")
                            st.write(f"**Text:** {row['original_text']}")
                else:
                    st.info("No potential greenwashing detected in current dataset.")
            
            with tab5:
                st.plotly_chart(fig5, use_container_width=True)
                
                # Trend analysis
                st.subheader("Trend Analysis")
                recent_data = st.session_state.final_data.sort_values('date').tail(20)
                if len(recent_data) > 1:
                    # Create numeric index for correlation
                    numeric_index = pd.RangeIndex(len(recent_data))
                    trend_correlation = recent_data['esg_composite_normalized'].corr(numeric_index)
                    trend_direction = "📈 Improving" if trend_correlation > 0 else "📉 Declining"
                    st.metric("Recent Trend", trend_direction)
                else:
                    st.info("Insufficient data for trend analysis")
            
            # Detailed data table
            st.header("📋 Detailed Results")
            
            # Filter options
            col1, col2, col3 = st.columns(3)
            
            with col1:
                selected_companies = st.multiselect(
                    "Filter by Company",
                    st.session_state.final_data['company'].unique(),
                    default=list(st.session_state.final_data['company'].unique())
                )
            
            with col2:
                selected_sources = st.multiselect(
                    "Filter by Source",
                    st.session_state.final_data['source'].unique(),
                    default=list(st.session_state.final_data['source'].unique())
                )
            
            with col3:
                show_anomalies_only = st.checkbox("Show Anomalies Only")
            
            # Apply filters
            filtered_data = st.session_state.final_data[
                (st.session_state.final_data['company'].isin(selected_companies)) &
                (st.session_state.final_data['source'].isin(selected_sources))
            ]
            
            if show_anomalies_only:
                filtered_data = filtered_data[filtered_data['is_anomaly']]
            
            # Display filtered data
            display_columns = [
                'company', 'date', 'source', 'sentiment_score',
                'environmental_signals', 'social_signals', 'governance_signals',
                'esg_composite_normalized', 'is_anomaly'
            ]
            
            st.dataframe(
                filtered_data[display_columns].sort_values('esg_composite_normalized', ascending=False),
                use_container_width=True
            )
            
            # Export functionality
            st.header("💾 Export Results")
            
            col1, col2 = st.columns(2)
            
            with col1:
                if st.button("Download Detailed Results"):
                    csv = st.session_state.final_data.to_csv(index=False)
                    st.download_button(
                        label="Download CSV",
                        data=csv,
                        file_name=f"esg_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime='text/csv'
                    )
            
            with col2:
                if st.button("Download Company Scores"):
                    csv = company_scores.to_csv()
                    st.download_button(
                        label="Download CSV",
                        data=csv,
                        file_name=f"esg_company_scores_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime='text/csv'
                    )
    
    else:
        st.info("👆 Please generate synthetic data or upload a CSV file to begin the ESG analysis.")
        
        # Show sample data format
        st.header("📋 Expected Data Format")
        sample_df = pd.DataFrame({
            'company': ['Apple Inc.', 'Microsoft Corp.'],
            'text': [
                'Company achieved carbon neutrality with renewable energy initiatives.',
                'Diversity programs increased underrepresented groups by 40%.'
            ],
            'date': ['2024-01-15', '2024-02-20'],
            'source': ['sustainability_report', 'financial_news']
        })
        st.dataframe(sample_df, use_container_width=True)

if __name__ == "__main__":
    main()