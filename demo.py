#!/usr/bin/env python3
"""
Quick demo: Create sample dataset and run narrative builder
"""

import json
import subprocess
import sys
from pathlib import Path

# Create sample dataset
sample_data = [
    {
        "id": 1,
        "headline": "Jubilee Hills Elections: New Candidate Announced",
        "content": "The election commission has announced new candidates for the Jubilee Hills constituency.",
        "date": "2024-11-01",
        "url": "https://example.com/article1",
        "source": "News Today",
        "source_rating": 8.5,
    },
    {
        "id": 2,
        "headline": "Israel-Iran Tensions Rise Amid Diplomatic Crisis",
        "content": "Geopolitical tensions escalate between Israel and Iran following recent military actions.",
        "date": "2024-11-02",
        "url": "https://example.com/article2",
        "source": "Global News",
        "source_rating": 9.0,
    },
    {
        "id": 3,
        "headline": "AI Regulation Framework Released by European Commission",
        "content": "The EU releases new comprehensive regulations for artificial intelligence governance.",
        "date": "2024-11-03",
        "url": "https://example.com/article3",
        "source": "Tech Weekly",
        "source_rating": 8.7,
    },
    {
        "id": 4,
        "headline": "Jubilee Hills Elections: Voter Registration Deadline Extended",
        "content": "Election authorities extend voter registration deadline for Jubilee Hills region.",
        "date": "2024-11-04",
        "url": "https://example.com/article4",
        "source": "News Today",
        "source_rating": 8.2,
    },
    {
        "id": 5,
        "headline": "Israel-Iran Conflict: UN Calls for Ceasefire",
        "content": "The United Nations Security Council calls for immediate ceasefire in Israel-Iran conflict.",
        "date": "2024-11-05",
        "url": "https://example.com/article5",
        "source": "World Report",
        "source_rating": 9.2,
    },
    {
        "id": 6,
        "headline": "AI Regulation: Tech Industry Responds to EU Framework",
        "content": "Major tech companies respond to the EU's new AI regulation framework.",
        "date": "2024-11-06",
        "url": "https://example.com/article6",
        "source": "Tech Weekly",
        "source_rating": 8.8,
    },
]

sample_file = Path('/tmp/sample_news_dataset.json')
with open(sample_file, 'w') as f:
    json.dump(sample_data, f, indent=2)

print(f"Sample dataset created: {sample_file}")
print(f"Dataset contains {len(sample_data)} articles\n")

# Test with all three topics
topics = [
    "Jubilee Hills elections",
    "Israel-Iran conflict",
    "AI regulation",
]

for topic in topics:
    print(f"\n{'='*70}")
    print(f"TESTING TOPIC: {topic}")
    print(f"{'='*70}\n")
    
    cmd = [
        sys.executable,
        '/Users/ajaykumarpagidipally/Documents/kautilya/kaus-3/narrative_builder.py',
        '--topic', topic,
        '--dataset', str(sample_file),
    ]
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode != 0:
        print(f"ERROR: {result.stderr}")
        continue
    
    try:
        narrative = json.loads(result.stdout)
        
        print(f"✅ Topic: {narrative['topic']}")
        print(f"📊 Articles found: {narrative['article_count']}")
        print(f"📅 Timeline entries: {len(narrative['timeline'])}")
        print(f"🏷️  Clusters: {len(narrative['clusters'])}")
        print(f"🔗 Graph nodes: {narrative['graph']['node_count']}")
        
        print(f"\n📝 NARRATIVE SUMMARY:")
        print(f"{narrative['narrative_summary']}\n")
        
        if narrative['timeline']:
            print(f"📅 TIMELINE (first 2 entries):")
            for entry in narrative['timeline'][:2]:
                print(f"  • {entry['date']}: {entry['headline']}")
                print(f"    Why it matters: {entry['why_it_matters'][:80]}...")
        
        if narrative['clusters']:
            print(f"\n🏷️  CLUSTERS:")
            for cluster in narrative['clusters']:
                print(f"  • {cluster['theme']}: {cluster['article_count']} articles")
                
    except json.JSONDecodeError:
        print(f"ERROR: Invalid JSON output")
        print(result.stdout[:500])

print(f"\n{'='*70}")
print("✅ DEMO COMPLETED SUCCESSFULLY")
print(f"{'='*70}")
