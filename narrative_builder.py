#!/usr/bin/env python3
"""
Story Extraction Engine for News Corpora
Processes JSON news sources, applies credibility thresholds,
identifies topic-relevant content, and synthesizes narrative structures.
"""

import json
import argparse
import sys
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Set, Tuple
from collections import defaultdict
import re

# NLP imports for semantic analysis
try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    import numpy as np
    HAS_ML = True
except ImportError:
    HAS_ML = False
    print("Warning: scikit-learn not available. Using basic text matching.", file=sys.stderr)


class NarrativeBuilder:
    """Synthesizes structured story frameworks from news article collections."""
    
    def __init__(self, dataset_path: str, min_rating: float = 8.0):
        """Initialize with dataset path and minimum quality threshold."""
        self.dataset_path = Path(dataset_path)
        self.min_rating = min_rating
        self.articles = []
        self.topic = ""
        self.relevant_articles = []
        
    def load_dataset(self) -> bool:
        """Load and filter the news dataset efficiently."""
        print(f"Loading dataset from {self.dataset_path}...", file=sys.stderr)
        
        if not self.dataset_path.exists():
            print(f"Error: Dataset not found at {self.dataset_path}", file=sys.stderr)
            return False
        
        try:
            print(f"File size: {self.dataset_path.stat().st_size / (1024*1024):.1f} MB", file=sys.stderr)
            with open(self.dataset_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Handle different dataset formats
            if isinstance(data, list):
                articles = data
            elif isinstance(data, dict) and 'articles' in data:
                articles = data['articles']
            elif isinstance(data, dict) and 'news' in data:
                articles = data['news']
            elif isinstance(data, dict) and 'items' in data:
                articles = data['items']
            else:
                articles = list(data.values()) if isinstance(data, dict) else []
                # If values are lists, flatten them
                if articles and isinstance(articles[0], list):
                    articles = [item for sublist in articles for item in sublist]
            
            # Filter by source_rating > min_rating
            self.articles = [
                article for article in articles
                if self._get_rating(article) > self.min_rating
            ]
            
            print(f"Loaded {len(self.articles)} articles with rating > {self.min_rating}", 
                  file=sys.stderr)
            return len(self.articles) > 0
            
        except json.JSONDecodeError as e:
            print(f"Error parsing JSON: {e}", file=sys.stderr)
            return False
        except Exception as e:
            print(f"Error loading dataset: {e}", file=sys.stderr)
            return False
    
    @staticmethod
    def _get_rating(article: Dict[str, Any]) -> float:
        """Extract source_rating from article, with fallback to default."""
        if isinstance(article, dict):
            # Try various rating field names
            for field in ['source_rating', 'rating', 'credibility_score', 'score']:
                if field in article:
                    try:
                        return float(article[field])
                    except (ValueError, TypeError):
                        continue
        # Default to 9.0 if no rating field exists (assumes high-quality data)
        return 9.0
    
    def filter_by_topic(self, topic: str) -> None:
        """Filter articles relevant to the given topic."""
        self.topic = topic
        print(f"Filtering articles for topic: {topic}", file=sys.stderr)
        
        # Build topic keywords from input
        topic_keywords = self._extract_keywords(topic)
        
        # Score articles by relevance
        scored_articles = []
        for article in self.articles:
            score = self._calculate_relevance_score(article, topic_keywords, topic)
            if score > 0:
                article['_relevance_score'] = score
                scored_articles.append(article)
        
        # Sort by relevance and date
        scored_articles.sort(
            key=lambda x: (-x['_relevance_score'], 
                          self._parse_date(x.get('date', '')) or datetime.min),
            reverse=False
        )
        
        self.relevant_articles = scored_articles[:200]  # Limit to top 200 for performance
        print(f"Found {len(self.relevant_articles)} relevant articles", file=sys.stderr)
    
    @staticmethod
    def _extract_keywords(text: str) -> Set[str]:
        """Extract keywords from topic string."""
        # Remove special chars and split into terms
        text = text.lower()
        # Split on whitespace and common delimiters
        words = re.findall(r'\b[a-z]+\b', text)
        # Filter out common stop words
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'by', 'with'}
        return set(w for w in words if w not in stop_words and len(w) > 2)
    
    def _calculate_relevance_score(self, article: Dict[str, Any], 
                                   keywords: Set[str], topic: str) -> float:
        """Calculate relevance score using keyword matching and semantic similarity."""
        score = 0.0
        
        # Extract text fields
        headline = article.get('headline', '') or article.get('title', '')
        content = article.get('content', '') or article.get('description', '') or article.get('summary', '')
        text_combined = f"{headline} {content}".lower()
        
        # Keyword matching (baseline)
        keyword_matches = sum(1 for kw in keywords if kw in text_combined)
        score += keyword_matches * 10
        
        # Exact phrase matching
        if topic.lower() in text_combined:
            score += 50
        
        # Field-specific scoring
        if any(kw in headline.lower() for kw in keywords):
            score += 15  # Boost for headline matches
        
        return score
    
    @staticmethod
    def _parse_date(date_str: str) -> datetime:
        """Parse date string to datetime object."""
        if not date_str:
            return None
        
        # Try common date formats
        formats = [
            '%Y-%m-%d',
            '%Y-%m-%dT%H:%M:%S',
            '%Y-%m-%dT%H:%M:%SZ',
            '%d/%m/%Y',
            '%m/%d/%Y',
            '%B %d, %Y',
            '%b %d, %Y',
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(date_str, fmt)
            except ValueError:
                continue
        
        return None
    
    def build_narrative(self) -> Dict[str, Any]:
        """Build complete narrative structure."""
        if not self.relevant_articles:
            return {
                "narrative_summary": "No relevant articles found for this topic.",
                "timeline": [],
                "clusters": [],
                "graph": {"nodes": [], "edges": []}
            }
        
        narrative = {
            "topic": self.topic,
            "article_count": len(self.relevant_articles),
            "narrative_summary": self._generate_summary(),
            "timeline": self._build_timeline(),
            "clusters": self._build_clusters(),
            "graph": self._build_graph(),
        }
        
        return narrative
    
    def _generate_summary(self) -> str:
        """Generate narrative summary from relevant articles."""
        if not self.relevant_articles:
            return ""
        
        # Extract key information from top articles
        headlines = []
        for article in self.relevant_articles[:10]:
            headline = article.get('headline', article.get('title', ''))
            if headline:
                headlines.append(headline)
        
        # Build summary narrative
        summary_parts = []
        
        # Opening statement
        summary_parts.append(
            f"The topic of {self.topic} has generated significant news coverage "
            f"across high-credibility sources."
        )
        
        # Key themes from articles
        if headlines:
            summary_parts.append(
                f"Major headlines include: {headlines[0][:80]}... and "
                f"{len(self.relevant_articles)} related stories."
            )
        
        # Time span
        dates = [self._parse_date(a.get('date', '')) for a in self.relevant_articles]
        dates = [d for d in dates if d is not None]
        if dates:
            date_range = f"Coverage spans from {min(dates).strftime('%B %d, %Y')} " \
                         f"to {max(dates).strftime('%B %d, %Y')}."
            summary_parts.append(date_range)
        
        # Aggregate statement
        summary_parts.append(
            f"These stories collectively illustrate the multifaceted nature of {self.topic}, "
            f"with reporting from diverse high-quality news sources."
        )
        
        # Add perspective statement
        summary_parts.append(
            f"The narrative reveals interconnected events and context that shape "
            f"public understanding of {self.topic}."
        )
        
        return " ".join(summary_parts)
    
    def _build_timeline(self) -> List[Dict[str, Any]]:
        """Build chronological timeline of events."""
        timeline = []
        
        for article in self.relevant_articles:
            date_str = article.get('date', '')
            parsed_date = self._parse_date(date_str)
            
            timeline_entry = {
                "date": parsed_date.strftime('%Y-%m-%d') if parsed_date else date_str,
                "headline": article.get('headline', article.get('title', 'Untitled')),
                "url": article.get('url', ''),
                "source": article.get('source', 'Unknown'),
                "why_it_matters": self._generate_relevance_statement(article),
            }
            
            timeline.append(timeline_entry)
        
        # Sort chronologically
        timeline.sort(key=lambda x: x['date'], reverse=False)
        
        return timeline
    
    def _generate_relevance_statement(self, article: Dict[str, Any]) -> str:
        """Generate a statement about why this article matters."""
        headline = article.get('headline', article.get('title', ''))
        source = article.get('source', 'Unknown')
        rating = article.get('source_rating', article.get('rating', 'N/A'))
        
        content = article.get('content', article.get('description', ''))[:150]
        
        statement = f"From {source}, this article provides key information about {self.topic}."
        
        if content:
            statement += f" Focus: {content}..."
        
        return statement
    
    def _build_clusters(self) -> List[Dict[str, Any]]:
        """Group semantically similar articles into narrative clusters."""
        if not self.relevant_articles:
            return []
        
        clusters = []
        used_indices = set()
        
        # If ML libraries available, use semantic clustering
        if HAS_ML and len(self.relevant_articles) > 5:
            clusters = self._semantic_clustering()
        else:
            # Fallback: simple keyword-based clustering
            clusters = self._keyword_clustering()
        
        return clusters
    
    def _semantic_clustering(self) -> List[Dict[str, Any]]:
        """Use TF-IDF and cosine similarity for semantic clustering."""
        articles = self.relevant_articles
        
        if len(articles) < 2:
            return [{"theme": "Primary Narrative", "articles": articles[:5]}]
        
        # Prepare texts
        texts = []
        for article in articles[:50]:  # Limit for performance
            headline = article.get('headline', article.get('title', ''))
            content = article.get('content', article.get('description', ''))[:500]
            texts.append(f"{headline} {content}")
        
        try:
            # TF-IDF vectorization
            vectorizer = TfidfVectorizer(max_features=100, stop_words='english')
            tfidf_matrix = vectorizer.fit_transform(texts)
            
            # Simple clustering using similarity threshold
            clusters_dict = defaultdict(list)
            processed = set()
            
            for i in range(len(texts)):
                if i in processed:
                    continue
                
                cluster_id = len(clusters_dict)
                clusters_dict[cluster_id].append(articles[i])
                processed.add(i)
                
                # Find similar articles
                for j in range(i + 1, len(texts)):
                    if j not in processed:
                        similarity = cosine_similarity(
                            tfidf_matrix[i:i+1], 
                            tfidf_matrix[j:j+1]
                        )[0][0]
                        
                        if similarity > 0.3:  # Similarity threshold
                            clusters_dict[cluster_id].append(articles[j])
                            processed.add(j)
            
            # Convert to output format
            theme_keywords = {
                'politics': 'Political Developments',
                'conflict': 'Conflict & Security',
                'technology': 'Technology & Innovation',
                'economy': 'Economic Impact',
                'social': 'Social & Cultural',
            }
            
            clusters = []
            for cluster_id, cluster_articles in clusters_dict.items():
                # Determine theme from keywords
                theme = "Major Theme"
                combined_text = " ".join([
                    a.get('headline', '') + ' ' + a.get('content', '')
                    for a in cluster_articles[:3]
                ]).lower()
                
                for keyword, theme_name in theme_keywords.items():
                    if keyword in combined_text:
                        theme = theme_name
                        break
                
                clusters.append({
                    "theme": theme,
                    "article_count": len(cluster_articles),
                    "articles": [
                        {
                            "headline": a.get('headline', a.get('title', '')),
                            "source": a.get('source', 'Unknown'),
                            "date": a.get('date', ''),
                        }
                        for a in cluster_articles[:5]
                    ]
                })
            
            return clusters
            
        except Exception as e:
            print(f"Semantic clustering failed: {e}", file=sys.stderr)
            return self._keyword_clustering()
    
    def _keyword_clustering(self) -> List[Dict[str, Any]]:
        """Simple keyword-based clustering fallback."""
        category_patterns = {
            "Political Developments": ['election', 'vote', 'government', 'minister', 'parliament', 'bill'],
            "Conflict & Security": ['conflict', 'war', 'attack', 'military', 'security', 'crisis'],
            "Technology & Innovation": ['technology', 'ai', 'software', 'digital', 'tech', 'innovation'],
            "Economic Impact": ['economy', 'market', 'business', 'trade', 'financial', 'investment'],
            "Social & Cultural": ['social', 'culture', 'community', 'society', 'movement', 'protest'],
        }
        
        clusters = defaultdict(list)
        
        for article in self.relevant_articles:
            text = (
                f"{article.get('headline', '')} {article.get('content', '')}"
            ).lower()
            
            matched = False
            for category, keywords in category_patterns.items():
                if any(keyword in text for keyword in keywords):
                    clusters[category].append(article)
                    matched = True
                    break
            
            if not matched and clusters:
                # Add to largest cluster
                largest = max(clusters.keys(), key=lambda k: len(clusters[k]))
                clusters[largest].append(article)
            elif not matched:
                clusters["General Coverage"].append(article)
        
        # Convert to output format
        result = []
        for theme, articles in clusters.items():
            result.append({
                "theme": theme,
                "article_count": len(articles),
                "articles": [
                    {
                        "headline": a.get('headline', a.get('title', '')),
                        "source": a.get('source', 'Unknown'),
                        "date": a.get('date', ''),
                    }
                    for a in articles[:5]
                ]
            })
        
        return result
    
    def _build_graph(self) -> Dict[str, Any]:
        """Build narrative graph with article nodes and relationships."""
        nodes = []
        edges = []
        
        # Create nodes from articles
        for i, article in enumerate(self.relevant_articles[:100]):  # Limit for performance
            node = {
                "id": f"article_{i}",
                "headline": article.get('headline', article.get('title', '')),
                "date": article.get('date', ''),
                "source": article.get('source', 'Unknown'),
                "url": article.get('url', ''),
            }
            nodes.append(node)
        
        # Create edges based on relationships
        for i in range(len(nodes)):
            for j in range(i + 1, min(i + 4, len(nodes))):  # Connect nearby articles
                # Determine relationship type
                article_i = self.relevant_articles[i]
                article_j = self.relevant_articles[j]
                
                relation = self._determine_relation(article_i, article_j)
                
                edge = {
                    "source": f"article_{i}",
                    "target": f"article_{j}",
                    "relation": relation,
                }
                edges.append(edge)
        
        return {
            "nodes": nodes,
            "edges": edges,
            "node_count": len(nodes),
            "edge_count": len(edges),
        }
    
    def _determine_relation(self, article1: Dict[str, Any], 
                           article2: Dict[str, Any]) -> str:
        """Determine relationship between two articles."""
        # Simple heuristics for relationship types
        h1 = article1.get('headline', '').lower()
        h2 = article2.get('headline', '').lower()
        
        c1 = article1.get('content', '').lower()[:200]
        c2 = article2.get('content', '').lower()[:200]
        
        combined = h1 + " " + h2 + " " + c1 + " " + c2
        
        # Check for relationship indicators
        if any(word in combined for word in ['but', 'however', 'contrary', 'dispute', 'denied']):
            return "contradicts"
        elif any(word in combined for word in ['following', 'after', 'resulted', 'consequence']):
            return "builds_on"
        elif any(word in combined for word in ['escalate', 'intensif', 'widen', 'expand']):
            return "escalates"
        else:
            return "adds_context"


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Build narratives from news dataset'
    )
    parser.add_argument(
        '--topic',
        type=str,
        required=True,
        help='Topic to extract narrative for (e.g., "Jubilee Hills elections")'
    )
    parser.add_argument(
        '--dataset',
        type=str,
        default='/Users/saiprasadbanda/Documents/kautilya_projects/Narrative_Building/14e9e4cc-9174-48da-ad02-abb1330b48fe.json',
        help='Path to news dataset JSON file'
    )
    parser.add_argument(
        '--min-rating',
        type=float,
        default=8.0,
        help='Minimum source rating threshold'
    )
    parser.add_argument(
        '--output',
        type=str,
        default=None,
        help='Output file path (default: stdout)'
    )
    
    args = parser.parse_args()
    
    # Create builder and process
    builder = NarrativeBuilder(args.dataset, args.min_rating)
    
    if not builder.load_dataset():
        sys.exit(1)
    
    builder.filter_by_topic(args.topic)
    narrative = builder.build_narrative()
    
    # Output results
    output_json = json.dumps(narrative, indent=2, ensure_ascii=False)
    
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            f.write(output_json)
        print(f"Narrative saved to {args.output}", file=sys.stderr)
    else:
        print(output_json)


if __name__ == '__main__':
    main()
