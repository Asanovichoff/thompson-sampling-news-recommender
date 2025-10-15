# Thompson Sampling News Recommender

An intelligent news recommendation system using **Thompson Sampling** algorithm. Demonstrates how Bayesian reinforcement learning learns user preferences and maximizes engagement.

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run web app
streamlit run app.py

# Or test components
python3 thompson_recommender.py
```

## Features

- **Thompson Sampling Algorithm** - Bayesian approach to content recommendation
- **Real RSS Feeds** - Fetches live articles from Slashdot, CNN, ESPN
- **User Simulation** - 2 personas with distinct preferences (Tech vs Sports)
- **Interactive Web App** - Built with Streamlit
- **Real-Time Visualizations** - 4 chart types showing algorithm learning
- **Performance Comparison** - Thompson Sampling vs Random selection

## How It Works

Thompson Sampling solves the exploration-exploitation dilemma:

1. **Initialize** - Start with uniform prior Beta(1,1) for each article
2. **Sample** - Draw from Beta distribution for each article
3. **Select** - Recommend article with highest sampled value
4. **Update** - Update Beta parameters based on user click/no-click

### Why Thompson Sampling?

- Naturally balances exploration vs exploitation
- Fast learning (adapts within 15-25 recommendations)
- Handles uncertainty with probability distributions
- Simple and effective

## Performance

Typical results (100 rounds):
- **Thompson Sampling**: 55-65% CTR
- **Random Selection**: 30-40% CTR
- **Improvement**: 50-80% better

## Project Structure

```
news_article_recommender/
├── app.py                    # Streamlit web interface
├── rss_scraper.py           # RSS feed fetcher
├── user_simulator.py        # User behavior simulator
├── thompson_recommender.py  # Thompson Sampling algorithm
├── visualizer.py            # Charts and visualizations
└── requirements.txt         # Dependencies
```

## User Personas

**👨‍💻 Tech Enthusiast**
- Technology: 80% CTR
- World: 20% CTR
- Politics: 15% CTR

**⚽ Sports Fan**
- Sports: 85% CTR
- World: 20% CTR
- Technology: 15% CTR

## RSS Sources

- Technology: Slashdot
- Sports: ESPN
- World: CNN
- Politics: CNN

~15 articles per category, ~45-60 total

## Web App Usage

1. **Select Persona** - Choose Tech Enthusiast or Sports Fan
2. **Start System** - Fetches articles from RSS feeds
3. **Run Simulation**:
   - Single step: "Next Recommendation"
   - Auto-run: Watch learning in real-time
   - Batch: Run 50-100 rounds quickly
4. **View Results** - 4 visualization tabs:
   - Learning Curve
   - CTR Over Time
   - Top Articles
   - Category Performance

## Customization

### Add RSS Feed

Edit `rss_scraper.py`:
```python
self.rss_feeds = {
    'technology': ['http://rss.slashdot.org/...'],
    'your_category': ['https://your-feed-url.xml'],
}
```

### Add User Persona

Edit `user_simulator.py`:
```python
USER_PERSONAS = {
    'your_persona': {
        'name': '🎯 Your Name',
        'preferences': {'technology': 0.7, 'sports': 0.3},
        'description': 'Your description'
    }
}
```

## Algorithm Details

**Beta Distribution Parameters:**
- α (alpha) = successes + 1
- β (beta) = failures + 1
- Prior: Beta(1, 1) - uniform distribution

**Update Rule:**
- Click → α = α + 1
- No Click → β = β + 1

**Selection:**
- Sample θ ~ Beta(α, β) for each article
- Select article with max(θ)

## Example Output

```
Fetching articles...
  ✓ technology: 15 articles
  ✓ world: 15 articles
  ✓ politics: 15 articles

User: 👨‍💻 Tech Enthusiast

Running 100 rounds...

🎯 Thompson Sampling: 59.0% CTR (59 clicks)
🎲 Random: 37.0% CTR (37 clicks)
📈 Improvement: 59.5%

Top Articles:
1. DC Comics AI - 93% CTR
2. Windows XP Key - 100% CTR
3. Solar Panels - 71% CTR
```

## Requirements

- Python 3.7+
- feedparser
- numpy
- matplotlib
- pandas
- streamlit

## Use Cases

This approach works for:
- News/content recommendation
- A/B testing optimization
- Ad placement
- Product recommendations
- Email subject line testing
- App feature experimentation

## Technical Notes

- **Complexity**: O(n) per recommendation, n = number of articles
- **Memory**: O(n) for storing Beta parameters
- **Learning Speed**: Typically 15-25 iterations to converge
- **Scalability**: Works well with 20-100 items

## Troubleshooting

**RSS feeds showing "No entries"?**
- Some feeds may be temporarily unavailable
- System works with available feeds
- Currently using reliable sources (Slashdot, CNN)

**Low CTR?**
- Normal if user preferences don't match available articles
- Try different personas
- Algorithm still demonstrates learning even with lower CTR

**Streamlit not opening?**
- Check terminal for URL (usually localhost:8501)
- Ensure port 8501 is not in use

## License

MIT License - Free to use and modify

## Acknowledgments

- RSS feeds from Slashdot, CNN, ESPN
- Thompson Sampling: [Original Paper](https://proceedings.neurips.cc/paper/2011/file/e53a0a2978c28872a4505bdb51db06dc-Paper.pdf)
- Built with Python, Streamlit, Matplotlib

---

**Built to demonstrate Thompson Sampling in action** | Clean, simple, effective
