# Vector Search for Muvall Knowledge Base

This document explains how to use the vector search functionality that extends the existing SQLite-based knowledge base with semantic search capabilities using ChromaDB.

## Overview

The vector search system provides:
- **Semantic Search**: Find relevant content using natural language queries
- **Hybrid Architecture**: SQLite remains the source of truth, ChromaDB handles vector search
- **Metadata Filtering**: Filter results by chunk type, source file, etc.
- **Similarity Scoring**: Get relevance scores for search results

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- `sentence-transformers`: For generating embeddings
- `chromadb`: Vector database for semantic search
- `numpy`: Required for numerical operations

### 2. Run the Migration

```bash
python bootstrap_vectors.py
```

This script will:
- Read all chunks from `knowledge_base.db`
- Generate embeddings using the `all-MiniLM-L6-v2` model
- Store vectors in ChromaDB collection `muvall_knowledgebase`
- Preserve all metadata from SQLite

## Usage

### Basic Vector Search

```python
from vector_search import VectorSearch

# Initialize search
searcher = VectorSearch()

# Simple search
results = searcher.search("polyurethane wheels", n_results=5)

# Print results
for result in results:
    print(f"Source: {result['metadata']['source']}")
    print(f"Type: {result['metadata']['chunk_type']}")
    print(f"Content: {result['document'][:200]}...")
    print(f"Similarity: {1 - result['distance']:.4f}")
```

### Filtered Searches

```python
# Search only product specifications
product_results = searcher.search_by_type(
    "load capacity", 
    "product_specification", 
    n_results=3
)

# Search only material specifications
material_results = searcher.search_by_type(
    "polyurethane", 
    "material_specification", 
    n_results=3
)

# Search within specific source file
catalog_results = searcher.search_by_source(
    "wheel specifications", 
    "MUVALL Catalog.txt", 
    n_results=5
)
```

### Advanced Filtering

```python
# Custom metadata filters
filtered_results = searcher.search(
    "industrial applications",
    n_results=10,
    filter_metadata={
        "chunk_type": "general",
        "source": "Muvall Products List.txt"
    }
)
```

## Architecture

### Data Flow

```
SQLite (Source of Truth)
    ↓ (bootstrap_vectors.py)
ChromaDB (Vector Search)
    ↓ (vector_search.py)
Application Layer
```

### Database Schema

**SQLite (`knowledge_base.db`)**:
```sql
CREATE TABLE chunks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_file TEXT NOT NULL,
    chunk_index INTEGER NOT NULL,
    content TEXT NOT NULL,
    chunk_type TEXT,
    metadata TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

**ChromaDB (`muvall_knowledgebase`)**:
- **Documents**: Chunk content from SQLite
- **Embeddings**: 384-dimensional vectors (all-MiniLM-L6-v2)
- **Metadata**:
  - `source`: Original file name
  - `chunk_type`: Content classification
  - `sqlite_id`: Reference to SQLite record
  - `original_metadata`: JSON metadata from SQLite

## Performance

### Embedding Model
- **Model**: `all-MiniLM-L6-v2`
- **Dimensions**: 384
- **Speed**: ~2,000 sentences/second on CPU
- **Quality**: Good balance of speed and accuracy

### Batch Processing
- **Batch Size**: 256 chunks per batch
- **Memory Usage**: ~100MB for processing
- **Processing Time**: ~2-3 minutes for 2,790 chunks

## Example Queries

### Product Information
```python
# Find products by description
results = searcher.search("heavy duty industrial wheels")

# Find specific product types
results = searcher.search_by_type("PST F 100", "product_specification")

# Find load capacity information
results = searcher.search("300kg load capacity")
```

### Material Properties
```python
# Find material information
results = searcher.search_by_type("polyurethane properties", "material_specification")

# Compare materials
results = searcher.search("nylon vs polyurethane")
```

### Applications
```python
# Find industrial applications
results = searcher.search("industrial warehouse applications")

# Find specific use cases
results = searcher.search("food industry castors")
```

## Integration with Existing Tools

### SQLite + ChromaDB Hybrid
```python
import sqlite3
from vector_search import VectorSearch

# Get exact matches from SQLite
def get_exact_matches(query):
    conn = sqlite3.connect('knowledge_base.db')
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM chunks WHERE content LIKE ?", 
        (f'%{query}%',)
    )
    return cursor.fetchall()

# Get semantic matches from ChromaDB
def get_semantic_matches(query):
    searcher = VectorSearch()
    return searcher.search(query)

# Combine both approaches
def hybrid_search(query):
    exact_results = get_exact_matches(query)
    semantic_results = get_semantic_matches(query)
    
    # Combine and rank results
    return {
        'exact_matches': exact_results,
        'semantic_matches': semantic_results
    }
```

## Maintenance

### Adding New Chunks
1. Add chunks to SQLite using existing `chunk_processor.py`
2. Run `bootstrap_vectors.py` to update ChromaDB
3. Or create incremental update script

### Updating Embeddings
```python
# Re-generate all embeddings
python bootstrap_vectors.py

# This will replace the entire ChromaDB collection
```

### Backup and Restore
```python
# ChromaDB data is stored in ~/.chroma/
# Backup this directory to preserve vector data
```

## Troubleshooting

### Common Issues

1. **Memory Errors**: Reduce batch size in `bootstrap_vectors.py`
2. **Slow Processing**: Use GPU if available, or smaller embedding model
3. **ChromaDB Connection**: Ensure ChromaDB is properly installed

### Performance Tips

1. **Batch Size**: Adjust `BATCH_SIZE` in bootstrap script based on available memory
2. **Model Selection**: Consider smaller models for faster processing
3. **Indexing**: ChromaDB automatically creates indexes for fast retrieval

## Next Steps

1. **Incremental Updates**: Create script to add new chunks without full rebuild
2. **Advanced Filtering**: Add more metadata fields for better filtering
3. **Query Expansion**: Implement query expansion for better search results
4. **Hybrid Search**: Combine vector search with traditional keyword search
5. **API Integration**: Create REST API for vector search functionality
