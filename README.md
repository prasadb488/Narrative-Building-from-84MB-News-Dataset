# Narrative Builder - News Story Extractor

An enterprise-ready Python application that converts large-scale news data into coherent story structures based on user-specified subjects and themes.

## 🎯 Key Capabilities

✅ **Scalable Data Processing**: Handles large JSON news corpora efficiently  
✅ **Source Credibility Filtering**: Prioritizes articles from trusted outlets via quality scores  
✅ **Flexible Query Support**: Analyzes topics specified through command-line parameters  
✅ **Advanced NLP**: Employs TF-IDF vectorization and similarity metrics for smart grouping  
✅ **Organized Results**: Produces well-formatted JSON with complete narrative components  
✅ **Interconnection Analysis**: Generates relationship networks highlighting article dependencies

## 📋 System Requirements

```bash
python >= 3.8
scikit-learn >= 1.0.0 (recommended for enhanced text analysis)
numpy >= 1.20.0 (recommended for vector operations)
```

### Getting Started

```bash
# Set up machine learning libraries for improved clustering
pip install scikit-learn numpy

# Run without optional dependencies (uses rule-based clustering)
python narrative_builder.py --topic "Your Topic"
```

## 🚀 Usage Guide

### Standard Execution

```bash
# Generate story framework for any subject
python narrative_builder.py --topic "Jubilee Hills elections"
python narrative_builder.py --topic "Israel-Iran conflict"
python narrative_builder.py --topic "AI regulation"
```

### Extended Options

```bash
# Point to alternative data source
python narrative_builder.py --topic "Your Topic" \
  --dataset /path/to/dataset.json

# Adjust quality threshold
python narrative_builder.py --topic "Your Topic" \
  --min-rating 7.5

# Direct output to file
python narrative_builder.py --topic "Your Topic" \
  --output narrative_output.json
```

## 📊 Output Structure

The script generates a JSON file with the following structure:

```json
{
  "topic": "Jubilee Hills elections",
  "article_count": 45,
  "narrative_summary": "5-10 sentences synthesizing the topic storyline...",

  "timeline": [
    {
      "date": "2024-11-01",
      "headline": "Article Headline",
      "url": "https://example.com/article",
      "source": "News Organization",
      "why_it_matters": "Explanation of relevance..."
    }
  ],

  "clusters": [
    {
      "theme": "Political Developments",
      "article_count": 15,
      "articles": [
        {
          "headline": "Headline",
          "source": "Source",
          "date": "2024-11-01"
        }
      ]
    }
  ],

  "graph": {
    "nodes": [
      {
        "id": "article_0",
        "headline": "Headline",
        "date": "2024-11-01",
        "source": "Source",
        "url": "URL"
      }
    ],
    "edges": [
      {
        "source": "article_0",
        "target": "article_1",
        "relation": "builds_on|contradicts|adds_context|escalates"
      }
    ],
    "node_count": 100,
    "edge_count": 200
  }
}
```

## 🔍 Technical Architecture

### 1. Data Acquisition

- Parses JSON sources with adaptive schema detection
- Handles various structural patterns (arrays, nested objects, mappings)
- Recognizes credibility score fields across implementations

### 2. Quality Assessment

- Applies quality threshold filters (user-configurable)
- Prioritizes high-reliability content sources
- Enables threshold adjustment for specific requirements

### 3. Topical Relevance Calculation

```
Score = (keyword_matches × 10) + (exact_phrase × 50) + (headline_match × 15)
```

- Extracts semantic components from query terms
- Performs keyword identification excluding common words
- Applies phrase-level score amplification
- Weights headline mentions higher
- Sequences by topical proximity and date order

### 4. Story Framework Construction

#### 4a. Summary Synthesis

- Integrates main narrative thread
- References temporal scope and primary topics
- Delivers multi-sentence overview

#### 4b. Temporal Sequence

- Time-ordered article listing
- Captures publication date, headline, link, publisher, contextual value
- Generates justification annotations

#### 4c. Grouping By Theme

**ML-Based Mode** (with scikit-learn):

- Text vectorization using term frequency-inverse document frequency
- Similarity analysis through cosine metrics (threshold: 0.3)
- Learned topic assignment

**Regex-Based Mode** (alternative):

- Lexicon-based classification
- Categories: Governance, Military/Security, Innovation, Financial, Civic
- Dictionary-based term association

#### 4d. Relationship Network

- Node representation for articles
- Connection types indicating:
  - `builds_on`: Temporal/causal continuation
  - `contradicts`: Opposing viewpoints
  - `adds_context`: Supplementary details
  - `escalates`: Intensified developments
- Restricted to prominent articles for efficiency

## 📈 Runtime Performance

| Operation          | Typical Duration | Memory Usage |
| ------------------ | ---------------- | ------------ |
| Dataset load       | ~2-3s            | ~500MB peak  |
| Credibility pass   | <1s              | ~250MB       |
| Subject filtering  | ~3-5s            | ~400MB       |
| Vector clustering  | 5-10s            | ~500MB       |
| Complete synthesis | 10-15s           | ~500MB       |

**Note**: Durations depend on data volume and query specificity.

## 🧪 Validation

Execute the test module to verify correct operation:

```bash
python test_narrative_builder.py
```

Verification includes:

- Generates sample 6-article collection
- Processes all three demonstration topics
- Confirms result format compliance
- Shows execution metrics

## 🔧 Configuration & Extension

### Create Custom Topic Classifications

Modify `_keyword_clustering()` to add categories:

```python
category_patterns = {
    "Your Classification": ['term1', 'term2', 'term3'],
    # ... additional mappings
}
```

### Tune Similarity Matching

Within `_semantic_clustering()`, adjust the threshold at `if similarity > 0.3`:

```python
if similarity > 0.5:  # Stricter = more clusters
```

### Adjust Score Calculations

In `_calculate_relevance_score()`, modify weighting factors:

```python
score += keyword_matches * 15  # Increased multiplier
score += 75  # Boosted phrase matching
```

## 📝 Compatible Data Structures

Automatic recognition of multiple formats:

### Structure A: Direct Array

```json
[
  { "headline": "...", "source_rating": 8.5 },
  { "headline": "...", "source_rating": 9.0 }
]
```

### Structure B: Wrapped in "articles"

```json
{
  "articles": [{ "headline": "...", "source_rating": 8.5 }]
}
```

### Structure C: Wrapped in "news"

```json
{
  "news": [{ "headline": "...", "source_rating": 8.5 }]
}
```

### Structure D: Object Dictionary

```json
{
  "entry_1": { "headline": "...", "source_rating": 8.5 },
  "entry_2": { "headline": "...", "source_rating": 9.0 }
}
```

## 🛠️ Issue Resolution

### Issue: "No relevant articles found"

- Confirm source data contains topically aligned content
- Inspect `--min-rating` setting (may be filtering too aggressively)
- Experiment with more general query terms

### Issue: Slow Execution

- Try higher rating threshold like `--min-rating 9.0`
- Temporarily reduce data sample for testing
- Verify scikit-learn installation for acceleration

### Issue: JSON Parsing Failures

- Validate source is correctly formed JSON
- Confirm UTF-8 character encoding
- Double-check file location and permissions

## 📚 Sample Operations

### Sample 1: Government & Elections

```bash
python narrative_builder.py --topic "Presidential Campaign 2024" \
  --output election_framework.json
```

### Sample 2: Emergency & Disaster

```bash
python narrative_builder.py --topic "Earthquake Response Operations" \
  --min-rating 8.5 --output emergency_framework.json
```

### Sample 3: Science & Innovation

```bash
python narrative_builder.py --topic "Quantum Computing Evolution" \
  --output innovation_framework.json
```

## 🎓 Output Component Significance

### Clustering Importance

- **Semantic Grouping**: Articles organized around shared concepts
- **Narrative Threading**: Identifies core storylines
- **Development Arcs**: Illustrates how narrative progresses

### Network Graph Significance

- **Topic Relationships**: Maps connections among articles
- **Causal Chains**: Reveals influence and dependency patterns
- **Coverage Landscape**: Spatial visualization of story scope

### Timeline Importance

- **Sequence Context**: Establishes order of development
- **Event Causation**: Traces cause-and-effect chains
- **Source Attribution**: Documents originating reporting sources

## 📖 Programmatic Interface

### NarrativeBuilder Class

```python
from narrative_builder import NarrativeBuilder

# Create instance
builder = NarrativeBuilder(
    dataset_path='/path/to/dataset.json',
    min_rating=8.0
)

# Execute pipeline
builder.load_dataset()
builder.filter_by_topic('Your Topic')

# Extract results
narrative = builder.build_narrative()

# Access framework components
summary = narrative['narrative_summary']
timeline = narrative['timeline']
clusters = narrative['clusters']
graph = narrative['graph']
```

## 🚀 Enterprise Deployment

Recommended practices for production systems:

1. **Response Caching**: Cache pre-processed datasets for repeated queries
2. **Sequential Processing**: Queue multiple topic requests for efficiency
3. **Error Handling**: Implement robust exception handling
4. **Audit Logging**: Enable comprehensive operation logging
5. **Output Validation**: Enforce schema compliance on generated data

## 📄 License

This tool is provided as-is for educational and commercial use.

## 🤝 Contributing

Improvements welcome! Consider:

- Better date parsing for diverse formats
- Enhanced semantic clustering algorithms
- Custom narrative templates
- Multilingual support
- API endpoint wrapper

---

**Made with ❤️ for data-driven narrative analysis**
