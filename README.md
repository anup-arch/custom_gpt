# Knowledge Base Chunker

This tool processes the Muvall knowledge base files and converts them into small, searchable chunks stored in a SQLite database.

## Features

- **Intelligent Chunking**: Splits large text files into overlapping chunks while preserving sentence boundaries
- **Metadata Extraction**: Automatically extracts product codes, load capacities, wheel sizes, and other relevant information
- **Content Classification**: Categorizes chunks by type (product specifications, features, applications, etc.)
- **Search Functionality**: Provides search capabilities across all stored chunks
- **Statistics**: Generates detailed statistics about the processed content

## File Structure

```
├── chunk_processor.py      # Main processing script
├── requirements.txt        # Python dependencies (none required)
├── README.md              # This file
├── Knowledge Base Text/   # Input folder containing text files
│   ├── MUVALL Catalog.txt
│   └── Muvall Products List.txt
└── knowledge_base.db      # Output SQLite database (created after processing)
```

## Usage

### 1. Run the Processor

```bash
python chunk_processor.py
```

This will:
- Process all `.txt` files in the `Knowledge Base Text` folder
- Create overlapping chunks of ~1000 characters each
- Extract metadata and classify content
- Store everything in `knowledge_base.db`

### 2. Database Schema

The database contains a single table `chunks` with the following columns:

- `id`: Unique identifier
- `source_file`: Original file name
- `chunk_index`: Position of chunk within the file
- `content`: The actual text content
- `chunk_type`: Classification (product_specification, features, applications, etc.)
- `metadata`: JSON string containing extracted information
- `created_at`: Timestamp

### 3. Using the Chunker Programmatically

```python
from chunk_processor import KnowledgeBaseChunker

# Initialize
chunker = KnowledgeBaseChunker()

# Process files
chunker.process_knowledge_base_folder()

# Search for content
results = chunker.search_chunks("polyurethane", limit=5)

# Get statistics
stats = chunker.get_chunk_statistics()
print(f"Total chunks: {stats['total_chunks']}")

# Close connection
chunker.close()
```

## Chunk Types

The system automatically classifies chunks into the following types:

- **product_specification**: Contains product codes and technical specifications
- **features**: Lists product features and characteristics
- **applications**: Recommended use cases and applications
- **material_specification**: Information about materials (polyurethane, nylon, etc.)
- **general**: Other content

## Extracted Metadata

For each chunk, the system extracts:

- **Product Codes**: Patterns like "PST F 100 50 PUB"
- **Load Capacities**: Weight ratings in kgs
- **Wheel Sizes**: Dimensions in mm format
- **Word/Character Count**: Basic text statistics

## Search Examples

```python
# Search for specific product types
results = chunker.search_chunks("PST F 100")

# Search for load capacities
results = chunker.search_chunks("300Kgs")

# Search for materials
results = chunker.search_chunks("polyurethane")

# Search for applications
results = chunker.search_chunks("industrial")
```

## Configuration

You can customize the chunking behavior by modifying these parameters:

- `chunk_size`: Default 1000 characters
- `overlap`: Default 200 characters
- `db_path`: Database file location

## Output

After processing, you'll have:

1. **knowledge_base.db**: SQLite database with all chunks
2. **Console output**: Processing statistics and example search results

## Requirements

- Python 3.6+
- No external dependencies (uses only standard library)

## Notes

- The processor handles large files efficiently
- Chunks are created with overlap to maintain context
- Sentence boundaries are preserved when possible
- The database is optimized with indexes for fast searching
