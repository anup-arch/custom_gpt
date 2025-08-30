#!/usr/bin/env python3
"""
Query script for the Muvall Knowledge Base Database
Demonstrates various ways to search and retrieve information from the chunked database.
"""

import sqlite3
import json
from typing import List, Dict, Any

class KnowledgeBaseQuery:
    def __init__(self, db_path: str = "knowledge_base.db"):
        """Initialize the query interface."""
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row  # Enable column access by name
    
    def search_by_keyword(self, keyword: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Search for chunks containing a specific keyword."""
        cursor = self.conn.cursor()
        
        cursor.execute('''
            SELECT id, source_file, chunk_index, content, chunk_type, metadata
            FROM chunks
            WHERE content LIKE ?
            ORDER BY chunk_index
            LIMIT ?
        ''', (f'%{keyword}%', limit))
        
        results = []
        for row in cursor.fetchall():
            results.append({
                'id': row['id'],
                'source_file': row['source_file'],
                'chunk_index': row['chunk_index'],
                'content': row['content'],
                'chunk_type': row['chunk_type'],
                'metadata': row['metadata']
            })
        
        return results
    
    def search_by_chunk_type(self, chunk_type: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Search for chunks of a specific type."""
        cursor = self.conn.cursor()
        
        cursor.execute('''
            SELECT id, source_file, chunk_index, content, chunk_type, metadata
            FROM chunks
            WHERE chunk_type = ?
            ORDER BY chunk_index
            LIMIT ?
        ''', (chunk_type, limit))
        
        results = []
        for row in cursor.fetchall():
            results.append({
                'id': row['id'],
                'source_file': row['source_file'],
                'chunk_index': row['chunk_index'],
                'content': row['content'],
                'chunk_type': row['chunk_type'],
                'metadata': row['metadata']
            })
        
        return results
    
    def search_by_source_file(self, source_file: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Search for chunks from a specific source file."""
        cursor = self.conn.cursor()
        
        cursor.execute('''
            SELECT id, source_file, chunk_index, content, chunk_type, metadata
            FROM chunks
            WHERE source_file = ?
            ORDER BY chunk_index
            LIMIT ?
        ''', (source_file, limit))
        
        results = []
        for row in cursor.fetchall():
            results.append({
                'id': row['id'],
                'source_file': row['source_file'],
                'chunk_index': row['chunk_index'],
                'content': row['content'],
                'chunk_type': row['chunk_type'],
                'metadata': row['metadata']
            })
        
        return results
    
    def get_product_specifications(self, product_code: str = None) -> List[Dict[str, Any]]:
        """Get product specifications, optionally filtered by product code."""
        cursor = self.conn.cursor()
        
        if product_code:
            cursor.execute('''
                SELECT id, source_file, chunk_index, content, chunk_type, metadata
                FROM chunks
                WHERE chunk_type = 'product_specification' 
                AND content LIKE ?
                ORDER BY chunk_index
            ''', (f'%{product_code}%',))
        else:
            cursor.execute('''
                SELECT id, source_file, chunk_index, content, chunk_type, metadata
                FROM chunks
                WHERE chunk_type = 'product_specification'
                ORDER BY chunk_index
                LIMIT 20
            ''')
        
        results = []
        for row in cursor.fetchall():
            results.append({
                'id': row['id'],
                'source_file': row['source_file'],
                'chunk_index': row['chunk_index'],
                'content': row['content'],
                'chunk_type': row['chunk_type'],
                'metadata': row['metadata']
            })
        
        return results
    
    def get_material_specifications(self, material: str = None) -> List[Dict[str, Any]]:
        """Get material specifications, optionally filtered by material type."""
        cursor = self.conn.cursor()
        
        if material:
            cursor.execute('''
                SELECT id, source_file, chunk_index, content, chunk_type, metadata
                FROM chunks
                WHERE chunk_type = 'material_specification' 
                AND content LIKE ?
                ORDER BY chunk_index
            ''', (f'%{material}%',))
        else:
            cursor.execute('''
                SELECT id, source_file, chunk_index, content, chunk_type, metadata
                FROM chunks
                WHERE chunk_type = 'material_specification'
                ORDER BY chunk_index
                LIMIT 20
            ''')
        
        results = []
        for row in cursor.fetchall():
            results.append({
                'id': row['id'],
                'source_file': row['source_file'],
                'chunk_index': row['chunk_index'],
                'content': row['content'],
                'chunk_type': row['chunk_type'],
                'metadata': row['metadata']
            })
        
        return results
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get comprehensive statistics about the database."""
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
        
        # Average chunk size
        cursor.execute('SELECT AVG(LENGTH(content)) FROM chunks')
        avg_chunk_size = cursor.fetchone()[0]
        
        return {
            'total_chunks': total_chunks,
            'chunks_by_file': chunks_by_file,
            'chunks_by_type': chunks_by_type,
            'average_chunk_size': round(avg_chunk_size, 2) if avg_chunk_size else 0
        }
    
    def close(self):
        """Close the database connection."""
        self.conn.close()

def print_results(results: List[Dict[str, Any]], title: str):
    """Pretty print search results."""
    print(f"\n{'='*60}")
    print(f"{title}")
    print(f"{'='*60}")
    
    if not results:
        print("No results found.")
        return
    
    for i, result in enumerate(results, 1):
        print(f"\n--- Result {i} ---")
        print(f"File: {result['source_file']}")
        print(f"Type: {result['chunk_type']}")
        print(f"Chunk Index: {result['chunk_index']}")
        print(f"Content Preview:")
        print(f"{result['content'][:300]}...")
        print("-" * 40)

def main():
    """Demonstrate various query capabilities."""
    query = KnowledgeBaseQuery()
    
    try:
        # Get overall statistics
        stats = query.get_statistics()
        print("=== KNOWLEDGE BASE STATISTICS ===")
        print(f"Total chunks: {stats['total_chunks']}")
        print(f"Average chunk size: {stats['average_chunk_size']} characters")
        print("\nChunks by file:")
        for file_name, count in stats['chunks_by_file'].items():
            print(f"  {file_name}: {count} chunks")
        print("\nChunks by type:")
        for chunk_type, count in stats['chunks_by_type'].items():
            print(f"  {chunk_type}: {count} chunks")
        
        # Search for polyurethane products
        print_results(
            query.search_by_keyword("polyurethane", limit=3),
            "POLYURETHANE PRODUCTS"
        )
        
        # Get product specifications
        print_results(
            query.get_product_specifications("PST F 100"),
            "PRODUCT SPECIFICATIONS - PST F 100"
        )
        
        # Get material specifications
        print_results(
            query.get_material_specifications("nylon"),
            "NYLON MATERIAL SPECIFICATIONS"
        )
        
        # Search for load capacity information
        print_results(
            query.search_by_keyword("300Kgs", limit=2),
            "LOAD CAPACITY - 300KGS"
        )
        
        # Get features
        print_results(
            query.search_by_chunk_type("features", limit=2),
            "PRODUCT FEATURES"
        )
        
        # Search for applications
        print_results(
            query.search_by_keyword("industrial", limit=2),
            "INDUSTRIAL APPLICATIONS"
        )
        
    finally:
        query.close()

if __name__ == "__main__":
    main()
