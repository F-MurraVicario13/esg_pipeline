# ESG Data Sources and Collection Guide
# Complete implementation for gathering real ESG data

import requests
import pandas as pd
import time
import json
from bs4 import BeautifulSoup
import feedparser
import yfinance as yf
from datetime import datetime, timedelta
import os
from pathlib import Path
import re

class ESGDataCollector:
    """Comprehensive ESG data collection from multiple sources"""
    
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        self.data_dir = Path("esg_data")
        self.data_dir.mkdir(exist_ok=True)
    
    # =========================================================================
    # 1. SEC EDGAR - Sustainability Reports and 10-K Filings
    # =========================================================================
    
    def get_sec_sustainability_reports(self, company_ciks, filing_types=['10-K', '8-K', 'DEF 14A']):
        """
        Collect ESG-related sections from SEC filings
        
        Args:
            company_ciks: List of company CIK numbers
            filing_types: Types of SEC filings to search
        
        Returns:
            DataFrame with ESG-related text from SEC filings
        """
        base_url = "https://data.sec.gov/api/xbrl/companyconcept/CIK{}/us-gaap/{}.json"
        
        esg_data = []
        
        for cik in company_ciks:
            try:
                # Get company facts
                facts_url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json"
                response = requests.get(facts_url, headers=self.headers)
                
                if response.status_code == 200:
                    company_data = response.json()
                    company_name = company_data.get('entityName', f'CIK-{cik}')
                    
                    # Search for ESG-related facts
                    esg_keywords = ['environmental', 'social', 'governance', 'sustainability', 
                                  'climate', 'emission', 'diversity', 'renewable']
                    
                    facts = company_data.get('facts', {}).get('us-gaap', {})
                    
                    for fact_name, fact_data in facts.items():
                        if any(keyword in fact_name.lower() for keyword in esg_keywords):
                            for unit_type, unit_data in fact_data.get('units', {}).items():
                                for entry in unit_data:
                                    esg_data.append({
                                        'company': company_name,
                                        'cik': cik,
                                        'source': 'SEC_EDGAR',
                                        'fact_name': fact_name,
                                        'value': entry.get('val'),
                                        'date': entry.get('end'),
                                        'form': entry.get('form'),
                                        'text': f"SEC fact {fact_name}: {entry.get('val')} as of {entry.get('end')}"
                                    })
                
                time.sleep(0.1)  # Rate limiting
                
            except Exception as e:
                print(f"Error processing CIK {cik}: {e}")
        
        return pd.DataFrame(esg_data)
    
    # =========================================================================
    # 2. Corporate Sustainability Reports (Direct Scraping)
    # =========================================================================
    
    def get_sustainability_reports_urls(self):
        """
        Common patterns for finding sustainability reports on company websites
        """
        sustainability_url_patterns = [
            "/sustainability",
            "/esg",
            "/corporate-responsibility", 
            "/social-responsibility",
            "/environment",
            "/investors/sustainability",
            "/about/sustainability"
        ]
        
        return sustainability_url_patterns
    
    def scrape_sustainability_page(self, company_url, company_name):
        """
        Scrape sustainability content from company website
        
        Args:
            company_url: Base company URL
            company_name: Company name
        
        Returns:
            List of dictionaries with scraped content
        """
        sustainability_data = []
        patterns = self.get_sustainability_reports_urls()
        
        for pattern in patterns:
            try:
                url = company_url.rstrip('/') + pattern
                response = requests.get(url, headers=self.headers, timeout=10)
                
                if response.status_code == 200:
                    soup = BeautifulSoup(response.content, 'html.parser')
                    
                    # Remove script and style elements
                    for script in soup(["script", "style"]):
                        script.decompose()
                    
                    # Get text content
                    text = soup.get_text()
                    
                    # Clean up text
                    lines = (line.strip() for line in text.splitlines())
                    chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
                    text = ' '.join(chunk for chunk in chunks if chunk)
                    
                    # Filter for ESG-relevant content
                    if len(text) > 500 and any(keyword in text.lower() 
                                             for keyword in ['sustainability', 'esg', 'environment', 
                                                           'social', 'governance', 'climate']):
                        sustainability_data.append({
                            'company': company_name,
                            'source': 'sustainability_report',
                            'url': url,
                            'date': datetime.now().strftime('%Y-%m-%d'),
                            'text': text[:5000],  # Limit text length
                            'full_text': text
                        })
                        break  # Found sustainability content
                
                time.sleep(1)  # Rate limiting
                
            except Exception as e:
                print(f"Error scraping {url}: {e}")
                continue
        
        return sustainability_data
    
    # =========================================================================
    # 3. Financial News APIs
    # =========================================================================
    
    def get_news_data(self, companies, api_key=None, days_back=30):
        """
        Collect ESG-related news using various news APIs
        
        Args:
            companies: List of company names/tickers
            api_key: News API key (optional)
            days_back: Number of days to look back
        
        Returns:
            DataFrame with news articles
        """
        news_data = []
        esg_keywords = ['ESG', 'sustainability', 'climate change', 'renewable energy',
                       'diversity', 'governance', 'environmental', 'carbon neutral']
        
        # Method 1: NewsAPI (requires API key)
        if api_key:
            news_data.extend(self._get_newsapi_data(companies, api_key, esg_keywords, days_back))
        
        # Method 2: RSS Feeds (Free)
        news_data.extend(self._get_rss_news_data(companies, esg_keywords, days_back))
        
        # Method 3: Google News (Free but limited)
        news_data.extend(self._get_google_news_data(companies, esg_keywords, days_back))
        
        return pd.DataFrame(news_data)
    
    def _get_newsapi_data(self, companies, api_key, keywords, days_back):
        """Get news from NewsAPI (requires subscription)"""
        news_data = []
        base_url = "https://newsapi.org/v2/everything"
        
        for company in companies:
            for keyword in keywords:
                query = f'"{company}" AND "{keyword}"'
                
                params = {
                    'q': query,
                    'apiKey': api_key,
                    'language': 'en',
                    'sortBy': 'publishedAt',
                    'from': (datetime.now() - timedelta(days=days_back)).strftime('%Y-%m-%d')
                }
                
                try:
                    response = requests.get(base_url, params=params)
                    if response.status_code == 200:
                        articles = response.json().get('articles', [])
                        
                        for article in articles:
                            news_data.append({
                                'company': company,
                                'source': 'financial_news',
                                'title': article.get('title'),
                                'text': f"{article.get('title', '')} {article.get('description', '')}",
                                'url': article.get('url'),
                                'date': article.get('publishedAt', '').split('T')[0],
                                'publisher': article.get('source', {}).get('name')
                            })
                    
                    time.sleep(0.1)  # Rate limiting
                    
                except Exception as e:
                    print(f"NewsAPI error for {company} + {keyword}: {e}")
        
        return news_data
    
    def _get_rss_news_data(self, companies, keywords, days_back):
        """Get news from RSS feeds (free)"""
        news_data = []
        
        # Financial RSS feeds
        rss_feeds = [
            "https://feeds.reuters.com/reuters/businessNews",
            "https://www.sec.gov/cgi-bin/browse-edgar?action=getcurrent&CIK=&type=&company=&dateb=&count=40&output=atom",
            "https://www.bloomberg.com/feeds/sitemap_news.xml"
        ]
        
        for feed_url in rss_feeds:
            try:
                feed = feedparser.parse(feed_url)
                
                for entry in feed.entries:
                    title = entry.get('title', '')
                    summary = entry.get('summary', '')
                    full_text = f"{title} {summary}"
                    
                    # Check if article mentions company and ESG keywords
                    for company in companies:
                        if (company.lower() in full_text.lower() and 
                            any(keyword.lower() in full_text.lower() for keyword in keywords)):
                            
                            # Parse date
                            pub_date = entry.get('published_parsed')
                            if pub_date:
                                article_date = datetime(*pub_date[:6]).strftime('%Y-%m-%d')
                            else:
                                article_date = datetime.now().strftime('%Y-%m-%d')
                            
                            news_data.append({
                                'company': company,
                                'source': 'financial_news',
                                'title': title,
                                'text': full_text,
                                'url': entry.get('link'),
                                'date': article_date,
                                'publisher': feed.feed.get('title', 'RSS Feed')
                            })
                
            except Exception as e:
                print(f"RSS feed error for {feed_url}: {e}")
        
        return news_data
    
    def _get_google_news_data(self, companies, keywords, days_back):
        """Get news from Google News RSS (free but limited)"""
        news_data = []
        
        for company in companies:
            for keyword in keywords:
                query = f"{company} {keyword}"
                google_news_url = f"https://news.google.com/rss/search?q={query}&hl=en-US&gl=US&ceid=US:en"
                
                try:
                    feed = feedparser.parse(google_news_url)
                    
                    for entry in feed.entries[:5]:  # Limit to prevent overwhelming
                        title = entry.get('title', '')
                        summary = entry.get('summary', '')
                        
                        news_data.append({
                            'company': company,
                            'source': 'financial_news',
                            'title': title,
                            'text': f"{title} {summary}",
                            'url': entry.get('link'),
                            'date': datetime.now().strftime('%Y-%m-%d'),
                            'publisher': 'Google News'
                        })
                    
                    time.sleep(1)  # Rate limiting
                    
                except Exception as e:
                    print(f"Google News error for {company} + {keyword}: {e}")
        
        return news_data
    
    # =========================================================================
    # 4. Social Media Data (Twitter/X API)
    # =========================================================================
    
    def get_twitter_esg_data(self, companies, bearer_token=None, days_back=7):
        """
        Collect ESG-related tweets (requires Twitter API access)
        
        Args:
            companies: List of company names/handles
            bearer_token: Twitter API Bearer Token
            days_back: Number of days to look back
        
        Returns:
            List of tweet data
        """
        if not bearer_token:
            print("Twitter API requires authentication. Skipping social media data.")
            return []
        
        twitter_data = []
        base_url = "https://api.twitter.com/2/tweets/search/recent"
        
        headers = {
            'Authorization': f'Bearer {bearer_token}',
            'Content-Type': 'application/json'
        }
        
        esg_terms = ['ESG', 'sustainability', 'climate', 'renewable', 'governance']
        
        for company in companies:
            for term in esg_terms:
                query = f'({company}) ({term}) -is:retweet lang:en'
                
                params = {
                    'query': query,
                    'max_results': 100,
                    'tweet.fields': 'created_at,public_metrics,context_annotations'
                }
                
                try:
                    response = requests.get(base_url, headers=headers, params=params)
                    
                    if response.status_code == 200:
                        tweets = response.json().get('data', [])
                        
                        for tweet in tweets:
                            twitter_data.append({
                                'company': company,
                                'source': 'social_media',
                                'text': tweet.get('text'),
                                'date': tweet.get('created_at', '').split('T')[0],
                                'metrics': tweet.get('public_metrics'),
                                'platform': 'Twitter'
                            })
                    
                    time.sleep(1)  # Rate limiting
                    
                except Exception as e:
                    print(f"Twitter API error for {company} + {term}: {e}")
        
        return twitter_data
    
    # =========================================================================
    # 5. Yahoo Finance ESG Scores
    # =========================================================================
    
    def get_yahoo_esg_scores(self, tickers):
        """
        Get ESG scores from Yahoo Finance
        
        Args:
            tickers: List of stock tickers
        
        Returns:
            DataFrame with ESG scores
        """
        esg_scores = []
        
        for ticker in tickers:
            try:
                stock = yf.Ticker(ticker)
                info = stock.info
                
                # Extract ESG-related information
                esg_data = {
                    'company': info.get('longName', ticker),
                    'ticker': ticker,
                    'source': 'yahoo_finance',
                    'date': datetime.now().strftime('%Y-%m-%d'),
                    'esg_score': info.get('totalEsg'),
                    'environment_score': info.get('environmentScore'),
                    'social_score': info.get('socialScore'),
                    'governance_score': info.get('governanceScore'),
                    'controversy_score': info.get('esgPerformance'),
                    'text': f"ESG Score: {info.get('totalEsg', 'N/A')}, Environment: {info.get('environmentScore', 'N/A')}, Social: {info.get('socialScore', 'N/A')}, Governance: {info.get('governanceScore', 'N/A')}"
                }
                
                esg_scores.append(esg_data)
                time.sleep(0.1)  # Rate limiting
                
            except Exception as e:
                print(f"Error getting ESG data for {ticker}: {e}")
        
        return pd.DataFrame(esg_scores)
    
    # =========================================================================
    # 6. Comprehensive Data Collection Pipeline
    # =========================================================================
    
    def collect_all_esg_data(self, companies_info, config=None):
        """
        Comprehensive ESG data collection from all sources
        
        Args:
            companies_info: Dict with company information
                {
                    'company_name': str,
                    'ticker': str,
                    'website': str (optional),
                    'cik': int (optional)
                }
            config: Dict with API keys and configuration
                {
                    'news_api_key': str (optional),
                    'twitter_bearer_token': str (optional),
                    'days_back': int (default: 30)
                }
        
        Returns:
            DataFrame with comprehensive ESG data
        """
        if config is None:
            config = {}
        
        all_data = []
        
        print("Starting comprehensive ESG data collection...")
        
        # Extract company information
        company_names = [info['company_name'] for info in companies_info]
        tickers = [info['ticker'] for info in companies_info if 'ticker' in info]
        websites = [(info['company_name'], info['website']) 
                   for info in companies_info if 'website' in info]
        ciks = [info['cik'] for info in companies_info if 'cik' in info]
        
        # 1. Yahoo Finance ESG Scores
        print("Collecting Yahoo Finance ESG scores...")
        if tickers:
            yahoo_data = self.get_yahoo_esg_scores(tickers)
            all_data.append(yahoo_data)
        
        # 2. News Data
        print("Collecting news data...")
        news_data = self.get_news_data(
            company_names, 
            api_key=config.get('news_api_key'),
            days_back=config.get('days_back', 30)
        )
        if not news_data.empty:
            all_data.append(news_data)
        
        # 3. Sustainability Reports
        print("Scraping sustainability reports...")
        for company_name, website in websites:
            sustainability_data = self.scrape_sustainability_page(website, company_name)
            if sustainability_data:
                all_data.append(pd.DataFrame(sustainability_data))
        
        # 4. SEC Data
        print("Collecting SEC filing data...")
        if ciks:
            sec_data = self.get_sec_sustainability_reports(ciks)
            if not sec_data.empty:
                all_data.append(sec_data)
        
        # 5. Social Media Data
        print("Collecting social media data...")
        if config.get('twitter_bearer_token'):
            twitter_data = self.get_twitter_esg_data(
                company_names,
                bearer_token=config['twitter_bearer_token'],
                days_back=config.get('days_back', 7)
            )
            if twitter_data:
                all_data.append(pd.DataFrame(twitter_data))
        
        # Combine all data
        if all_data:
            combined_data = pd.concat(all_data, ignore_index=True, sort=False)
            
            # Standardize columns
            required_columns = ['company', 'text', 'date', 'source']
            for col in required_columns:
                if col not in combined_data.columns:
                    combined_data[col] = ''
            
            # Save to file
            output_file = self.data_dir / f"esg_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            combined_data.to_csv(output_file, index=False)
            print(f"Data saved to: {output_file}")
            
            return combined_data
        else:
            print("No data collected.")
            return pd.DataFrame()

# =========================================================================
# Example Usage and Configuration
# =========================================================================

def main():
    """Example usage of ESG Data Collector"""
    
    # Initialize collector
    collector = ESGDataCollector()
    
    # Define companies to analyze
    companies_info = [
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
        }
    ]
    
    # Configuration (add your API keys here)
    config = {
        'news_api_key': None,  # Get from https://newsapi.org/
        'twitter_bearer_token': None,  # Get from Twitter Developer Portal
        'days_back': 30
    }
    
    # Collect comprehensive ESG data
    esg_data = collector.collect_all_esg_data(companies_info, config)
    
    if not esg_data.empty:
        print(f"\nCollected {len(esg_data)} ESG data points")
        print(f"Data sources: {esg_data['source'].unique()}")
        print(f"Companies: {esg_data['company'].unique()}")
        
        # Display sample
        print("\nSample data:")
        print(esg_data[['company', 'source', 'date']].head(10))
        
        return esg_data
    else:
        print("No ESG data collected. Check your configuration and API keys.")
        return None

if __name__ == "__main__":
    main()