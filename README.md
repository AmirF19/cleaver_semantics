# Semantic Attribute Library for Text Partitioning System

## Overview

This package contains semantic attribute data and generation scripts for a text partitioning system. The library provides semantic information (attributes, visual features, concreteness scores) for words/phrases that can be accessed on-demand when processing text spans.

## Project Structure

```
semantic_library_package/
├── README.md                    # This file
├── data/                        # Semantic data files (JSON/CSV)
│   ├── semantic_attributes.json
│   ├── visual_features.json
│   ├── concreteness_scores.txt
│   └── word_frequency.zip
├── scripts/                     # Generation scripts (for reference)
│   ├── feature_generator.py
│   └── concreteness_processor.py
└── examples/                    # Integration examples
    └── library_access_example.py
```

## Data Files

### 1. Semantic Attributes (`data/semantic_attributes.json`)

**Format**: JSON object mapping words to arrays of semantic features

**Structure**:
```json
{
  "apple": [
    "is-a-fruit",
    "grows-on-trees",
    "is-red",
    "is-round",
    "has-seeds",
    ...
  ],
  "kettle": [
    "is-an-appliance",
    "used-for-boiling-water",
    "has-a-spout",
    ...
  ]
}
```

**Source**: Generated using Llama 3.1 8B Instruct model with McRae-style prompting
- **Words covered**: ~806 words
- **Features per word**: 20-25 semantic attributes
- **Validation**: F1 score of 0.653 against McRae et al. (2005) human norms

**Categories**: Features include:
- Physical properties (parts, appearance, material)
- Functional properties (uses, users, locations)
- Taxonomic membership (category)
- Behavioral properties
- Origins and associations

### 2. Visual/Imagistic Features (`data/visual_features.json`)

**Format**: JSON object mapping words to arrays of visual scene descriptions

**Structure**:
```json
{
  "apple": [
    "a-red-apple-on-a-tree",
    "a-person-biting-into-an-apple",
    "a-basket-filled-with-apples",
    ...
  ],
  "abuse": [
    "a-child-cowering-behind-their-mother",
    "a-police-officer-taking-notes",
    "a-scene-of-a-domestic-dispute",
    ...
  ]
}
```

**Source**: Generated using image generation prompts (visual scene descriptions)
- **Words covered**: ~806 words
- **Features per word**: 20-25 visual scene descriptions
- **Use case**: Provides imagistic/visual semantic representations

### 3. Concreteness Scores (`data/concreteness_scores.txt`)

**Format**: Tab-separated values with multiple psycholinguistic measures

**Columns**:
- `Concept`: Word
- `brys_concreteness`: Concreteness rating (higher = more concrete)
- `Familiarity`: Word familiarity rating
- `KF`: Kucera-Francis frequency
- `BNC`: British National Corpus frequency
- `Num_Feats_No_Tax`: Number of semantic features
- Additional columns for feature categories, lexical properties, etc.

**Source**: McRae et al. feature norms database (CONCS_FEATS_concstats_brm.txt)

**Usage**: 
- Median split on concreteness determines semantic richness
- High concreteness (≥ median) → 18 features
- Low concreteness (< median) → 9 features

### 4. Word Frequency Data (`data/word_frequency.zip`)

**Format**: SUBTLEX-US frequency norms (compressed)

**Source**: SUBTLEXusfrequencyabove1.zip

**Note**: Extract before use. Contains word frequency data from subtitle corpus.

## Integration Requirements

### Task 1: Library Construction

1. **Consolidate existing data** into a unified library structure
2. **Create database/JSON structure** that maps:
   - Word → Semantic attributes (array)
   - Word → Visual features (array)
   - Word → Concreteness score (float)
   - Word → Frequency (int, optional)
   - Word → Category (string, optional)

3. **Library access pattern**:
   ```python
   # Pseudo-code
   def get_semantic_data(word):
       if word in library:
           return library[word]
       else:
           # Add to generation queue/ticket system
           add_to_generation_queue(word)
           return None  # or placeholder
   ```

### Task 2: Ticket System (Phase 1)

Since Llama model generation is expensive on AWS, implement a two-phase approach:

**Phase 1 (Current)**:
- When word/phrase not found in library → log to ticket file
- You can run generation locally using provided scripts
- Ticket format: JSON list of words/phrases needing attributes

**Phase 2 (Future)**:
- Deploy Llama model on server
- Auto-generate attributes when missing

### Task 3: API Integration

For text partitioning output, add semantic data to JSON:

**Input**: 
```
Sentence: "the cat sat on the mat"
Partitioned spans: [["the", "cat"], ["sat"], ["on"], ["the", "mat"]]
```

**Output**:
```json
{
  "sentence": "the cat sat on the mat",
  "partitions": [
    {
      "span": ["the", "cat"],
      "words": [
        {
          "word": "the",
          "semantic_attributes": null,
          "visual_features": null,
          "concreteness": null
        },
        {
          "word": "cat",
          "semantic_attributes": ["is-an-animal", "has-fur", "meows", ...],
          "visual_features": ["a-cat-sitting-on-a-windowsill", ...],
          "concreteness": 4.85,
          "frequency": 12547
        }
      ]
    },
    {
      "span": ["sat"],
      "words": [
        {
          "word": "sat",
          "semantic_attributes": null,
          ...
        }
      ]
    }
  ]
}
```

**Note**: Function words (the, on, etc.) may not have semantic attributes. Handle gracefully.

## Scripts Reference

### `scripts/feature_generator.py`

**Purpose**: Generate semantic attributes using Llama 3.1 8B Instruct

**Key Parameters**:
- Model: `meta-llama/Llama-3.1-8B-Instruct`
- Temperature: 0.5 (optimized)
- Features per word: 25 (raw), 20 (after deduplication)
- Format: JSON output

**Usage** (for local generation):
```bash
# Update paths in script to point to your word list
python scripts/feature_generator.py
```

**Requirements**:
- PyTorch with CUDA (GPU recommended)
- Transformers library
- Hugging Face authentication token

### `scripts/concreteness_processor.py`

**Purpose**: Process concreteness scores and determine feature richness

**Usage**:
```bash
python scripts/concreteness_processor.py
```

**Output**: Adds `target_feature_count` column based on median split

## Data Categories

The semantic attributes fall into several psycholinguistic categories:

1. **Taxonomic**: Category membership (e.g., "is-a-fruit", "is-an-animal")
2. **Visual-Form**: Appearance, parts, surface properties
3. **Visual-Motion**: Behavioral properties, actions
4. **Function**: Uses, purposes, users
5. **Encyclopaedic**: Facts, associations, origins
6. **Sound/Taste/Smell/Tactile**: Sensory properties

## Missing Data Handling

### Words Not in Library

1. **Check library** first
2. **If missing**: 
   - Add to ticket file (`tickets/generation_queue.json`)
   - Return `null` or empty arrays in API response
   - Log missing word for batch processing

### Ticket File Format

```json
{
  "pending_generation": [
    "word1",
    "word2",
    "phrase with spaces"
  ],
  "last_updated": "2025-12-03T18:00:00Z"
}
```

## Database Recommendations

### Option 1: SQLite (Simple, Local)
- Good for development/testing
- Single file database
- Easy to query

### Option 2: PostgreSQL (Production)
- Better for web server
- Supports concurrent access
- Can add indexes for fast lookups

### Option 3: JSON Files (Current)
- Simple key-value lookup
- Easy to update
- Good for small datasets (< 10K words)

## Example Library Structure

```python
# Recommended Python dictionary structure
semantic_library = {
    "apple": {
        "semantic_attributes": ["is-a-fruit", "grows-on-trees", ...],
        "visual_features": ["a-red-apple-on-a-tree", ...],
        "concreteness": 4.85,
        "frequency": 12547,
        "category": "fruit/food",
        "num_features": 20
    },
    "cat": {
        "semantic_attributes": ["is-an-animal", "has-fur", "meows", ...],
        "visual_features": ["a-cat-sitting-on-a-windowsill", ...],
        "concreteness": 5.12,
        "frequency": 8923,
        "category": "animal/pet",
        "num_features": 22
    }
}
```

## Next Steps

1. **Parse existing JSON files** into unified library structure
2. **Create lookup function** that checks library first, then ticket queue
3. **Integrate with text partitioner** to add semantic data to JSON output
4. **Implement ticket system** for missing words
5. **Test with sample sentences** to verify integration

## Additional Resources Needed

You may want to add:

1. **Word Embeddings**: Word2Vec/GloVe vectors (use `gensim` library)
2. **Part-of-Speech Tags**: Use `spaCy` or `nltk`
3. **Emotional Valence**: ANEW norms or NRC Emotion Lexicon
4. **Age of Acquisition**: Kuperman AoA norms

## Questions?

Contact the project lead for:
- Access to Llama model for server deployment
- Additional semantic datasets
- Integration with text partitioning API

---

**Last Updated**: December 3, 2025  
**Data Version**: v1.0 (806 words)

