# Health_Data_Repository_Old

This project is a two-part pipeline for scraping company websites and analyzing their health data practices. It uses Firecrawl for web scraping, ChromaDB for vector storage, and OpenAI's GPT-4o-mini for structured data analysis.

# 📦 Project Structure
## File	Description:

**Scrape_Companies_with_NewsFilter.py:** Script to crawl a list of URLs, scrape their content, and store it in a ChromaDB vector database.

**Analyze_and_Create.py:** Script to process the stored documents, analyze them with OpenAI, and generate a structured JSON report.
# 🚀 Features
Focused Crawling: Intelligently limits content from blog/news sections to avoid information overload while ensuring key pages are captured.

Structured Data Extraction: Uses a sophisticated prompt to extract standardized information on data types, accessibility, transparency, and monetization models.

Vector Storage: Leverages ChromaDB for efficient storage and retrieval of scraped document chunks.

Comprehensive Reporting: Outputs a detailed JSON report with analysis for each company website.

🛠️ Installation & Setup
Clone the repository

bash
git clone <your-repo-url>
cd <your-repo-directory>
Install required Python packages

bash
pip install firecrawl-py chromadb openai requests
Configure API Keys
Before running, you must set your API keys directly in the scripts:

In crawler.py: Replace "Your_API_Key" with your actual Firecrawl API key.

In analyzer.py: Replace "Your_API_Key" with your actual OpenAI API key.

For a more secure practice, use environment variables instead of hardcoding keys.

# 📖 Usage
Step 1: Run the Crawler
Populate the urls list in crawler.py with the websites you want to analyze, then run:

bash
python crawler.py
This will scrape the sites and store the content in a local ChromaDB collection.

Step 2: Run the Analyzer
After crawling is complete, run the analysis script:

bash
python analyzer.py
This will process all documents in the ChromaDB collection, send them for analysis to OpenAI, and generate a final report.

# 📊 Output
The analyzer generates a detailed JSON file (health_data_accessibility_report.json) with a structured analysis for each company URL, including:

Company Name & Services

Data Types and Categories Handled

Transparency Level and Access Methods

Dataset Availability and Monetization Model

Client/Partner Information and Contact Details

# ⚙️ Configuration
Crawling Limits: Adjust the RESTRICTED_PATHS dictionary and global limit/maxDepth in crawler.py to control the crawl scope.

Analysis Schema: Modify the system prompt in the analyze_with_openai function in analyzer.py to change the extracted fields or criteria.

# 🔒 Important Note
This code is configured with placeholder API keys ("Your_API_Key"). You must replace these with your own valid keys before the scripts will function.

