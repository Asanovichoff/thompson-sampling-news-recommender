import feedparser
from typing import List, Dict

class RSSFeedScraper:
    def __init__(self):
        self.rss_feeds = {
            'technology': ['http://rss.slashdot.org/Slashdot/slashdotMain'],
            'sports': ['http://rss.espn.com/rss/sports'],
            'world': ['http://rss.cnn.com/rss/cnn_world.rss'],
            'politics': ['http://rss.cnn.com/rss/cnn_allpolitics.rss']
        }
    
    def fetch_articles(self, max_articles_per_category: int = 15) -> List[Dict]:
        all_articles = []
        article_id = 0
        
        for category, feeds in self.rss_feeds.items():
            category_count = 0
            
            for feed_url in feeds:
                if category_count >= max_articles_per_category:
                    break
                    
                try:
                    print(f"  Fetching {category}...")
                    feed = feedparser.parse(feed_url)
                    
                    if not feed.entries:
                        print(f"    ⚠ No entries")
                        continue
                    
                    for entry in feed.entries:
                        if category_count >= max_articles_per_category:
                            break
                        
                        article = {
                            'id': article_id,
                            'title': entry.get('title', 'No Title'),
                            'category': category,
                            'source': feed.feed.get('title', 'Unknown'),
                            'url': entry.get('link', ''),
                            'published': entry.get('published', ''),
                            'summary': entry.get('summary', '')[:200] if entry.get('summary') else ''
                        }
                        
                        all_articles.append(article)
                        article_id += 1
                        category_count += 1
                    
                    print(f"    ✓ {category_count} articles")
                        
                except Exception as e:
                    print(f"    ✗ Error: {str(e)}")
                    continue
        
        return all_articles
    
    def get_articles_by_category(self, articles: List[Dict], category: str) -> List[Dict]:
        return [article for article in articles if article['category'] == category]
    
    def display_articles(self, articles: List[Dict], limit: int = 5):
        print(f"\n{'='*80}")
        print(f"Fetched {len(articles)} articles")
        print(f"{'='*80}\n")
        
        for i, article in enumerate(articles[:limit], 1):
            print(f"{i}. [{article['category'].upper()}] {article['title'][:60]}")
            print(f"   {article['source']}\n")


if __name__ == "__main__":
    print("Fetching articles...\n")
    scraper = RSSFeedScraper()
    articles = scraper.fetch_articles(max_articles_per_category=15)
    print(f"\n✓ Total: {len(articles)} articles")
    scraper.display_articles(articles, limit=10)
    
    categories = {}
    for article in articles:
        categories[article['category']] = categories.get(article['category'], 0) + 1
    
    print(f"{'='*80}")
    for category, count in sorted(categories.items()):
        print(f"  {category}: {count}")

