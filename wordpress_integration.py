#!/usr/bin/env python3
"""
WordPress Integration for Muvall Knowledge Base
Provides REST API endpoints for WordPress integration.
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import os
from typing import Dict, Any, List
from gpt_integration import MuvallGPTIntegration
from openai_integration import MuvallOpenAIIntegration
import os

app = Flask(__name__)
CORS(app)  # Enable CORS for WordPress integration

# Initialize the knowledge base integration
gpt_integration = MuvallGPTIntegration()

# Initialize OpenAI integration (optional - only if API key is available)
openai_integration = None
try:
    api_key = os.getenv('OPENAI_API_KEY')
    if api_key:
        openai_integration = MuvallOpenAIIntegration(api_key)
        print("✅ OpenAI integration initialized")
    else:
        print("⚠️ OpenAI API key not found - AI responses will be limited to knowledge base search")
except Exception as e:
    print(f"⚠️ OpenAI integration failed: {e}")

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    try:
        stats = gpt_integration.get_knowledge_base_stats()
        return jsonify({
            'status': 'healthy',
            'message': 'Muvall Knowledge Base API is running',
            'stats': stats
        }), 200
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/search', methods=['POST'])
def search_knowledge_base():
    """Search the knowledge base."""
    try:
        data = request.get_json()
        query = data.get('query', '')
        n_results = data.get('n_results', 5)
        use_vector_search = data.get('use_vector_search', True)
        use_keyword_search = data.get('use_keyword_search', True)
        
        if not query:
            return jsonify({
                'error': 'Query parameter is required'
            }), 400
        
        results = gpt_integration.search_knowledge_base(
            query=query,
            n_results=n_results,
            use_vector_search=use_vector_search,
            use_keyword_search=use_keyword_search
        )
        
        return jsonify({
            'query': query,
            'results': results,
            'total_results': len(results)
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': str(e)
        }), 500

@app.route('/api/gpt-context', methods=['POST'])
def get_gpt_context():
    """Get formatted context for GPT."""
    try:
        data = request.get_json()
        query = data.get('query', '')
        max_tokens = data.get('max_tokens', 2000)
        
        if not query:
            return jsonify({
                'error': 'Query parameter is required'
            }), 400
        
        context = gpt_integration.get_context_for_gpt(query, max_tokens)
        
        return jsonify({
            'query': query,
            'context': context,
            'context_length': len(context)
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': str(e)
        }), 500

@app.route('/api/products', methods=['POST'])
def get_product_specifications():
    """Get product specifications."""
    try:
        data = request.get_json()
        query = data.get('query', '')
        n_results = data.get('n_results', 5)
        
        if not query:
            return jsonify({
                'error': 'Query parameter is required'
            }), 400
        
        results = gpt_integration.get_product_specifications(query)
        
        return jsonify({
            'query': query,
            'results': results,
            'total_results': len(results)
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': str(e)
        }), 500

@app.route('/api/materials', methods=['POST'])
def get_material_information():
    """Get material information."""
    try:
        data = request.get_json()
        query = data.get('query', '')
        n_results = data.get('n_results', 5)
        
        if not query:
            return jsonify({
                'error': 'Query parameter is required'
            }), 400
        
        results = gpt_integration.get_material_information(query)
        
        return jsonify({
            'query': query,
            'results': results,
            'total_results': len(results)
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': str(e)
        }), 500

@app.route('/api/applications', methods=['POST'])
def get_application_suggestions():
    """Get application suggestions."""
    try:
        data = request.get_json()
        query = data.get('query', '')
        n_results = data.get('n_results', 5)
        
        if not query:
            return jsonify({
                'error': 'Query parameter is required'
            }), 400
        
        results = gpt_integration.get_application_suggestions(query)
        
        return jsonify({
            'query': query,
            'results': results,
            'total_results': len(results)
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': str(e)
        }), 500

@app.route('/api/stats', methods=['GET'])
def get_knowledge_base_stats():
    """Get knowledge base statistics."""
    try:
        stats = gpt_integration.get_knowledge_base_stats()
        return jsonify(stats), 200
    except Exception as e:
        return jsonify({
            'error': str(e)
        }), 500

@app.route('/api/chat', methods=['POST'])
def chat_endpoint():
    """Chat endpoint for GPT integration."""
    try:
        data = request.get_json()
        message = data.get('message', '')
        max_tokens = data.get('max_tokens', 2000)
        
        if not message:
            return jsonify({
                'error': 'Message parameter is required'
            }), 400
        
        # Get relevant context
        context = gpt_integration.get_context_for_gpt(message, max_tokens)
        
        # Get formatted response
        chunks = gpt_integration.search_knowledge_base(message, n_results=5)
        response = gpt_integration.format_response_for_gpt(message, chunks)
        
        return jsonify({
            'message': message,
            'context': context,
            'response': response,
            'sources': [chunk['source'] for chunk in chunks]
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': str(e)
        }), 500

@app.route('/api/ai-chat', methods=['POST'])
def ai_chat_endpoint():
    """AI-powered chat endpoint using OpenAI."""
    try:
        data = request.get_json()
        message = data.get('message', '')
        max_tokens = data.get('max_tokens', 1000)
        temperature = data.get('temperature', 0.7)
        
        if not message:
            return jsonify({
                'error': 'Message parameter is required'
            }), 400
        
        if not openai_integration:
            return jsonify({
                'error': 'OpenAI integration not available. Please set OPENAI_API_KEY environment variable.'
            }), 503
        
        # Generate AI response
        result = openai_integration.generate_response(message, max_tokens, temperature)
        
        return jsonify(result), 200 if result['success'] else 500
        
    except Exception as e:
        return jsonify({
            'error': str(e)
        }), 500

@app.route('/api/ai-product-advice', methods=['POST'])
def ai_product_advice():
    """Get AI-powered product advice."""
    try:
        data = request.get_json()
        query = data.get('query', '')
        
        if not query:
            return jsonify({
                'error': 'Query parameter is required'
            }), 400
        
        if not openai_integration:
            return jsonify({
                'error': 'OpenAI integration not available. Please set OPENAI_API_KEY environment variable.'
            }), 503
        
        result = openai_integration.get_product_advice(query)
        return jsonify(result), 200 if result['success'] else 500
        
    except Exception as e:
        return jsonify({
            'error': str(e)
        }), 500

@app.route('/api/ai-material-recommendation', methods=['POST'])
def ai_material_recommendation():
    """Get AI-powered material recommendations."""
    try:
        data = request.get_json()
        application = data.get('application', '')
        
        if not application:
            return jsonify({
                'error': 'Application parameter is required'
            }), 400
        
        if not openai_integration:
            return jsonify({
                'error': 'OpenAI integration not available. Please set OPENAI_API_KEY environment variable.'
            }), 503
        
        result = openai_integration.get_material_recommendation(application)
        return jsonify(result), 200 if result['success'] else 500
        
    except Exception as e:
        return jsonify({
            'error': str(e)
        }), 500

@app.route('/api/ai-compare-products', methods=['POST'])
def ai_compare_products():
    """Compare two products using AI."""
    try:
        data = request.get_json()
        product1 = data.get('product1', '')
        product2 = data.get('product2', '')
        
        if not product1 or not product2:
            return jsonify({
                'error': 'Both product1 and product2 parameters are required'
            }), 400
        
        if not openai_integration:
            return jsonify({
                'error': 'OpenAI integration not available. Please set OPENAI_API_KEY environment variable.'
            }), 503
        
        result = openai_integration.compare_products(product1, product2)
        return jsonify(result), 200 if result['success'] else 500
        
    except Exception as e:
        return jsonify({
            'error': str(e)
        }), 500

@app.route('/api/openai-status', methods=['GET'])
def openai_status():
    """Check OpenAI integration status."""
    try:
        if not openai_integration:
            return jsonify({
                'available': False,
                'message': 'OpenAI integration not available. Set OPENAI_API_KEY environment variable.'
            }), 200
        
        # Test connection
        test_result = openai_integration.test_api_connection()
        return jsonify({
            'available': test_result['success'],
            'message': test_result['message'],
            'model': openai_integration.model if test_result['success'] else None
        }), 200
        
    except Exception as e:
        return jsonify({
            'available': False,
            'message': f'Error checking status: {str(e)}'
        }), 500

# WordPress-specific endpoints
@app.route('/api/wordpress/search', methods=['GET'])
def wordpress_search():
    """WordPress-friendly search endpoint."""
    try:
        query = request.args.get('q', '')
        n_results = int(request.args.get('limit', 5))
        
        if not query:
            return jsonify({
                'error': 'Query parameter (q) is required'
            }), 400
        
        results = gpt_integration.search_knowledge_base(query, n_results=n_results)
        
        # Format for WordPress
        wordpress_results = []
        for result in results:
            wordpress_results.append({
                'id': result['id'],
                'title': f"{result['chunk_type'].replace('_', ' ').title()} - {result['source']}",
                'content': result['content'][:500] + "..." if len(result['content']) > 500 else result['content'],
                'source': result['source'],
                'type': result['chunk_type'],
                'relevance': result.get('similarity', 0)
            })
        
        return jsonify({
            'success': True,
            'query': query,
            'results': wordpress_results,
            'total': len(wordpress_results)
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/wordpress/product-lookup', methods=['GET'])
def wordpress_product_lookup():
    """WordPress product lookup endpoint."""
    try:
        product_code = request.args.get('code', '')
        
        if not product_code:
            return jsonify({
                'error': 'Product code parameter (code) is required'
            }), 400
        
        results = gpt_integration.search_knowledge_base(
            product_code, 
            n_results=3,
            use_vector_search=True,
            use_keyword_search=True
        )
        
        # Format for WordPress
        product_info = {
            'product_code': product_code,
            'specifications': [],
            'features': [],
            'applications': []
        }
        
        for result in results:
            if 'product_specification' in result['chunk_type']:
                product_info['specifications'].append(result['content'])
            elif 'features' in result['chunk_type']:
                product_info['features'].append(result['content'])
            else:
                product_info['applications'].append(result['content'])
        
        return jsonify({
            'success': True,
            'product': product_info
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    # Get port from environment or use default
    port = int(os.environ.get('PORT', 5000))
    
    print(f"🚀 Starting Muvall Knowledge Base API on port {port}")
    print(f"📖 API Documentation:")
    print(f"   - Health check: GET /api/health")
    print(f"   - Search: POST /api/search")
    print(f"   - GPT Context: POST /api/gpt-context")
    print(f"   - Products: POST /api/products")
    print(f"   - Materials: POST /api/materials")
    print(f"   - Applications: POST /api/applications")
    print(f"   - Stats: GET /api/stats")
    print(f"   - Chat: POST /api/chat")
    print(f"   - WordPress Search: GET /api/wordpress/search?q=<query>")
    print(f"   - WordPress Product Lookup: GET /api/wordpress/product-lookup?code=<product_code>")
    
    app.run(host='0.0.0.0', port=port, debug=True)
