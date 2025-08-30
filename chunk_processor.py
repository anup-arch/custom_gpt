import sqlite3
import re
import os
from typing import List, Dict, Any

class KnowledgeBaseChunker:
    def __init__(self, db_path: str = "knowledge_base.db"):
        """Initialize the chunker with database connection."""
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.create_tables()
    
    def create_tables(self):
        """Create the necessary database tables."""
        cursor = self.conn.cursor()
        
        # Create chunks table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS chunks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_file TEXT NOT NULL,
                chunk_index INTEGER NOT NULL,
                content TEXT NOT NULL,
                chunk_type TEXT,
                metadata TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create index for faster searches
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_source_file 
            ON chunks(source_file)
        ''')
        
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_chunk_type 
            ON chunks(chunk_type)
        ''')
        
        self.conn.commit()
    
    def chunk_text(self, text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
        """Split text into overlapping chunks."""
        if len(text) <= chunk_size:
            return [text]
        
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + chunk_size
            
            # If this isn't the last chunk, try to break at a sentence boundary
            if end < len(text):
                # Look for sentence endings within the last 100 characters
                search_start = max(start + chunk_size - 100, start)
                search_text = text[search_start:end]
                
                # Find the last sentence ending
                sentence_endings = ['.', '!', '?', '\n\n']
                last_ending = -1
                for ending in sentence_endings:
                    pos = search_text.rfind(ending)
                    if pos > last_ending:
                        last_ending = pos
                
                if last_ending != -1:
                    end = search_start + last_ending + 1
            
            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)
            
            # Move start position, accounting for overlap
            start = end - overlap
            if start >= len(text):
                break
        
        return chunks
    
    def extract_metadata(self, content: str, source_file: str) -> Dict[str, Any]:
        """Extract metadata from content."""
        metadata = {
            'source_file': source_file,
            'word_count': len(content.split()),
            'char_count': len(content)
        }
        
        # Extract product codes if present
        product_codes = re.findall(r'[A-Z]{2,}\s+[A-Z]\s+\d+\s+\d+\s+[A-Z]+', content)
        if product_codes:
            metadata['product_codes'] = product_codes
        
        # Extract load capacities
        load_capacities = re.findall(r'(\d+)\s*[Kk]gs?', content)
        if load_capacities:
            metadata['load_capacities'] = [int(cap) for cap in load_capacities]
        
        # Extract wheel sizes
        wheel_sizes = re.findall(r'(\d+x\d+)\s*mm', content)
        if wheel_sizes:
            metadata['wheel_sizes'] = wheel_sizes
        
        # Determine chunk type based on content
        if 'Product Code' in content:
            metadata['chunk_type'] = 'product_specification'
        elif 'Features:' in content:
            metadata['chunk_type'] = 'features'
        elif 'Recommended Applications:' in content:
            metadata['chunk_type'] = 'applications'
        elif any(word in content.lower() for word in ['polyurethane', 'nylon', 'rubber', 'pvc']):
            metadata['chunk_type'] = 'material_specification'
        else:
            metadata['chunk_type'] = 'general'
        
        return metadata
    
    def process_file(self, file_path: str, chunk_size: int = 1000, overlap: int = 200):
        """Process a single file and store chunks in database."""
        if not os.path.exists(file_path):
            print(f"File not found: {file_path}")
            return
        
        print(f"Processing file: {file_path}")
        
        # Read file content
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Split into chunks
        chunks = self.chunk_text(content, chunk_size, overlap)
        
        # Store chunks in database
        cursor = self.conn.cursor()
        source_file = os.path.basename(file_path)
        
        for i, chunk in enumerate(chunks):
            metadata = self.extract_metadata(chunk, source_file)
            
            cursor.execute('''
                INSERT INTO chunks (source_file, chunk_index, content, chunk_type, metadata)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                source_file,
                i,
                chunk,
                metadata.get('chunk_type', 'general'),
                str(metadata)
            ))
        
        self.conn.commit()
        print(f"Stored {len(chunks)} chunks from {source_file}")
    
    def process_knowledge_base_folder(self, folder_path: str = "Knowledge Base Text"):
        """Process all files in the knowledge base folder."""
        if not os.path.exists(folder_path):
            print(f"Folder not found: {folder_path}")
            return
        
        # Get all text files in the folder
        text_files = [f for f in os.listdir(folder_path) if f.endswith('.txt')]
        
        for file_name in text_files:
            file_path = os.path.join(folder_path, file_name)
            self.process_file(file_path)
    
    def search_chunks(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Search for chunks containing the query."""
        cursor = self.conn.cursor()
        
        cursor.execute('''
            SELECT id, source_file, chunk_index, content, chunk_type, metadata
            FROM chunks
            WHERE content LIKE ?
            ORDER BY chunk_index
            LIMIT ?
        ''', (f'%{query}%', limit))
        
        results = []
        for row in cursor.fetchall():
            results.append({
                'id': row[0],
                'source_file': row[1],
                'chunk_index': row[2],
                'content': row[3],
                'chunk_type': row[4],
                'metadata': row[5]
            })
        
        return results
    
    def get_chunk_statistics(self) -> Dict[str, Any]:
        """Get statistics about the stored chunks."""
        cursor = self.conn.cursor()
        
        # Total chunks
        cursor.execute('SELECT COUNT(*) FROM chunks')
        total_chunks = cursor.fetchone()[0]
        
        # Chunks by source file
        cursor.execute('''
            SELECT source_file, COUNT(*) 
            FROM chunks 
            GROUP BY source_file
        ''')
        chunks_by_file = dict(cursor.fetchall())
        
        # Chunks by type
        cursor.execute('''
            SELECT chunk_type, COUNT(*) 
            FROM chunks 
            GROUP BY chunk_type
        ''')
        chunks_by_type = dict(cursor.fetchall())
        
        return {
            'total_chunks': total_chunks,
            'chunks_by_file': chunks_by_file,
            'chunks_by_type': chunks_by_type
        }
    
    def close(self):
        """Close the database connection."""
        self.conn.close()

def main():
    """Main function to process the knowledge base files."""
    # Initialize the chunker
    chunker = KnowledgeBaseChunker()
    
    try:
        # Process all files in the knowledge base folder
        chunker.process_knowledge_base_folder()
        
        # Print statistics
        stats = chunker.get_chunk_statistics()
        print("\n=== Processing Statistics ===")
        print(f"Total chunks created: {stats['total_chunks']}")
        print("\nChunks by file:")
        for file_name, count in stats['chunks_by_file'].items():
            print(f"  {file_name}: {count} chunks")
        
        print("\nChunks by type:")
        for chunk_type, count in stats['chunks_by_type'].items():
            print(f"  {chunk_type}: {count} chunks")
        
        # Example search
        print("\n=== Example Search Results ===")
        search_results = chunker.search_chunks("polyurethane", limit=3)
        for result in search_results:
            print(f"\nFile: {result['source_file']}")
            print(f"Type: {result['chunk_type']}")
            print(f"Content preview: {result['content'][:200]}...")
    
    finally:
        chunker.close()

if __name__ == "__main__":
    main()
