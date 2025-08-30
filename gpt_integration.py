#!/usr/bin/env python3
"""
GPT Integration for Muvall Knowledge Base
Provides retrieval-augmented generation (RAG) capabilities for custom GPTs.
"""

import sqlite3
import json
from typing import List, Dict, Any, Optional
from vector_search import VectorSearch

class MuvallGPTIntegration:
    def __init__(self, sqlite_path: str = "knowledge_base.db", collection_name: str = "muvall_knowledgebase"):
        """Initialize the GPT integration system."""
        self.sqlite_path = sqlite_path
        self.vector_search = VectorSearch(collection_name)
        self.sqlite_conn = sqlite3.connect(sqlite_path)
        self.sqlite_conn.row_factory = sqlite3.Row
    
    def search_knowledge_base(self, query: str, n_results: int = 5, 
                            use_vector_search: bool = True, 
                            use_keyword_search: bool = True) -> List[Dict[str, Any]]:
        """
        Search the knowledge base using both vector and keyword search.
        
        Args:
            query: Search query
            n_results: Number of results to return
            use_vector_search: Whether to use semantic search
            use_keyword_search: Whether to use keyword search
        
        Returns:
            List of relevant chunks with metadata
        """
        results = []
        
        # Vector search (semantic)
        if use_vector_search:
            try:
                vector_results = self.vector_search.search(query, n_results=n_results)
                for result in vector_results:
                    results.append({
                        'id': result['id'],
                        'content': result['document'],
                        'source': result['metadata']['source'],
                        'chunk_type': result['metadata']['chunk_type'],
                        'similarity': 1 - result['distance'] if result['distance'] else 0,
                        'search_type': 'vector'
                    })
            except Exception as e:
                print(f"Vector search error: {e}")
        
        # Keyword search (exact matches)
        if use_keyword_search:
            try:
                keyword_results = self._keyword_search(query, n_results=n_results)
                for result in keyword_results:
                    results.append({
                        'id': result['id'],
                        'content': result['content'],
                        'source': result['source_file'],
                        'chunk_type': result['chunk_type'],
                        'similarity': 1.0,  # Exact match
                        'search_type': 'keyword'
                    })
            except Exception as e:
                print(f"Keyword search error: {e}")
        
        # Sort by similarity and remove duplicates
        seen_ids = set()
        unique_results = []
        for result in sorted(results, key=lambda x: x['similarity'], reverse=True):
            if result['id'] not in seen_ids:
                seen_ids.add(result['id'])
                unique_results.append(result)
        
        return unique_results[:n_results]
    
    def _keyword_search(self, query: str, n_results: int = 5) -> List[Dict[str, Any]]:
        """Perform keyword search in SQLite database."""
        cursor = self.sqlite_conn.cursor()
        cursor.execute('''
            SELECT id, content, source_file, chunk_type, metadata
            FROM chunks
            WHERE content LIKE ?
            ORDER BY chunk_index
            LIMIT ?
        ''', (f'%{query}%', n_results))
        
        results = []
        for row in cursor.fetchall():
            results.append({
                'id': row['id'],
                'content': row['content'],
                'source_file': row['source_file'],
                'chunk_type': row['chunk_type'],
                'metadata': row['metadata']
            })
        
        return results
    
    def get_context_for_gpt(self, query: str, max_tokens: int = 2000) -> str:
        """
        Get formatted context for GPT from knowledge base.
        
        Args:
            query: User query
            max_tokens: Maximum tokens for context
        
        Returns:
            Formatted context string for GPT
        """
        # Get relevant chunks
        chunks = self.search_knowledge_base(query, n_results=10)
        
        if not chunks:
            return "No relevant information found in the knowledge base."
        
        # Format context
        context_parts = []
        current_tokens = 0
        
        for chunk in chunks:
            # Estimate tokens (rough approximation: 1 token ≈ 4 characters)
            chunk_text = f"Source: {chunk['source']}\nType: {chunk['chunk_type']}\nContent: {chunk['content']}\n\n"
            estimated_tokens = len(chunk_text) // 4
            
            if current_tokens + estimated_tokens > max_tokens:
                break
            
            context_parts.append(chunk_text)
            current_tokens += estimated_tokens
        
        if not context_parts:
            return "No relevant information found in the knowledge base."
        
        context = "".join(context_parts)
        return f"Based on the Muvall knowledge base, here is relevant information:\n\n{context}"
    
    def get_product_specifications(self, product_query: str) -> List[Dict[str, Any]]:
        """Get product specifications for a given query."""
        return self.search_knowledge_base(
            product_query, 
            n_results=5,
            use_vector_search=True,
            use_keyword_search=False
        )
    
    def get_material_information(self, material_query: str) -> List[Dict[str, Any]]:
        """Get material information for a given query."""
        try:
            return self.vector_search.search_by_type(
                material_query, 
                "material_specification", 
                n_results=5
            )
        except Exception as e:
            print(f"Material search error: {e}")
            return []
    
    def get_application_suggestions(self, application_query: str) -> List[Dict[str, Any]]:
        """Get application suggestions for a given query."""
        return self.search_knowledge_base(
            application_query, 
            n_results=5,
            use_vector_search=True,
            use_keyword_search=True
        )
    
    def format_response_for_gpt(self, query: str, chunks: List[Dict[str, Any]]) -> str:
        """
        Format search results for GPT consumption.
        
        Args:
            query: Original query
            chunks: Retrieved chunks
            
        Returns:
            Formatted response for GPT
        """
        if not chunks:
            return f"I don't have specific information about '{query}' in the Muvall knowledge base."
        
        response_parts = [f"Based on the Muvall knowledge base, here's what I found about '{query}':\n"]
        
        for i, chunk in enumerate(chunks, 1):
            response_parts.append(f"\n{i}. Source: {chunk['source']}")
            response_parts.append(f"   Type: {chunk['chunk_type']}")
            if 'similarity' in chunk:
                response_parts.append(f"   Relevance: {chunk['similarity']:.2f}")
            response_parts.append(f"   Information: {chunk['content'][:300]}...")
        
        return "".join(response_parts)
    
    def get_knowledge_base_stats(self) -> Dict[str, Any]:
        """Get statistics about the knowledge base."""
        cursor = self.sqlite_conn.cursor()
        
        # SQLite stats
        cursor.execute('SELECT COUNT(*) FROM chunks')
        total_chunks = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(DISTINCT source_file) FROM chunks')
        total_files = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(DISTINCT chunk_type) FROM chunks')
        total_types = cursor.fetchone()[0]
        
        # ChromaDB stats
        try:
            chroma_info = self.vector_search.get_collection_info()
            chroma_docs = chroma_info.get('total_documents', 0)
        except:
            chroma_docs = 0
        
        return {
            'total_chunks': total_chunks,
            'total_files': total_files,
            'total_chunk_types': total_types,
            'chroma_documents': chroma_docs,
            'vector_search_available': chroma_docs > 0
        }
    
    def close(self):
        """Close database connections."""
        self.sqlite_conn.close()

def main():
    """Test the GPT integration."""
    print("🤖 Testing Muvall GPT Integration")
    print("=" * 50)
    
    # Initialize integration
    gpt_integration = MuvallGPTIntegration()
    
    # Get stats
    stats = gpt_integration.get_knowledge_base_stats()
    print(f"Knowledge Base Stats:")
    print(f"  - Total chunks: {stats['total_chunks']}")
    print(f"  - Total files: {stats['total_files']}")
    print(f"  - Chunk types: {stats['total_chunk_types']}")
    print(f"  - Vector search: {'Available' if stats['vector_search_available'] else 'Not available'}")
    
    # Test queries
    test_queries = [
        "polyurethane wheels",
        "load capacity specifications",
        "industrial applications",
        "wheel sizes and dimensions"
    ]
    
    print(f"\n{'='*60}")
    print("TESTING SEARCH FUNCTIONALITY")
    print(f"{'='*60}")
    
    for query in test_queries:
        print(f"\nQuery: '{query}'")
        print("-" * 40)
        
        # Get context for GPT
        context = gpt_integration.get_context_for_gpt(query, max_tokens=1000)
        print(f"Context length: {len(context)} characters")
        print(f"Context preview: {context[:200]}...")
        
        # Get formatted response
        chunks = gpt_integration.search_knowledge_base(query, n_results=3)
        response = gpt_integration.format_response_for_gpt(query, chunks)
        print(f"Response preview: {response[:200]}...")
    
    gpt_integration.close()
    print(f"\n✅ GPT Integration test completed!")

if __name__ == "__main__":
    main()
