#!/usr/bin/env python3
"""
Test script for narrative builder.
Demonstrates usage with sample data and validates output structure.
"""

import json
import subprocess
import sys
from pathlib import Path


def create_sample_dataset():
    """Create a small sample dataset for testing."""
    sample_data = [
        {
            "id": 1,
            "headline": "Jubilee Hills Elections: New Candidate Announced",
            "title": "Jubilee Hills Elections: New Candidate Announced",
            "content": "The election commission has announced new candidates for the Jubilee Hills constituency.",
            "description": "Election update with new candidates",
            "date": "2024-11-01",
            "url": "https://example.com/article1",
            "source": "News Today",
            "source_rating": 8.5,
            "rating": 8.5,
        },
        {
            "id": 2,
            "headline": "Israel-Iran Tensions Rise Amid Diplomatic Crisis",
            "title": "Israel-Iran Tensions Rise",
            "content": "Geopolitical tensions escalate between Israel and Iran following recent military actions.",
            "description": "Middle East conflict update",
            "date": "2024-11-02",
            "url": "https://example.com/article2",
            "source": "Global News",
            "source_rating": 9.0,
            "rating": 9.0,
        },
        {
            "id": 3,
            "headline": "AI Regulation Framework Released by European Commission",
            "title": "AI Regulation Framework",
            "content": "The EU releases new comprehensive regulations for artificial intelligence governance.",
            "description": "AI regulation policy",
            "date": "2024-11-03",
            "url": "https://example.com/article3",
            "source": "Tech Weekly",
            "source_rating": 8.7,
            "rating": 8.7,
        },
        {
            "id": 4,
            "headline": "Jubilee Hills Elections: Voter Registration Deadline Extended",
            "title": "Voter Registration Extended",
            "content": "Election authorities extend voter registration deadline for Jubilee Hills region.",
            "description": "Election logistics update",
            "date": "2024-11-04",
            "url": "https://example.com/article4",
            "source": "News Today",
            "source_rating": 8.2,
            "rating": 8.2,
        },
        {
            "id": 5,
            "headline": "Israel-Iran Conflict: UN Calls for Ceasefire",
            "title": "UN Ceasefire Call",
            "content": "The United Nations Security Council calls for immediate ceasefire in Israel-Iran conflict.",
            "description": "International diplomatic response",
            "date": "2024-11-05",
            "url": "https://example.com/article5",
            "source": "World Report",
            "source_rating": 9.2,
            "rating": 9.2,
        },
        {
            "id": 6,
            "headline": "AI Regulation: Tech Industry Responds to EU Framework",
            "title": "Tech Industry Response to AI Rules",
            "content": "Major tech companies respond to the EU's new AI regulation framework.",
            "description": "Industry reaction to AI policy",
            "date": "2024-11-06",
            "url": "https://example.com/article6",
            "source": "Tech Weekly",
            "source_rating": 8.8,
            "rating": 8.8,
        },
    ]
    
    sample_file = Path('/tmp/sample_news_dataset.json')
    with open(sample_file, 'w') as f:
        json.dump(sample_data, f)
    
    return str(sample_file)


def validate_narrative_structure(narrative):
    """Validate that narrative has required structure."""
    required_fields = [
        'topic',
        'article_count',
        'narrative_summary',
        'timeline',
        'clusters',
        'graph',
    ]
    
    missing = [f for f in required_fields if f not in narrative]
    if missing:
        print(f"❌ Missing fields: {missing}", file=sys.stderr)
        return False
    
    # Validate timeline structure
    if narrative['timeline']:
        timeline_item = narrative['timeline'][0]
        timeline_required = ['date', 'headline', 'url', 'why_it_matters']
        timeline_missing = [f for f in timeline_required if f not in timeline_item]
        if timeline_missing:
            print(f"❌ Timeline missing fields: {timeline_missing}", file=sys.stderr)
            return False
    
    # Validate graph structure
    if 'nodes' not in narrative['graph'] or 'edges' not in narrative['graph']:
        print("❌ Graph missing nodes or edges", file=sys.stderr)
        return False
    
    print("✅ Narrative structure valid", file=sys.stderr)
    return True


def test_topic(topic, dataset_path):
    """Test narrative builder with given topic."""
    print(f"\n{'='*60}", file=sys.stderr)
    print(f"Testing topic: {topic}", file=sys.stderr)
    print(f"{'='*60}", file=sys.stderr)
    
    cmd = [
        sys.executable,
        '/Users/ajaykumarpagidipally/Documents/kautilya/kaus-3/narrative_builder.py',
        '--topic', topic,
        '--dataset', dataset_path,
    ]
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode != 0:
        print(f"❌ Command failed: {result.stderr}", file=sys.stderr)
        return False
    
    try:
        narrative = json.loads(result.stdout)
    except json.JSONDecodeError:
        print("❌ Invalid JSON output", file=sys.stderr)
        print(f"Output: {result.stdout[:500]}", file=sys.stderr)
        return False
    
    # Validate structure
    if not validate_narrative_structure(narrative):
        return False
    
    # Print summary
    print(f"\n📰 Topic: {narrative['topic']}", file=sys.stderr)
    print(f"📊 Articles found: {narrative['article_count']}", file=sys.stderr)
    print(f"📅 Timeline entries: {len(narrative['timeline'])}", file=sys.stderr)
    print(f"🏷️  Clusters: {len(narrative['clusters'])}", file=sys.stderr)
    print(f"🔗 Graph nodes: {narrative['graph']['node_count']}", file=sys.stderr)
    print(f"🔗 Graph edges: {narrative['graph']['edge_count']}", file=sys.stderr)
    
    print(f"\n📝 Summary (first 200 chars):")
    print(f"{narrative['narrative_summary'][:200]}...", file=sys.stderr)
    
    if narrative['clusters']:
        print(f"\n🏷️  Sample clusters:", file=sys.stderr)
        for cluster in narrative['clusters'][:3]:
            print(f"  - {cluster['theme']}: {cluster['article_count']} articles", file=sys.stderr)
    
    return True


def main():
    """Run tests."""
    print("Creating sample dataset for testing...", file=sys.stderr)
    sample_dataset = create_sample_dataset()
    print(f"Sample dataset created at: {sample_dataset}", file=sys.stderr)
    
    topics = [
        "Jubilee Hills elections",
        "Israel-Iran conflict",
        "AI regulation",
    ]
    
    results = {}
    for topic in topics:
        results[topic] = test_topic(topic, sample_dataset)
    
    # Summary
    print(f"\n\n{'='*60}", file=sys.stderr)
    print("TEST SUMMARY", file=sys.stderr)
    print(f"{'='*60}", file=sys.stderr)
    
    for topic, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status}: {topic}", file=sys.stderr)
    
    all_passed = all(results.values())
    print(f"\nOverall: {'✅ ALL TESTS PASSED' if all_passed else '❌ SOME TESTS FAILED'}", 
          file=sys.stderr)
    
    return 0 if all_passed else 1


if __name__ == '__main__':
    sys.exit(main())
