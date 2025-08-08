# 🌱 ESG Signal Scoring Pipeline

A comprehensive **Environmental, Social, and Governance (ESG)** data analysis and scoring system for public equities. This pipeline leverages Natural Language Processing (NLP) and Machine Learning to evaluate ESG performance through automated text analysis, sentiment scoring, and greenwashing detection.

## 🎯 Project Overview

The ESG Signal Scoring Pipeline is designed to help investors, analysts, and researchers evaluate the ESG performance of companies through:

- **Automated data collection** from multiple sources (SEC filings, news, social media, sustainability reports)
- **Advanced text processing** using NLP techniques
- **ESG signal extraction** and scoring algorithms
- **Greenwashing detection** using machine learning
- **Interactive visualizations** and dashboards
- **Real-time analysis** capabilities

## ✨ Key Features

### 🔍 Data Collection
- **SEC EDGAR Integration**: Automated collection of ESG-related sections from 10-K, 8-K, and DEF 14A filings
- **News API Integration**: Real-time ESG news monitoring and analysis
- **Social Media Monitoring**: Twitter and other social platform ESG sentiment analysis
- **Sustainability Reports**: Direct scraping of corporate sustainability pages
- **Financial Data**: Yahoo Finance ESG scores and financial metrics

### 🤖 AI-Powered Analysis
- **NLP Processing**: Advanced text preprocessing and tokenization
- **Sentiment Analysis**: ESG-specific sentiment scoring using TextBlob
- **Keyword Extraction**: ESG signal detection across Environmental, Social, and Governance categories
- **Anomaly Detection**: Isolation Forest for detecting unusual ESG patterns
- **Clustering Analysis**: K-means clustering for ESG performance grouping

### 📊 Visualization & Reporting
- **Interactive Dashboards**: Streamlit-based web interface
- **Real-time Charts**: Plotly-powered visualizations
- **ESG Score Tracking**: Historical performance monitoring
- **Comparative Analysis**: Company-to-company ESG benchmarking
- **Risk Assessment**: ESG risk identification and scoring

### 🛡️ Greenwashing Detection
- **Pattern Recognition**: Machine learning-based greenwashing detection
- **Sentiment Discrepancy Analysis**: Identifying mismatches between claims and sentiment
- **Keyword Frequency Analysis**: Detecting overuse of ESG buzzwords
- **Temporal Analysis**: Tracking ESG claims over time

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- pip package manager
- Git

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd esg_pipeline
   ```

2. **Run the setup script**
   ```bash
   chmod +x setup.sh
   ./setup.sh
   ```

3. **Activate the virtual environment**
   ```bash
   source venv/bin/activate
   ```

4. **Install dependencies** (if not done by setup script)
   ```bash
   pip install -r requirements.txt
   ```

5. **Download NLTK data**
   ```bash
   python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords')"
   ```

### Running the Application

1. **Start the Streamlit app**
   ```bash
   streamlit run esg_pipeline.py
   ```

2. **Access the application**
   - Open your browser and go to: `http://localhost:8501`
   - The application will automatically open in your default browser

## 📁 Project Structure

```
esg_pipeline/
├── 📄 esg_pipeline.py          # Main Streamlit application
├── 📄 esg_data_collector.py    # Data collection modules
├── 📄 data_collection_script.py # Standalone data collection
├── 📄 sample_data.py           # Sample data generation
├── 📄 config.py                # Configuration settings
├── 📄 requirements.txt         # Python dependencies
├── 📄 setup.sh                 # Setup script
├── 📄 README.md               # This file
├── 📁 data/                   # Data storage
│   ├── 📁 raw/               # Raw collected data
│   ├── 📁 processed/         # Processed data
│   └── 📁 exports/           # Exported reports
├── 📁 venv/                  # Virtual environment
└── 📄 sample_data.csv        # Sample data file
```

## 🔧 Configuration

### Environment Variables
Create a `.env` file in the project root with your API keys:

```env
# API Keys (optional - for enhanced data collection)
NEWS_API_KEY=your_news_api_key
TWITTER_BEARER_TOKEN=your_twitter_token
ALPHA_VANTAGE_KEY=your_alpha_vantage_key
POLYGON_KEY=your_polygon_key
```

### Default Companies
The system comes pre-configured with major companies:
- Apple Inc. (AAPL)
- Microsoft Corporation (MSFT)
- Tesla Inc. (TSLA)
- Amazon.com Inc. (AMZN)
- Alphabet Inc. (GOOGL)

## 📊 Usage Guide

### 1. Data Collection
```python
from esg_data_collector import ESGDataCollector

# Initialize collector
collector = ESGDataCollector()

# Collect ESG data for companies
companies_info = [
    {'company_name': 'Apple Inc.', 'ticker': 'AAPL', 'cik': 320193}
]
esg_data = collector.collect_all_esg_data(companies_info)
```

### 2. ESG Analysis
```python
from esg_pipeline import ESGScorer

# Initialize scorer
scorer = ESGScorer()

# Process and score ESG data
processed_data = scorer.process_documents(esg_data)
esg_scores = scorer.calculate_esg_scores(processed_data)
```

### 3. Greenwashing Detection
```python
# Detect potential greenwashing
greenwashing_results = scorer.detect_greenwashing(processed_data)
```

## 🎨 Features in Detail

### ESG Signal Extraction
The system identifies ESG-related signals using keyword-based analysis:

**Environmental Keywords:**
- carbon, emission, climate, renewable, sustainable, pollution, waste, water, energy, green, biodiversity, ecosystem, deforestation, recycling, solar, wind, greenhouse

**Social Keywords:**
- diversity, inclusion, employee, community, safety, training, human rights, labor, workplace, equity, gender, minority, philanthropy, volunteer, education, health, wellbeing

**Governance Keywords:**
- board, transparency, ethics, compliance, audit, risk, executive, compensation, shareholder, disclosure, integrity, accountability, cybersecurity, data privacy, regulation

### Scoring Methodology
- **Environmental Score**: 35% weight
- **Social Score**: 35% weight  
- **Governance Score**: 30% weight

Scores are calculated using:
- Keyword frequency analysis
- Sentiment analysis
- Text complexity metrics
- Temporal patterns

## 🔍 API Reference

### ESGTextProcessor
```python
processor = ESGTextProcessor()

# Preprocess text
clean_text = processor.preprocess_text(raw_text)

# Extract ESG signals
signals = processor.extract_esg_signals(text)

# Calculate sentiment
sentiment = processor.calculate_sentiment(text)
```

### ESGDataCollector
```python
collector = ESGDataCollector()

# Collect SEC data
sec_data = collector.get_sec_sustainability_reports([320193, 789019])

# Collect news data
news_data = collector.get_news_data(companies, api_key)

# Collect Twitter data
twitter_data = collector.get_twitter_esg_data(companies, bearer_token)
```

### ESGScorer
```python
scorer = ESGScorer()

# Process documents
processed = scorer.process_documents(dataframe)

# Calculate scores
scores = scorer.calculate_esg_scores(processed)

# Detect greenwashing
greenwashing = scorer.detect_greenwashing(processed)
```

## 🛠️ Development

### Adding New Data Sources
1. Extend the `ESGDataCollector` class
2. Implement new collection methods
3. Add configuration options in `config.py`
4. Update the main collection pipeline

### Customizing ESG Keywords
Edit the `esg_keywords` dictionary in `ESGTextProcessor`:
```python
self.esg_keywords = {
    'environmental': ['your', 'custom', 'keywords'],
    'social': ['your', 'custom', 'keywords'],
    'governance': ['your', 'custom', 'keywords']
}
```

### Adding New Visualizations
1. Create new visualization functions in `esg_pipeline.py`
2. Add them to the Streamlit interface
3. Update the main dashboard

## 📈 Performance

- **Data Processing**: Handles 10,000+ documents efficiently
- **Real-time Analysis**: Sub-second response times for queries
- **Scalability**: Modular design supports horizontal scaling
- **Memory Usage**: Optimized for large datasets

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **NLTK**: Natural language processing capabilities
- **Streamlit**: Interactive web application framework
- **Plotly**: Data visualization library
- **scikit-learn**: Machine learning algorithms
- **TextBlob**: Sentiment analysis
- **yfinance**: Financial data collection

## 📞 Support

For support and questions:
- Create an issue in the GitHub repository
- Check the documentation in the code comments
- Review the example usage in the sample data

## 🔄 Version History

- **v1.0.0**: Initial release with core ESG analysis features
- **v1.1.0**: Added greenwashing detection
- **v1.2.0**: Enhanced data collection and visualization
- **v1.3.0**: Improved NLP processing and scoring algorithms

---

**🌱 Building a Sustainable Future Through Data-Driven ESG Analysis**
