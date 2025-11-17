#!/usr/bin/env python3
"""
Advanced Configuration Template for Narrative Builder
Copy and modify this file to customize the narrative builder behavior
"""

from narrative_builder import NarrativeBuilder

# ============================================================================
# CONFIGURATION PARAMETERS
# ============================================================================

# Path to your dataset (required)
DATASET_PATH = '/Users/ajaykumarpagidipally/Documents/kautilya/kaus-3/14e9e4cc-9174-48da-ad02-abb1330b48fe.json'

# Minimum source credibility rating (0-10)
# Higher = stricter quality filtering
MIN_RATING = 8.0

# Maximum articles to analyze (for performance)
MAX_ARTICLES_PER_TOPIC = 200

# Clustering similarity threshold (0-1)
# Higher = stricter, fewer clusters
SIMILARITY_THRESHOLD = 0.3

# Number of articles to include in graph (limit for performance)
GRAPH_ARTICLE_LIMIT = 100

# ============================================================================
# CUSTOM CATEGORIES FOR CLUSTERING
# ============================================================================

CUSTOM_CATEGORIES = {
    "Political Developments": [
        'election', 'vote', 'government', 'minister', 'parliament', 'bill',
        'legislation', 'senator', 'congress', 'policy', 'political'
    ],
    "Conflict & Security": [
        'conflict', 'war', 'attack', 'military', 'security', 'crisis',
        'battle', 'troops', 'defense', 'threat', 'danger'
    ],
    "Technology & Innovation": [
        'technology', 'ai', 'software', 'digital', 'tech', 'innovation',
        'algorithm', 'machine learning', 'data', 'compute', 'cyber'
    ],
    "Economic Impact": [
        'economy', 'market', 'business', 'trade', 'financial', 'investment',
        'stock', 'bank', 'profit', 'revenue', 'economic'
    ],
    "Social & Cultural": [
        'social', 'culture', 'community', 'society', 'movement', 'protest',
        'human rights', 'justice', 'discrimination', 'equality'
    ],
    "Health & Science": [
        'health', 'medical', 'vaccine', 'disease', 'doctor', 'research',
        'science', 'cancer', 'treatment', 'hospital', 'patient'
    ],
    "Environmental": [
        'environment', 'climate', 'weather', 'pollution', 'clean', 'green',
        'energy', 'nature', 'conservation', 'carbon', 'emissions'
    ],
}

# ============================================================================
# SCORING WEIGHTS
# ============================================================================

# Adjust these to change how articles are ranked by relevance

SCORING_WEIGHTS = {
    'keyword_match': 10,      # Points per keyword match
    'exact_phrase': 50,       # Points for exact topic phrase match
    'headline_match': 15,     # Boost for keywords in headline
    'recent_boost': 2,        # Points per day (recency boost)
}

# ============================================================================
# DATE FORMAT SUPPORT
# ============================================================================

SUPPORTED_DATE_FORMATS = [
    '%Y-%m-%d',                      # 2024-11-17
    '%Y-%m-%dT%H:%M:%S',            # 2024-11-17T14:30:00
    '%Y-%m-%dT%H:%M:%SZ',           # 2024-11-17T14:30:00Z
    '%d/%m/%Y',                      # 17/11/2024
    '%m/%d/%Y',                      # 11/17/2024
    '%B %d, %Y',                     # November 17, 2024
    '%b %d, %Y',                     # Nov 17, 2024
    '%Y/%m/%d',                      # 2024/11/17
    '%d-%m-%Y',                      # 17-11-2024
]

# ============================================================================
# ADVANCED EXAMPLE: CUSTOM NARRATIVE BUILDER
# ============================================================================

class CustomNarrativeBuilder(NarrativeBuilder):
    """
    Extended narrative builder with custom behavior.
    
    Usage:
        builder = CustomNarrativeBuilder(DATASET_PATH, MIN_RATING)
        builder.load_dataset()
        builder.filter_by_topic("Your Topic")
        narrative = builder.build_narrative()
    """
    
    def __init__(self, dataset_path: str, min_rating: float = 8.0):
        super().__init__(dataset_path, min_rating)
        self.categories = CUSTOM_CATEGORIES
        self.scoring = SCORING_WEIGHTS
    
    def _calculate_relevance_score(self, article, keywords, topic):
        """Override scoring with custom weights."""
        score = 0.0
        
        headline = (article.get('headline', '') or 
                   article.get('title', '')).lower()
        content = (article.get('content', '') or 
                  article.get('description', '')).lower()
        text_combined = f"{headline} {content}"
        
        # Custom keyword matching
        keyword_matches = sum(1 for kw in keywords 
                            if kw in text_combined)
        score += keyword_matches * self.scoring['keyword_match']
        
        # Custom exact phrase matching
        if topic.lower() in text_combined:
            score += self.scoring['exact_phrase']
        
        # Custom headline matching
        if any(kw in headline for kw in keywords):
            score += self.scoring['headline_match']
        
        return score
    
    def _keyword_clustering(self):
        """Use custom categories."""
        from collections import defaultdict
        clusters = defaultdict(list)
        
        for article in self.relevant_articles:
            text = (
                f"{article.get('headline', '')} "
                f"{article.get('content', '')}"
            ).lower()
            
            matched = False
            for category, keywords in self.categories.items():
                if any(keyword in text for keyword in keywords):
                    clusters[category].append(article)
                    matched = True
                    break
            
            if not matched:
                clusters["General Coverage"].append(article)
        
        result = []
        for theme, articles in clusters.items():
            result.append({
                "theme": theme,
                "article_count": len(articles),
                "articles": [
                    {
                        "headline": a.get('headline', 
                                         a.get('title', '')),
                        "source": a.get('source', 'Unknown'),
                        "date": a.get('date', ''),
                    }
                    for a in articles[:5]
                ]
            })
        
        return result


# ============================================================================
# USAGE EXAMPLES
# ============================================================================

def example_1_basic_usage():
    """Example 1: Basic narrative generation."""
    print("Example 1: Basic Usage")
    print("=" * 70)
    
    builder = NarrativeBuilder(DATASET_PATH, MIN_RATING)
    
    if builder.load_dataset():
        builder.filter_by_topic("Jubilee Hills elections")
        narrative = builder.build_narrative()
        
        print(f"Topic: {narrative['topic']}")
        print(f"Articles: {narrative['article_count']}")
        print(f"Summary: {narrative['narrative_summary'][:200]}...")


def example_2_custom_builder():
    """Example 2: Using custom builder with modified categories."""
    print("\n\nExample 2: Custom Builder")
    print("=" * 70)
    
    builder = CustomNarrativeBuilder(DATASET_PATH, MIN_RATING)
    
    if builder.load_dataset():
        builder.filter_by_topic("AI regulation")
        narrative = builder.build_narrative()
        
        print(f"Found {len(narrative['clusters'])} clusters:")
        for cluster in narrative['clusters']:
            print(f"  - {cluster['theme']}: {cluster['article_count']} articles")


def example_3_programmatic_processing():
    """Example 3: Processing multiple topics programmatically."""
    print("\n\nExample 3: Batch Processing")
    print("=" * 70)
    
    builder = NarrativeBuilder(DATASET_PATH, MIN_RATING)
    
    if builder.load_dataset():
        topics = [
            "Jubilee Hills elections",
            "Israel-Iran conflict",
            "AI regulation",
        ]
        
        results = {}
        for topic in topics:
            builder.filter_by_topic(topic)
            narrative = builder.build_narrative()
            results[topic] = {
                'article_count': narrative['article_count'],
                'clusters': len(narrative['clusters']),
                'timeline_entries': len(narrative['timeline']),
            }
        
        print("Batch Processing Results:")
        for topic, stats in results.items():
            print(f"\n{topic}:")
            for key, value in stats.items():
                print(f"  {key}: {value}")


def example_4_advanced_filtering():
    """Example 4: Advanced filtering and analysis."""
    print("\n\nExample 4: Advanced Filtering")
    print("=" * 70)
    
    # High-quality sources only
    builder = NarrativeBuilder(DATASET_PATH, min_rating=9.0)
    
    if builder.load_dataset():
        print(f"Articles with rating >= 9.0: {len(builder.articles)}")
        
        builder.filter_by_topic("Israel-Iran conflict")
        print(f"Relevant articles: {len(builder.relevant_articles)}")
        
        # Analyze distribution
        dates = {}
        for article in builder.relevant_articles:
            date = article.get('date', 'Unknown')
            dates[date] = dates.get(date, 0) + 1
        
        print("Articles per date:")
        for date, count in sorted(dates.items()):
            print(f"  {date}: {count}")


# ============================================================================
# RUN EXAMPLES
# ============================================================================

if __name__ == '__main__':
    print("\nNARRATIVE BUILDER - ADVANCED CONFIGURATION EXAMPLES")
    print("=" * 70)
    print()
    
    try:
        example_1_basic_usage()
        example_2_custom_builder()
        example_3_programmatic_processing()
        example_4_advanced_filtering()
        
        print("\n\n" + "=" * 70)
        print("✅ All examples completed successfully!")
        print("=" * 70)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
