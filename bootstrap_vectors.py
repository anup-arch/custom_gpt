import sqlite3
import os
from sentence_transformers import SentenceTransformer
import chromadb

# Configuration
SQLITE_PATH = "knowledge_base.db"  # Current database path
TABLE_NAME = "chunks"              # Current table name
CHROMA_COLLECTION = "muvall_knowledgebase"

def main():
    print("🚀 Starting SQLite to ChromaDB migration...")
    
    # 1) Connect to SQLite and read chunks
    print("📖 Reading chunks from SQLite...")
    con = sqlite3.connect(SQLITE_PATH)
    cur = con.cursor()
    
    # Get total count first
    cur.execute(f"SELECT COUNT(*) FROM {TABLE_NAME}")
    total_chunks = cur.fetchone()[0]
    print(f"Found {total_chunks} chunks in SQLite")
    
    # Read all chunks with proper column mapping
    cur.execute(f"SELECT id, content, source_file, chunk_type, metadata FROM {TABLE_NAME}")
    rows = cur.fetchall()
    con.close()
    
    print(f"✅ Loaded {len(rows)} chunks from SQLite")
    
    # 2) Initialize embedding model and ChromaDB
    print("🤖 Loading embedding model...")
    model = SentenceTransformer("all-MiniLM-L6-v2")
    
    print("🗄️ Initializing ChromaDB...")
    client = chromadb.Client()
    collection = client.get_or_create_collection(name=CHROMA_COLLECTION)
    
    # 3) Batch upserts for better performance
    BATCH_SIZE = 256
    print(f"📦 Processing in batches of {BATCH_SIZE}...")
    
    for i in range(0, len(rows), BATCH_SIZE):
        batch = rows[i:i+BATCH_SIZE]
        batch_num = (i // BATCH_SIZE) + 1
        total_batches = (len(rows) + BATCH_SIZE - 1) // BATCH_SIZE
        
        print(f"Processing batch {batch_num}/{total_batches} ({len(batch)} chunks)...")
        
        # Extract data from batch
        ids = [str(r[0]) for r in batch]  # Convert to string for ChromaDB
        docs = [r[1] for r in batch]      # content
        sources = [r[2] for r in batch]   # source_file
        chunk_types = [r[3] for r in batch]  # chunk_type
        metadatas = [r[4] for r in batch]  # metadata
        
        # Create embeddings
        print(f"  Generating embeddings for batch {batch_num}...")
        embeds = model.encode(docs, convert_to_numpy=False)
        embeds = [e.tolist() for e in embeds]
        
        # Prepare metadata for ChromaDB
        chroma_metadatas = []
        for j, source in enumerate(sources):
            metadata = {
                "source": source,
                "chunk_type": chunk_types[j] if chunk_types[j] else "general",
                "sqlite_id": ids[j],
                "original_metadata": metadatas[j] if metadatas[j] else ""
            }
            chroma_metadatas.append(metadata)
        
        # Add to ChromaDB
        print(f"  Adding batch {batch_num} to ChromaDB...")
        collection.add(
            ids=ids,
            documents=docs,
            embeddings=embeds,
            metadatas=chroma_metadatas
        )
        
        print(f"  ✅ Batch {batch_num} completed")
    
    # 4) Verify the migration
    print("\n🔍 Verifying migration...")
    collection_count = collection.count()
    print(f"ChromaDB collection contains {collection_count} documents")
    
    if collection_count == total_chunks:
        print("✅ Migration successful! All chunks transferred.")
    else:
        print(f"⚠️ Warning: Expected {total_chunks} chunks, but ChromaDB has {collection_count}")
    
    # 5) Test a simple query
    print("\n🧪 Testing vector search...")
    test_results = collection.query(
        query_texts=["polyurethane wheels"],
        n_results=3
    )
    
    print("Sample search results:")
    for i, (doc, metadata) in enumerate(zip(test_results['documents'][0], test_results['metadatas'][0])):
        print(f"  {i+1}. Source: {metadata['source']}, Type: {metadata['chunk_type']}")
        print(f"     Preview: {doc[:100]}...")
        print()
    
    print("🎉 Migration complete! ChromaDB is ready for vector search.")
    print(f"📊 Summary:")
    print(f"   - SQLite chunks: {total_chunks}")
    print(f"   - ChromaDB documents: {collection_count}")
    print(f"   - Collection name: {CHROMA_COLLECTION}")

if __name__ == "__main__":
    main()
