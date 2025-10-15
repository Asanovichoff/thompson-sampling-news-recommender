import random
from typing import List, Dict, Tuple

class ThompsonSamplingRecommender:
    def __init__(self, articles: List[Dict]):
        self.articles = articles
        self.n_articles = len(articles)
        self.successes = [0] * self.n_articles
        self.failures = [0] * self.n_articles
        self.recommendations_history = []
        self.clicks_history = []
        self.reward_history = []
        self.total_reward = 0
        
    def select_article(self) -> int:
        sampled_values = []
        for i in range(self.n_articles):
            alpha = self.successes[i] + 1
            beta = self.failures[i] + 1
            sampled_value = random.betavariate(alpha, beta)
            sampled_values.append(sampled_value)
        return sampled_values.index(max(sampled_values))
    
    def update(self, article_idx: int, clicked: bool):
        if clicked:
            self.successes[article_idx] += 1
            self.total_reward += 1
        else:
            self.failures[article_idx] += 1
        
        self.recommendations_history.append(article_idx)
        self.clicks_history.append(1 if clicked else 0)
        self.reward_history.append(self.total_reward)
    
    def recommend_and_update(self, user_simulator) -> Tuple[Dict, bool]:
        article_idx = self.select_article()
        article = self.articles[article_idx]
        clicked = user_simulator.will_click_article(article)
        self.update(article_idx, clicked)
        return article, clicked
    
    def get_article_stats(self) -> List[Dict]:
        stats = []
        for i, article in enumerate(self.articles):
            total_shows = self.successes[i] + self.failures[i]
            ctr = self.successes[i] / total_shows if total_shows > 0 else 0
            stats.append({
                'article_id': article['id'],
                'title': article['title'],
                'category': article['category'],
                'times_shown': total_shows,
                'times_clicked': self.successes[i],
                'ctr': ctr
            })
        return sorted(stats, key=lambda x: x['times_shown'], reverse=True)
    
    def get_performance_summary(self) -> Dict:
        total = len(self.recommendations_history)
        return {
            'total_recommendations': total,
            'total_clicks': self.total_reward,
            'overall_ctr': self.total_reward / total if total > 0 else 0,
            'unique_articles_shown': len(set(self.recommendations_history))
        }


class RandomRecommender:
    def __init__(self, articles: List[Dict]):
        self.articles = articles
        self.n_articles = len(articles)
        self.recommendations_history = []
        self.clicks_history = []
        self.reward_history = []
        self.total_reward = 0
        
    def select_article(self) -> int:
        return random.randint(0, self.n_articles - 1)
    
    def update(self, article_idx: int, clicked: bool):
        if clicked:
            self.total_reward += 1
        self.recommendations_history.append(article_idx)
        self.clicks_history.append(1 if clicked else 0)
        self.reward_history.append(self.total_reward)
    
    def recommend_and_update(self, user_simulator) -> Tuple[Dict, bool]:
        article_idx = self.select_article()
        article = self.articles[article_idx]
        clicked = user_simulator.will_click_article(article)
        self.update(article_idx, clicked)
        return article, clicked
    
    def get_performance_summary(self) -> Dict:
        total = len(self.recommendations_history)
        return {
            'total_recommendations': total,
            'total_clicks': self.total_reward,
            'overall_ctr': self.total_reward / total if total > 0 else 0,
            'unique_articles_shown': len(set(self.recommendations_history))
        }


if __name__ == "__main__":
    from rss_scraper import RSSFeedScraper
    from user_simulator import UserSimulator
    
    print("Fetching articles...")
    scraper = RSSFeedScraper()
    articles = scraper.fetch_articles(max_articles_per_category=15)
    print(f"✓ {len(articles)} articles\n")
    
    user = UserSimulator('tech_enthusiast')
    print(f"User: {user.name}\n")
    
    ts_recommender = ThompsonSamplingRecommender(articles)
    random_recommender = RandomRecommender(articles)
    
    n_rounds = 100
    print(f"Running {n_rounds} rounds...\n")
    
    for _ in range(n_rounds):
        ts_recommender.recommend_and_update(user)
        user_copy = UserSimulator('tech_enthusiast')
        user_copy.articles_seen = user.articles_seen.copy()
        user_copy.articles_clicked = user.articles_clicked.copy()
        random_recommender.recommend_and_update(user_copy)
    
    ts_stats = ts_recommender.get_performance_summary()
    random_stats = random_recommender.get_performance_summary()
    
    print("="*80)
    print(f"🎯 Thompson Sampling: {ts_stats['overall_ctr']:.1%} CTR ({ts_stats['total_clicks']} clicks)")
    print(f"🎲 Random: {random_stats['overall_ctr']:.1%} CTR ({random_stats['total_clicks']} clicks)")
    
    improvement = ((ts_stats['overall_ctr'] - random_stats['overall_ctr']) / random_stats['overall_ctr'] * 100) if random_stats['overall_ctr'] > 0 else 0
    print(f"📈 Improvement: {improvement:.1f}%\n")
    
    print("Top 5 Articles:")
    for i, stat in enumerate(ts_recommender.get_article_stats()[:5], 1):
        print(f"{i}. [{stat['category']}] {stat['title'][:50]} - {stat['ctr']:.0%} CTR")

