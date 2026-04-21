# Investly - Vietnam Stock Market Dashboard

Investly is a modern, real-time web dashboard for tracking and analyzing the Vietnam Stock Market. Built with a sleek, Apple-inspired UI (using NiceGUI and TailwindCSS), the platform provides advanced visualizations, live data fetching through `vnstock3`, and AI-integrated sentiment analysis tools.

## ✨ Key Features

- **Real-Time Market Dashboard**: Live tracking of major HOSE stocks with a beautifully designed Treemap. Block sizes represent the estimated trading value, and colors depict the stock's percentage change.
<img width="1465" height="830" alt="image" src="https://github.com/user-attachments/assets/dda8f922-2c9a-4184-ad80-ebc0ea69eccd" />

- **Technical Charting**: Candlestick charts for individual stock tickers over custom timeframes (1M, 3M, 6M, 1Y).
- **News & Community Sentiment**: Scrape news and F319 community discussions. Uses AI to analyze the overall sentiment (Positive/Negative/Neutral) and extract key highlights and risks.
<img width="1470" height="832" alt="image" src="https://github.com/user-attachments/assets/212b8473-0411-4c2b-b2f4-1c992dd3cddf" />

- **AI Financial Assistant**: A built-in iMessage-style AI chat interface to help answer questions about the stock market.

## 🏗 Technology Stack

- **Python 3.x**
- **NiceGUI**: High-performance, web-based UI framework for Python.
- **VnStock (vnstock3)**: Open-source Python library to pull live & historical data from Vietnamese securities protocols (VNDIRECT, TCBS).
- **ECharts (Highcharts via NiceGUI)**: For rendering interactive Treemaps, Line Charts, and Candlestick visuals.
- **Tailwind CSS**: Built into NiceGUI for styling the Apple-like user interface.

## 🚀 Getting Started

### 1. Requirements & Setup

Make sure you have Python installed. Clone the repository and install the initial dependencies:

```bash
# Clone the repository
git clone https://github.com/your-username/investly.git
cd investly

# (Optional but recommended) Create a virtual environment
python3 -m venv venv
source venv/bin/activate  # on Windows use: venv\Scripts\activate

# Install strictly required dependencies
pip install -r requirements.txt
```

### 2. Configure Environment

Rename or create a `.env` file in the root directory to store your API keys (for AI features like Sentiment Analysis and Chat):

```env
OPENAI_API_KEY=your_openai_api_key_here
# Or Anthropic API Key depending on your fin_gpt configuration
```

### 3. Run the App

Start the NiceGUI server by running the main Python file:

```bash
python3 main.py
```

The application will start, and you can visit the dashboard by opening your browser to `http://localhost:8080` (or whichever port is assigned via NiceGUI terminal logs).

## 🗂 Project Structure

```
├── main.py                    # Entry point of the NiceGUI application
├── requirements.txt           # Project dependencies
├── .env                       # Environment variables (API Keys)
├── components/
│   └── menu.py                # Reusable navigation menu and dark mode toggles
├── pages/
│   ├── all_stocks.py          # Dashboard homepage, Treemap, Index Line Charts
│   ├── chat_page.py           # AI Assistant chat interface
│   ├── news_page.py           # News aggregator and AI sentiment analysis
│   ├── trading_page.py        # Candlestick charting and technical view
│   └── finance_page.py        # General financial metrics 
└── services/
    ├── fin_gpt.py             # Integration with LLM APIs for the AI Assistant
    ├── news_scraper.py        # Web scrapers for articles and F319 forums
    └── sentiment_analyzer.py  # Prompt logic to evaluate market sentiment
```

## 📜 License

Distributed under the MIT License. See `LICENSE` for more information.
