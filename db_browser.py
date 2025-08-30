#!/usr/bin/env python3
"""
Simple Database Browser for Muvall Knowledge Base
Provides an interactive way to explore the chunked database.
"""

import sqlite3
import json
from typing import List, Dict, Any

class DatabaseBrowser:
    def __init__(self, db_path: str = "knowledge_base.db"):
        """Initialize the database browser."""
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
    
    def get_menu_options(self) -> List[str]:
        """Return available menu options."""
        return [
            "1. View Database Statistics",
            "2. Browse by Chunk Type",
            "3. Search by Keyword",
            "4. Browse by Source File",
            "5. View Product Specifications",
            "6. View Material Specifications",
            "7. Search by Load Capacity",
            "8. Search by Wheel Size",
            "9. Exit"
        ]
    
    def display_statistics(self):
        """Display database statistics."""
        cursor = self.conn.cursor()
        
        # Total chunks
        cursor.execute('SELECT COUNT(*) FROM chunks')
        total_chunks = cursor.fetchone()[0]
        
        # Chunks by file
        cursor.execute('SELECT source_file, COUNT(*) FROM chunks GROUP BY source_file')
        chunks_by_file = dict(cursor.fetchall())
        
        # Chunks by type
        cursor.execute('SELECT chunk_type, COUNT(*) FROM chunks GROUP BY chunk_type')
        chunks_by_type = dict(cursor.fetchall())
        
        print("\n" + "="*50)
        print("DATABASE STATISTICS")
        print("="*50)
        print(f"Total chunks: {total_chunks}")
        print("\nChunks by file:")
        for file_name, count in chunks_by_file.items():
            print(f"  {file_name}: {count}")
        print("\nChunks by type:")
        for chunk_type, count in chunks_by_type.items():
            print(f"  {chunk_type}: {count}")
    
    def browse_by_chunk_type(self):
        """Browse chunks by type."""
        cursor = self.conn.cursor()
        cursor.execute('SELECT DISTINCT chunk_type FROM chunks ORDER BY chunk_type')
        chunk_types = [row[0] for row in cursor.fetchall()]
        
        print("\nAvailable chunk types:")
        for i, chunk_type in enumerate(chunk_types, 1):
            print(f"{i}. {chunk_type}")
        
        try:
            choice = int(input("\nSelect chunk type (number): ")) - 1
            if 0 <= choice < len(chunk_types):
                selected_type = chunk_types[choice]
                self.display_chunks_by_type(selected_type)
            else:
                print("Invalid selection.")
        except ValueError:
            print("Please enter a valid number.")
    
    def display_chunks_by_type(self, chunk_type: str, limit: int = 5):
        """Display chunks of a specific type."""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT id, source_file, chunk_index, content, metadata
            FROM chunks
            WHERE chunk_type = ?
            ORDER BY chunk_index
            LIMIT ?
        ''', (chunk_type, limit))
        
        chunks = cursor.fetchall()
        
        print(f"\n{'='*60}")
        print(f"CHUNKS OF TYPE: {chunk_type.upper()}")
        print(f"{'='*60}")
        
        for i, chunk in enumerate(chunks, 1):
            print(f"\n--- Chunk {i} ---")
            print(f"ID: {chunk['id']}")
            print(f"File: {chunk['source_file']}")
            print(f"Index: {chunk['chunk_index']}")
            print(f"Content Preview:")
            print(f"{chunk['content'][:200]}...")
            print("-" * 40)
    
    def search_by_keyword(self):
        """Search chunks by keyword."""
        keyword = input("\nEnter search keyword: ").strip()
        if not keyword:
            print("Please enter a keyword.")
            return
        
        limit = input("Number of results to show (default 5): ").strip()
        try:
            limit = int(limit) if limit else 5
        except ValueError:
            limit = 5
        
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT id, source_file, chunk_index, content, chunk_type, metadata
            FROM chunks
            WHERE content LIKE ?
            ORDER BY chunk_index
            LIMIT ?
        ''', (f'%{keyword}%', limit))
        
        chunks = cursor.fetchall()
        
        print(f"\n{'='*60}")
        print(f"SEARCH RESULTS FOR: '{keyword}'")
        print(f"{'='*60}")
        
        if not chunks:
            print("No results found.")
            return
        
        for i, chunk in enumerate(chunks, 1):
            print(f"\n--- Result {i} ---")
            print(f"ID: {chunk['id']}")
            print(f"File: {chunk['source_file']}")
            print(f"Type: {chunk['chunk_type']}")
            print(f"Index: {chunk['chunk_index']}")
            print(f"Content Preview:")
            print(f"{chunk['content'][:200]}...")
            print("-" * 40)
    
    def browse_by_source_file(self):
        """Browse chunks by source file."""
        cursor = self.conn.cursor()
        cursor.execute('SELECT DISTINCT source_file FROM chunks ORDER BY source_file')
        files = [row[0] for row in cursor.fetchall()]
        
        print("\nAvailable source files:")
        for i, file_name in enumerate(files, 1):
            print(f"{i}. {file_name}")
        
        try:
            choice = int(input("\nSelect file (number): ")) - 1
            if 0 <= choice < len(files):
                selected_file = files[choice]
                self.display_chunks_by_file(selected_file)
            else:
                print("Invalid selection.")
        except ValueError:
            print("Please enter a valid number.")
    
    def display_chunks_by_file(self, source_file: str, limit: int = 5):
        """Display chunks from a specific file."""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT id, chunk_index, content, chunk_type, metadata
            FROM chunks
            WHERE source_file = ?
            ORDER BY chunk_index
            LIMIT ?
        ''', (source_file, limit))
        
        chunks = cursor.fetchall()
        
        print(f"\n{'='*60}")
        print(f"CHUNKS FROM: {source_file}")
        print(f"{'='*60}")
        
        for i, chunk in enumerate(chunks, 1):
            print(f"\n--- Chunk {i} ---")
            print(f"ID: {chunk['id']}")
            print(f"Type: {chunk['chunk_type']}")
            print(f"Index: {chunk['chunk_index']}")
            print(f"Content Preview:")
            print(f"{chunk['content'][:200]}...")
            print("-" * 40)
    
    def view_product_specifications(self):
        """View product specifications."""
        product_code = input("\nEnter product code (e.g., PST F 100) or press Enter for all: ").strip()
        
        cursor = self.conn.cursor()
        if product_code:
            cursor.execute('''
                SELECT id, source_file, chunk_index, content, metadata
                FROM chunks
                WHERE chunk_type = 'product_specification' 
                AND content LIKE ?
                ORDER BY chunk_index
                LIMIT 10
            ''', (f'%{product_code}%',))
        else:
            cursor.execute('''
                SELECT id, source_file, chunk_index, content, metadata
                FROM chunks
                WHERE chunk_type = 'product_specification'
                ORDER BY chunk_index
                LIMIT 10
            ''')
        
        chunks = cursor.fetchall()
        
        title = f"PRODUCT SPECIFICATIONS - {product_code}" if product_code else "ALL PRODUCT SPECIFICATIONS"
        print(f"\n{'='*60}")
        print(title)
        print(f"{'='*60}")
        
        for i, chunk in enumerate(chunks, 1):
            print(f"\n--- Product {i} ---")
            print(f"ID: {chunk['id']}")
            print(f"File: {chunk['source_file']}")
            print(f"Index: {chunk['chunk_index']}")
            print(f"Content Preview:")
            print(f"{chunk['content'][:200]}...")
            print("-" * 40)
    
    def view_material_specifications(self):
        """View material specifications."""
        material = input("\nEnter material type (e.g., polyurethane, nylon) or press Enter for all: ").strip()
        
        cursor = self.conn.cursor()
        if material:
            cursor.execute('''
                SELECT id, source_file, chunk_index, content, metadata
                FROM chunks
                WHERE chunk_type = 'material_specification' 
                AND content LIKE ?
                ORDER BY chunk_index
                LIMIT 10
            ''', (f'%{material}%',))
        else:
            cursor.execute('''
                SELECT id, source_file, chunk_index, content, metadata
                FROM chunks
                WHERE chunk_type = 'material_specification'
                ORDER BY chunk_index
                LIMIT 10
            ''')
        
        chunks = cursor.fetchall()
        
        title = f"MATERIAL SPECIFICATIONS - {material}" if material else "ALL MATERIAL SPECIFICATIONS"
        print(f"\n{'='*60}")
        print(title)
        print(f"{'='*60}")
        
        for i, chunk in enumerate(chunks, 1):
            print(f"\n--- Material {i} ---")
            print(f"ID: {chunk['id']}")
            print(f"File: {chunk['source_file']}")
            print(f"Index: {chunk['chunk_index']}")
            print(f"Content Preview:")
            print(f"{chunk['content'][:200]}...")
            print("-" * 40)
    
    def search_by_load_capacity(self):
        """Search by load capacity."""
        capacity = input("\nEnter load capacity (e.g., 300, 500) or press Enter for all: ").strip()
        
        cursor = self.conn.cursor()
        if capacity:
            cursor.execute('''
                SELECT id, source_file, chunk_index, content, chunk_type, metadata
                FROM chunks
                WHERE content LIKE ?
                ORDER BY chunk_index
                LIMIT 10
            ''', (f'%{capacity}%',))
        else:
            cursor.execute('''
                SELECT id, source_file, chunk_index, content, chunk_type, metadata
                FROM chunks
                WHERE content LIKE '%Kgs%' OR content LIKE '%kgs%'
                ORDER BY chunk_index
                LIMIT 10
            ''')
        
        chunks = cursor.fetchall()
        
        title = f"LOAD CAPACITY - {capacity}KGS" if capacity else "ALL LOAD CAPACITIES"
        print(f"\n{'='*60}")
        print(title)
        print(f"{'='*60}")
        
        for i, chunk in enumerate(chunks, 1):
            print(f"\n--- Result {i} ---")
            print(f"ID: {chunk['id']}")
            print(f"File: {chunk['source_file']}")
            print(f"Type: {chunk['chunk_type']}")
            print(f"Index: {chunk['chunk_index']}")
            print(f"Content Preview:")
            print(f"{chunk['content'][:200]}...")
            print("-" * 40)
    
    def search_by_wheel_size(self):
        """Search by wheel size."""
        size = input("\nEnter wheel size (e.g., 100x50, 150x50) or press Enter for all: ").strip()
        
        cursor = self.conn.cursor()
        if size:
            cursor.execute('''
                SELECT id, source_file, chunk_index, content, chunk_type, metadata
                FROM chunks
                WHERE content LIKE ?
                ORDER BY chunk_index
                LIMIT 10
            ''', (f'%{size}%',))
        else:
            cursor.execute('''
                SELECT id, source_file, chunk_index, content, chunk_type, metadata
                FROM chunks
                WHERE content LIKE '%x%mm%' OR content LIKE '%x%'
                ORDER BY chunk_index
                LIMIT 10
            ''')
        
        chunks = cursor.fetchall()
        
        title = f"WHEEL SIZE - {size}" if size else "ALL WHEEL SIZES"
        print(f"\n{'='*60}")
        print(title)
        print(f"{'='*60}")
        
        for i, chunk in enumerate(chunks, 1):
            print(f"\n--- Result {i} ---")
            print(f"ID: {chunk['id']}")
            print(f"File: {chunk['source_file']}")
            print(f"Type: {chunk['chunk_type']}")
            print(f"Index: {chunk['chunk_index']}")
            print(f"Content Preview:")
            print(f"{chunk['content'][:200]}...")
            print("-" * 40)
    
    def run(self):
        """Run the interactive browser."""
        print("Welcome to the Muvall Knowledge Base Browser!")
        print("This tool helps you explore the chunked database.")
        
        while True:
            print("\n" + "="*50)
            print("MENU")
            print("="*50)
            for option in self.get_menu_options():
                print(option)
            
            try:
                choice = input("\nSelect an option (1-9): ").strip()
                
                if choice == '1':
                    self.display_statistics()
                elif choice == '2':
                    self.browse_by_chunk_type()
                elif choice == '3':
                    self.search_by_keyword()
                elif choice == '4':
                    self.browse_by_source_file()
                elif choice == '5':
                    self.view_product_specifications()
                elif choice == '6':
                    self.view_material_specifications()
                elif choice == '7':
                    self.search_by_load_capacity()
                elif choice == '8':
                    self.search_by_wheel_size()
                elif choice == '9':
                    print("Goodbye!")
                    break
                else:
                    print("Please select a valid option (1-9).")
                    
            except KeyboardInterrupt:
                print("\n\nGoodbye!")
                break
            except Exception as e:
                print(f"An error occurred: {e}")
    
    def close(self):
        """Close the database connection."""
        self.conn.close()

def main():
    """Main function."""
    browser = DatabaseBrowser()
    try:
        browser.run()
    finally:
        browser.close()

if __name__ == "__main__":
    main()
