#!/bin/bash
echo "🚀 Setting up ESG Pipeline..."

# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Download NLTK data
python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords')"

# Create sample data
python -c "from sample_data import create_sample_data; create_sample_data()"

# Create .gitkeep files
touch data/raw/.gitkeep
touch data/processed/.gitkeep
touch data/exports/.gitkeep

echo "✅ Setup complete!"
echo "Next steps:"
echo "1. Add your API keys to .env file"
echo "2. Run: python data_collection_script.py (optional)"
echo "3. Run: streamlit run esg_pipeline.py"