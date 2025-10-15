"""
Interactive Streamlit App for Thompson Sampling News Recommender
Watch the algorithm learn user preferences in real-time!
"""

import streamlit as st
import matplotlib.pyplot as plt
from rss_scraper import RSSFeedScraper
from user_simulator import UserSimulator
from thompson_recommender import ThompsonSamplingRecommender, RandomRecommender
from visualizer import RecommenderVisualizer
import time

# Page configuration
st.set_page_config(
    page_title="News Recommender - Thompson Sampling",
    page_icon="📰",
    layout="wide"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #2E86AB;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-container {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        text-align: center;
    }
    .article-card {
        background-color: white;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #2E86AB;
        margin-bottom: 1rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if 'initialized' not in st.session_state:
    st.session_state.initialized = False
    st.session_state.articles = []
    st.session_state.ts_recommender = None
    st.session_state.random_recommender = None
    st.session_state.user = None
    st.session_state.round_number = 0
    st.session_state.auto_run = False

# Header
st.markdown('<div class="main-header">📰 Thompson Sampling News Recommender</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Watch AI learn your reading preferences in real-time!</div>', unsafe_allow_html=True)

# Sidebar
st.sidebar.title("⚙️ Configuration")

# Initialize system
if not st.session_state.initialized:
    st.sidebar.info("👇 Configure and start the system")
    
    # Select user persona
    personas = UserSimulator.get_all_personas()
    persona_names = {
        'tech_enthusiast': '👨‍💻 Tech Enthusiast',
        'sports_fan': '⚽ Sports Fan'
    }
    
    selected_persona = st.sidebar.selectbox(
        "Select User Persona",
        personas,
        format_func=lambda x: persona_names.get(x, x)
    )
    
    # Show persona description
    user_temp = UserSimulator(selected_persona)
    st.sidebar.info(f"**{user_temp.name}**\n\n{user_temp.description}")
    
    if st.sidebar.button("🚀 Start System", type="primary"):
        with st.spinner("Fetching news articles..."):
            # Fetch articles
            scraper = RSSFeedScraper()
            st.session_state.articles = scraper.fetch_articles(max_articles_per_category=15)
            
            # Initialize user
            st.session_state.user = UserSimulator(selected_persona)
            
            # Initialize recommenders
            st.session_state.ts_recommender = ThompsonSamplingRecommender(st.session_state.articles)
            st.session_state.random_recommender = RandomRecommender(st.session_state.articles)
            
            st.session_state.initialized = True
            st.session_state.round_number = 0
            
        st.sidebar.success(f"✓ System initialized with {len(st.session_state.articles)} articles!")
        st.rerun()

else:
    # System controls
    st.sidebar.success("✅ System Active")
    st.sidebar.markdown(f"**Current User:** {st.session_state.user.name}")
    st.sidebar.markdown(f"**Round:** {st.session_state.round_number}")
    
    st.sidebar.markdown("---")
    
    # Single step button
    if st.sidebar.button("➡️ Next Recommendation", type="primary"):
        # Thompson Sampling
        ts_article, ts_clicked = st.session_state.ts_recommender.recommend_and_update(st.session_state.user)
        
        # Random (using copy of user state)
        user_copy = UserSimulator(st.session_state.user.persona_type)
        user_copy.articles_seen = st.session_state.user.articles_seen.copy()
        user_copy.articles_clicked = st.session_state.user.articles_clicked.copy()
        random_article, random_clicked = st.session_state.random_recommender.recommend_and_update(user_copy)
        
        st.session_state.round_number += 1
        st.rerun()
    
    # Auto-run controls
    col1, col2 = st.sidebar.columns(2)
    with col1:
        if st.button("▶️ Auto Run"):
            st.session_state.auto_run = True
    with col2:
        if st.button("⏸️ Pause"):
            st.session_state.auto_run = False
    
    # Batch run
    batch_size = st.sidebar.slider("Batch Run Size", 10, 100, 50, 10)
    if st.sidebar.button(f"⚡ Run {batch_size} Rounds"):
        progress_bar = st.sidebar.progress(0)
        for i in range(batch_size):
            # Thompson Sampling
            st.session_state.ts_recommender.recommend_and_update(st.session_state.user)
            
            # Random
            user_copy = UserSimulator(st.session_state.user.persona_type)
            user_copy.articles_seen = st.session_state.user.articles_seen.copy()
            user_copy.articles_clicked = st.session_state.user.articles_clicked.copy()
            st.session_state.random_recommender.recommend_and_update(user_copy)
            
            st.session_state.round_number += 1
            progress_bar.progress((i + 1) / batch_size)
        
        st.sidebar.success(f"✓ Completed {batch_size} rounds!")
        st.rerun()
    
    st.sidebar.markdown("---")
    
    # Reset button
    if st.sidebar.button("🔄 Reset System"):
        st.session_state.initialized = False
        st.session_state.auto_run = False
        st.rerun()

# Main content
if st.session_state.initialized:
    # Performance metrics
    st.markdown("### 📊 Performance Metrics")
    
    ts_stats = st.session_state.ts_recommender.get_performance_summary()
    random_stats = st.session_state.random_recommender.get_performance_summary()
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Thompson Sampling CTR",
            f"{ts_stats['overall_ctr']:.1%}",
            f"+{ts_stats['total_clicks']} clicks"
        )
    
    with col2:
        st.metric(
            "Random Strategy CTR",
            f"{random_stats['overall_ctr']:.1%}",
            f"+{random_stats['total_clicks']} clicks"
        )
    
    with col3:
        improvement = ((ts_stats['overall_ctr'] - random_stats['overall_ctr']) / random_stats['overall_ctr'] * 100) if random_stats['overall_ctr'] > 0 else 0
        st.metric(
            "Improvement",
            f"{improvement:.1f}%",
            "Thompson Sampling"
        )
    
    with col4:
        st.metric(
            "Total Rounds",
            st.session_state.round_number,
            f"{ts_stats['unique_articles_shown']} unique articles"
        )
    
    st.markdown("---")
    
    # Visualizations
    if st.session_state.round_number > 0:
        st.markdown("### 📈 Real-Time Analytics")
        
        # Create tabs for different visualizations
        tab1, tab2, tab3, tab4 = st.tabs(["📉 Learning Curve", "📊 CTR Over Time", "📰 Top Articles", "🏷️ Category Performance"])
        
        viz = RecommenderVisualizer()
        
        with tab1:
            st.markdown("**Cumulative Clicks Comparison**")
            fig = viz.plot_learning_curve(st.session_state.ts_recommender, st.session_state.random_recommender)
            st.pyplot(fig)
            plt.close()
            
            st.info("💡 **Insight:** The gap between the lines shows how much better Thompson Sampling performs. A wider gap means faster learning!")
        
        with tab2:
            st.markdown("**Click-Through Rate Evolution**")
            fig = viz.plot_ctr_over_time(st.session_state.ts_recommender, st.session_state.random_recommender, window_size=10)
            st.pyplot(fig)
            plt.close()
            
            st.info("💡 **Insight:** Watch how Thompson Sampling's CTR improves over time as it learns user preferences!")
        
        with tab3:
            st.markdown("**Most Recommended Articles**")
            fig = viz.plot_article_distribution(st.session_state.ts_recommender, st.session_state.articles, top_n=10)
            st.pyplot(fig)
            plt.close()
            
            st.info("💡 **Insight:** Articles that get recommended more often are those the algorithm learned users prefer!")
        
        with tab4:
            st.markdown("**Performance by Category**")
            fig = viz.plot_category_performance(st.session_state.ts_recommender, st.session_state.articles)
            st.pyplot(fig)
            plt.close()
            
            st.info("💡 **Insight:** Categories with higher CTR match the user's persona preferences!")
        
        st.markdown("---")
        
        # Article statistics table
        with st.expander("📋 View Detailed Article Statistics"):
            article_stats = st.session_state.ts_recommender.get_article_stats()
            
            import pandas as pd
            df = pd.DataFrame(article_stats)
            df['ctr'] = df['ctr'].apply(lambda x: f"{x:.1%}")
            df = df[['category', 'title', 'times_shown', 'times_clicked', 'ctr']]
            df.columns = ['Category', 'Title', 'Shown', 'Clicked', 'CTR']
            
            st.dataframe(df, use_container_width=True, height=400)
    
    else:
        st.info("👆 Click 'Next Recommendation' or 'Auto Run' to start the simulation!")

else:
    # Welcome screen
    st.markdown("### 🎯 How It Works")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        **1️⃣ Choose a Persona**
        
        Select from 2 user types:
        - 👨‍💻 Tech Enthusiast
        - ⚽ Sports Fan
        
        Each has unique reading preferences!
        """)
    
    with col2:
        st.markdown("""
        **2️⃣ Watch It Learn**
        
        Thompson Sampling uses Bayesian inference to:
        - Explore different articles
        - Exploit successful patterns
        - Maximize user engagement
        """)
    
    with col3:
        st.markdown("""
        **3️⃣ Compare Results**
        
        See real-time comparison with random selection:
        - Learning curves
        - CTR improvements
        - Category preferences
        """)
    
    st.markdown("---")
    
    st.markdown("### 📚 About Thompson Sampling")
    
    st.markdown("""
    **Thompson Sampling** is a Bayesian approach to the multi-armed bandit problem. It balances exploration and exploitation by:
    
    1. **Maintaining belief distributions** about each article's quality (Beta distribution)
    2. **Sampling from these distributions** to select which article to recommend
    3. **Updating beliefs** based on user feedback (click/no-click)
    
    This approach is particularly effective because it:
    - ✅ Naturally handles uncertainty
    - ✅ Adapts quickly to user preferences
    - ✅ Minimizes showing irrelevant content
    - ✅ Maximizes user engagement over time
    """)
    
    st.info("👈 Configure your simulation in the sidebar to get started!")

# Auto-run logic
if st.session_state.get('auto_run', False) and st.session_state.initialized:
    time.sleep(0.5)
    
    # Run one round
    st.session_state.ts_recommender.recommend_and_update(st.session_state.user)
    
    user_copy = UserSimulator(st.session_state.user.persona_type)
    user_copy.articles_seen = st.session_state.user.articles_seen.copy()
    user_copy.articles_clicked = st.session_state.user.articles_clicked.copy()
    st.session_state.random_recommender.recommend_and_update(user_copy)
    
    st.session_state.round_number += 1
    st.rerun()

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666; padding: 1rem;'>
    <p>📰 Thompson Sampling News Recommender | Built with Streamlit</p>
    <p><em>Demonstrating reinforcement learning for personalized content recommendation</em></p>
</div>
""", unsafe_allow_html=True)

