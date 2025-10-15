import matplotlib.pyplot as plt
import numpy as np
from typing import List, Dict
from matplotlib.patches import Patch

class RecommenderVisualizer:
    @staticmethod
    def plot_learning_curve(ts_recommender, random_recommender, save_path: str = None):
        plt.figure(figsize=(12, 6))
        
        rounds = range(1, len(ts_recommender.reward_history) + 1)
        plt.plot(rounds, ts_recommender.reward_history, label='Thompson Sampling', linewidth=2, color='#2E86AB')
        plt.plot(rounds, random_recommender.reward_history, label='Random Selection', linewidth=2, color='#A23B72', linestyle='--')
        
        plt.xlabel('Recommendations', fontsize=12)
        plt.ylabel('Cumulative Clicks', fontsize=12)
        plt.title('Learning Curve', fontsize=14, fontweight='bold')
        plt.legend(fontsize=11)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        return plt
    
    @staticmethod
    def plot_ctr_over_time(ts_recommender, random_recommender, window_size: int = 10, save_path: str = None):
        def moving_average(data, window):
            cumsum = np.cumsum(np.insert(data, 0, 0))
            return (cumsum[window:] - cumsum[:-window]) / window
        
        plt.figure(figsize=(12, 6))
        ts_ma = moving_average(ts_recommender.clicks_history, window_size)
        random_ma = moving_average(random_recommender.clicks_history, window_size)
        rounds = range(window_size, len(ts_recommender.clicks_history) + 1)
        
        plt.plot(rounds, ts_ma, label='Thompson Sampling', linewidth=2, color='#2E86AB')
        plt.plot(rounds, random_ma, label='Random Selection', linewidth=2, color='#A23B72', linestyle='--')
        
        plt.xlabel('Recommendations', fontsize=12)
        plt.ylabel(f'CTR (MA, window={window_size})', fontsize=12)
        plt.title('CTR Over Time', fontsize=14, fontweight='bold')
        plt.legend(fontsize=11)
        plt.grid(True, alpha=0.3)
        plt.ylim(0, 1)
        plt.gca().yaxis.set_major_formatter(plt.FuncFormatter(lambda y, _: f'{y:.0%}'))
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        return plt
    
    @staticmethod
    def plot_article_distribution(recommender, articles: List[Dict], top_n: int = 15, save_path: str = None):
        article_stats = recommender.get_article_stats()[:top_n]
        titles = [stat['title'][:35] + '...' if len(stat['title']) > 35 else stat['title'] for stat in article_stats]
        times_shown = [stat['times_shown'] for stat in article_stats]
        categories = [stat['category'] for stat in article_stats]
        
        category_colors = {'technology': '#2E86AB', 'sports': '#F18F01', 'world': '#C73E1D', 'politics': '#8B8C89'}
        colors = [category_colors.get(cat, '#888888') for cat in categories]
        
        plt.figure(figsize=(12, 8))
        bars = plt.barh(range(len(titles)), times_shown, color=colors, alpha=0.7)
        plt.yticks(range(len(titles)), titles, fontsize=9)
        plt.xlabel('Times Recommended', fontsize=12)
        plt.title(f'Top {top_n} Articles', fontsize=14, fontweight='bold')
        plt.grid(axis='x', alpha=0.3)
        
        for i, count in enumerate(times_shown):
            plt.text(count, i, f'  {count}', va='center', fontsize=9)
        
        plt.tight_layout()
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        return plt
    
    @staticmethod
    def plot_category_performance(recommender, articles: List[Dict], save_path: str = None):
        category_stats = {}
        for idx in recommender.recommendations_history:
            category = articles[idx]['category']
            if category not in category_stats:
                category_stats[category] = {'shown': 0, 'clicked': 0}
        
        for i, idx in enumerate(recommender.recommendations_history):
            category = articles[idx]['category']
            category_stats[category]['shown'] += 1
            if recommender.clicks_history[i] == 1:
                category_stats[category]['clicked'] += 1
        
        categories, ctrs, counts = [], [], []
        for category, stats in category_stats.items():
            categories.append(category.capitalize())
            ctr = stats['clicked'] / stats['shown'] if stats['shown'] > 0 else 0
            ctrs.append(ctr)
            counts.append(stats['shown'])
        
        sorted_data = sorted(zip(categories, ctrs, counts), key=lambda x: x[1], reverse=True)
        categories, ctrs, counts = zip(*sorted_data) if sorted_data else ([], [], [])
        colors = plt.cm.RdYlGn([ctr for ctr in ctrs])
        
        plt.figure(figsize=(12, 6))
        bars = plt.bar(range(len(categories)), ctrs, color=colors, alpha=0.7)
        plt.xticks(range(len(categories)), categories, fontsize=11)
        plt.ylabel('Click-Through Rate', fontsize=12)
        plt.title('CTR by Category', fontsize=14, fontweight='bold')
        plt.ylim(0, 1)
        plt.grid(axis='y', alpha=0.3)
        plt.gca().yaxis.set_major_formatter(plt.FuncFormatter(lambda y, _: f'{y:.0%}'))
        
        for i, (ctr, count) in enumerate(zip(ctrs, counts)):
            plt.text(i, ctr + 0.02, f'{ctr:.0%}\n({count})', ha='center', va='bottom', fontsize=9)
        
        plt.tight_layout()
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        return plt
    
    @staticmethod
    def create_dashboard(ts_recommender, random_recommender, articles: List[Dict], user_name: str = "User", save_path: str = None):
        fig = plt.figure(figsize=(16, 12))
        fig.suptitle(f'Thompson Sampling News Recommender - Performance Dashboard\nUser: {user_name}', 
                    fontsize=16, fontweight='bold')
        
        # Create grid
        gs = fig.add_gridspec(3, 2, hspace=0.3, wspace=0.3)
        
        # 1. Learning Curve
        ax1 = fig.add_subplot(gs[0, :])
        rounds = range(1, len(ts_recommender.reward_history) + 1)
        ax1.plot(rounds, ts_recommender.reward_history, 
                label='Thompson Sampling', linewidth=2, color='#2E86AB')
        ax1.plot(rounds, random_recommender.reward_history, 
                label='Random Selection', linewidth=2, color='#A23B72', linestyle='--')
        ax1.set_xlabel('Number of Recommendations')
        ax1.set_ylabel('Cumulative Clicks')
        ax1.set_title('Learning Curve', fontweight='bold')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # 2. CTR Over Time
        ax2 = fig.add_subplot(gs[1, 0])
        window_size = 10
        def moving_average(data, window):
            cumsum = np.cumsum(np.insert(data, 0, 0))
            return (cumsum[window:] - cumsum[:-window]) / window
        
        ts_ma = moving_average(ts_recommender.clicks_history, window_size)
        random_ma = moving_average(random_recommender.clicks_history, window_size)
        rounds = range(window_size, len(ts_recommender.clicks_history) + 1)
        
        ax2.plot(rounds, ts_ma, label='Thompson Sampling', linewidth=2, color='#2E86AB')
        ax2.plot(rounds, random_ma, label='Random Selection', linewidth=2, color='#A23B72', linestyle='--')
        ax2.set_xlabel('Recommendations')
        ax2.set_ylabel('CTR (Moving Avg)')
        ax2.set_title(f'CTR Over Time (window={window_size})', fontweight='bold')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        ax2.set_ylim(0, 1)
        ax2.yaxis.set_major_formatter(plt.FuncFormatter(lambda y, _: f'{y:.0%}'))
        
        # 3. Performance Comparison
        ax3 = fig.add_subplot(gs[1, 1])
        ts_stats = ts_recommender.get_performance_summary()
        random_stats = random_recommender.get_performance_summary()
        
        strategies = ['Thompson\nSampling', 'Random']
        ctrs = [ts_stats['overall_ctr'], random_stats['overall_ctr']]
        colors_bar = ['#2E86AB', '#A23B72']
        
        bars = ax3.bar(strategies, ctrs, color=colors_bar, alpha=0.7)
        ax3.set_ylabel('Click-Through Rate')
        ax3.set_title('Overall CTR Comparison', fontweight='bold')
        ax3.set_ylim(0, 1)
        ax3.yaxis.set_major_formatter(plt.FuncFormatter(lambda y, _: f'{y:.0%}'))
        ax3.grid(axis='y', alpha=0.3)
        
        for bar, ctr in zip(bars, ctrs):
            height = bar.get_height()
            ax3.text(bar.get_x() + bar.get_width()/2., height + 0.02,
                    f'{ctr:.1%}', ha='center', va='bottom', fontweight='bold')
        
        # 4. Category Performance
        ax4 = fig.add_subplot(gs[2, :])
        category_stats = {}
        
        for idx in ts_recommender.recommendations_history:
            article = articles[idx]
            category = article['category']
            if category not in category_stats:
                category_stats[category] = {'shown': 0, 'clicked': 0}
        
        for i, idx in enumerate(ts_recommender.recommendations_history):
            article = articles[idx]
            category = article['category']
            category_stats[category]['shown'] += 1
            if ts_recommender.clicks_history[i] == 1:
                category_stats[category]['clicked'] += 1
        
        categories = []
        ctrs_cat = []
        
        for category, stats in category_stats.items():
            categories.append(category.capitalize())
            ctr = stats['clicked'] / stats['shown'] if stats['shown'] > 0 else 0
            ctrs_cat.append(ctr)
        
        sorted_data = sorted(zip(categories, ctrs_cat), key=lambda x: x[1], reverse=True)
        categories, ctrs_cat = zip(*sorted_data) if sorted_data else ([], [])
        
        colors_cat = plt.cm.RdYlGn([ctr for ctr in ctrs_cat])
        bars = ax4.bar(range(len(categories)), ctrs_cat, color=colors_cat, alpha=0.7)
        ax4.set_xticks(range(len(categories)))
        ax4.set_xticklabels(categories)
        ax4.set_ylabel('Click-Through Rate')
        ax4.set_title('CTR by Category', fontweight='bold')
        ax4.set_ylim(0, 1)
        ax4.yaxis.set_major_formatter(plt.FuncFormatter(lambda y, _: f'{y:.0%}'))
        ax4.grid(axis='y', alpha=0.3)
        
        for i, (bar, ctr) in enumerate(zip(bars, ctrs_cat)):
            ax4.text(i, ctr + 0.02, f'{ctr:.0%}', ha='center', va='bottom', fontsize=9)
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        return fig


if __name__ == "__main__":
    from rss_scraper import RSSFeedScraper
    from user_simulator import UserSimulator
    from thompson_recommender import ThompsonSamplingRecommender, RandomRecommender
    
    scraper = RSSFeedScraper()
    articles = scraper.fetch_articles(max_articles_per_category=15)
    user = UserSimulator('tech_enthusiast')
    ts_recommender = ThompsonSamplingRecommender(articles)
    random_recommender = RandomRecommender(articles)
    
    print("Running 200 rounds...")
    for _ in range(200):
        ts_recommender.recommend_and_update(user)
        user_copy = UserSimulator('tech_enthusiast')
        user_copy.articles_seen = user.articles_seen.copy()
        user_copy.articles_clicked = user.articles_clicked.copy()
        random_recommender.recommend_and_update(user_copy)
    
    viz = RecommenderVisualizer()
    viz.create_dashboard(ts_recommender, random_recommender, articles, user_name=user.name)
    print("✓ Dashboard created")
    plt.show()

