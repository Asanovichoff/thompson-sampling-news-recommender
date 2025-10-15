import random
from typing import Dict, List

class UserSimulator:
    USER_PERSONAS = {
        'tech_enthusiast': {
            'name': '👨‍💻 Tech Enthusiast',
            'preferences': {'technology': 0.8, 'world': 0.2, 'politics': 0.15},
            'description': 'Loves technology, gadgets, and innovation.'
        },
        'sports_fan': {
            'name': '⚽ Sports Fan',
            'preferences': {'sports': 0.85, 'world': 0.2, 'technology': 0.15, 'politics': 0.1},
            'description': 'Passionate about sports and athletic competitions.'
        }
    }
    
    def __init__(self, persona_type: str = 'tech_enthusiast'):
        if persona_type not in self.USER_PERSONAS:
            raise ValueError(f"Unknown persona: {persona_type}")
        
        self.persona_type = persona_type
        self.persona_data = self.USER_PERSONAS[persona_type]
        self.preferences = self.persona_data['preferences']
        self.name = self.persona_data['name']
        self.description = self.persona_data['description']
        self.articles_seen = []
        self.articles_clicked = []
    
    def will_click_article(self, article: Dict) -> bool:
        category = article.get('category', 'world')
        click_probability = self.preferences.get(category, 0.1)
        noise = random.uniform(-0.1, 0.1)
        click_probability = max(0, min(1, click_probability + noise))
        clicked = random.random() < click_probability
        
        self.articles_seen.append(article['id'])
        if clicked:
            self.articles_clicked.append(article['id'])
        return clicked
    
    def get_click_through_rate(self) -> float:
        if not self.articles_seen:
            return 0.0
        return len(self.articles_clicked) / len(self.articles_seen)
    
    def get_stats(self) -> Dict:
        return {
            'persona': self.name,
            'description': self.description,
            'articles_seen': len(self.articles_seen),
            'articles_clicked': len(self.articles_clicked),
            'click_through_rate': self.get_click_through_rate()
        }
    
    @classmethod
    def get_all_personas(cls) -> List[str]:
        return list(cls.USER_PERSONAS.keys())
    
    @classmethod
    def display_all_personas(cls):
        print("\n" + "="*80)
        print("AVAILABLE USER PERSONAS")
        print("="*80 + "\n")
        for persona_type, data in cls.USER_PERSONAS.items():
            print(f"{data['name']} - {data['description']}")
            print(f"  ID: {persona_type}\n")


if __name__ == "__main__":
    UserSimulator.display_all_personas()
    
    user = UserSimulator('tech_enthusiast')
    print(f"\nTesting: {user.name}")
    
    test_articles = [
        {'id': 0, 'title': 'AI breakthrough', 'category': 'technology'},
        {'id': 1, 'title': 'Football results', 'category': 'sports'},
        {'id': 2, 'title': 'Python release', 'category': 'technology'},
        {'id': 3, 'title': 'Political debate', 'category': 'politics'},
    ]
    
    for article in test_articles:
        clicked = user.will_click_article(article)
        status = "✓" if clicked else "✗"
        print(f"  {status} [{article['category']}] {article['title']}")
    
    stats = user.get_stats()
    print(f"\nCTR: {stats['click_through_rate']:.1%}")

