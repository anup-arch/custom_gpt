#!/usr/bin/env python3
"""
Vector Search Utility for Muvall Knowledge Base
Provides semantic search capabilities using ChromaDB.
"""

import chromadb
from typing import List, Dict, Any

class VectorSearch:
    def __init__(self, collection_name: str = "muvall_knowledgebase"):
        """Initialize the vector search interface."""
        self.client = chromadb.Client()
        self.collection = self.client.get_or_create_collection(name=collection_name)
    
    def search(self, query: str, n_results: int = 5, filter_metadata: Dict = None) -> List[Dict[str, Any]]:
        """
        Perform semantic search on the knowledge base.
        
        Args:
            query: Search query text
            n_results: Number of results to return
            filter_metadata: Optional metadata filters (e.g., {"chunk_type": "product_specification"})
        
        Returns:
            List of search results with documents and metadata
        """
        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=n_results,
                where=filter_metadata
            )
            
            # Format results
            formatted_results = []
            for i in range(len(results['documents'][0])):
                result = {
                    'id': results['ids'][0][i],
                    'document': results['documents'][0][i],
                    'metadata': results['metadatas'][0][i],
                    'distance': results['distances'][0][i] if 'distances' in results else None
                }
                formatted_results.append(result)
            
            return formatted_results
            
        except Exception as e:
            print(f"Search error: {e}")
            return []
    
    def search_by_type(self, query: str, chunk_type: str, n_results: int = 5) -> List[Dict[str, Any]]:
        """Search within a specific chunk type."""
        return self.search(query, n_results, {"chunk_type": chunk_type})
    
    def search_by_source(self, query: str, source_file: str, n_results: int = 5) -> List[Dict[str, Any]]:
        """Search within a specific source file."""
        return self.search(query, n_results, {"source": source_file})
    
    def get_collection_info(self) -> Dict[str, Any]:
        """Get information about the ChromaDB collection."""
        try:
            count = self.collection.count()
            
            # Get sample metadata to understand structure
            sample_results = self.collection.query(
                query_texts=["test"],
                n_results=1
            )
            
            metadata_keys = []
            if sample_results['metadatas'][0]:
                metadata_keys = list(sample_results['metadatas'][0][0].keys())
            
            return {
                'total_documents': count,
                'collection_name': self.collection.name,
                'metadata_fields': metadata_keys
            }
        except Exception as e:
            return {'error': str(e)}
    
    def list_chunk_types(self) -> List[str]:
        """List all available chunk types in the collection."""
        try:
            # Get all documents to extract unique chunk types
            results = self.collection.get()
            chunk_types = set()
            
            for metadata in results['metadatas']:
                if metadata and 'chunk_type' in metadata:
                    chunk_types.add(metadata['chunk_type'])
            
            return sorted(list(chunk_types))
        except Exception as e:
            print(f"Error listing chunk types: {e}")
            return []
    
    def list_sources(self) -> List[str]:
        """List all available source files in the collection."""
        try:
            results = self.collection.get()
            sources = set()
            
            for metadata in results['metadatas']:
                if metadata and 'source' in metadata:
                    sources.add(metadata['source'])
            
            return sorted(list(sources))
        except Exception as e:
            print(f"Error listing sources: {e}")
            return []

def print_search_results(results: List[Dict[str, Any]], query: str):
    """Pretty print search results."""
    print(f"\n{'='*80}")
    print(f"SEARCH RESULTS FOR: '{query}'")
    print(f"{'='*80}")
    
    if not results:
        print("No results found.")
        return
    
    for i, result in enumerate(results, 1):
        print(f"\n--- Result {i} ---")
        print(f"ID: {result['id']}")
        print(f"Source: {result['metadata']['source']}")
        print(f"Type: {result['metadata']['chunk_type']}")
        if result['distance'] is not None:
            print(f"Similarity: {1 - result['distance']:.4f}")
        print(f"Content Preview:")
        print(f"{result['document'][:300]}...")
        print("-" * 60)

def main():
    """Demonstrate vector search capabilities."""
    print("🔍 Muvall Knowledge Base Vector Search")
    print("=" * 50)
    
    # Initialize search
    searcher = VectorSearch()
    
    # Get collection info
    info = searcher.get_collection_info()
    print(f"Collection: {info['collection_name']}")
    print(f"Total documents: {info['total_documents']}")
    print(f"Metadata fields: {', '.join(info['metadata_fields'])}")
    
    # List available types and sources
    chunk_types = searcher.list_chunk_types()
    sources = searcher.list_sources()
    
    print(f"\nAvailable chunk types: {', '.join(chunk_types)}")
    print(f"Available sources: {', '.join(sources)}")
    
    # Example searches
    example_queries = [
        "polyurethane wheels with high load capacity",
        "industrial applications for castors",
        "wheel sizes and specifications",
        "nylon material properties",
        "product features and benefits"
    ]
    
    print(f"\n{'='*80}")
    print("EXAMPLE SEARCHES")
    print(f"{'='*80}")
    
    for query in example_queries:
        results = searcher.search(query, n_results=3)
        print_search_results(results, query)
    
    # Demonstrate filtered searches
    print(f"\n{'='*80}")
    print("FILTERED SEARCHES")
    print(f"{'='*80}")
    
    # Search only product specifications
    product_results = searcher.search_by_type("load capacity", "product_specification", n_results=2)
    print_search_results(product_results, "load capacity (product_specification only)")
    
    # Search only material specifications
    material_results = searcher.search_by_type("polyurethane", "material_specification", n_results=2)
    print_search_results(material_results, "polyurethane (material_specification only)")

if __name__ == "__main__":
    main()
