#!/usr/bin/env python3
"""
OpenAI Integration for Muvall Knowledge Base
Provides actual GPT response generation using OpenAI API.
"""

import os
import openai
from typing import List, Dict, Any, Optional
from gpt_integration import MuvallGPTIntegration

class MuvallOpenAIIntegration:
    def __init__(self, api_key: str = None, model: str = "gpt-3.5-turbo"):
        """Initialize OpenAI integration."""
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')
        if not self.api_key:
            raise ValueError("OpenAI API key is required. Set OPENAI_API_KEY environment variable or pass api_key parameter.")
        
        openai.api_key = self.api_key
        self.model = model
        self.kb_integration = MuvallGPTIntegration()
    
    def generate_response(self, query: str, max_tokens: int = 1000, temperature: float = 0.7) -> Dict[str, Any]:
        """
        Generate a GPT response using the Muvall knowledge base.
        
        Args:
            query: User's question
            max_tokens: Maximum tokens for response
            temperature: Response creativity (0.0 = focused, 1.0 = creative)
        
        Returns:
            Dictionary with response, context, and metadata
        """
        try:
            # Get relevant context from knowledge base
            context = self.kb_integration.get_context_for_gpt(query, max_tokens=2000)
            
            # Create system prompt
            system_prompt = """You are a Muvall product expert assistant. You have access to detailed information about Muvall's product catalog, including:

- Product specifications and technical details
- Material properties and characteristics  
- Application recommendations and use cases
- Load capacities and wheel sizes
- Industrial and commercial applications

When answering questions:
1. Use the provided context to give accurate, detailed responses
2. Cite specific product codes, specifications, or materials when relevant
3. Provide practical advice and recommendations
4. If you don't have specific information, say so clearly
5. Be helpful and professional in your tone

Context from Muvall Knowledge Base:
{context}"""
            
            # Create user message
            user_message = f"Question: {query}\n\nPlease provide a comprehensive answer based on the Muvall knowledge base information provided."
            
            # Generate response using OpenAI
            response = openai.ChatCompletion.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt.format(context=context)},
                    {"role": "user", "content": user_message}
                ],
                max_tokens=max_tokens,
                temperature=temperature
            )
            
            # Extract response
            ai_response = response.choices[0].message.content
            
            return {
                'query': query,
                'response': ai_response,
                'context': context,
                'model': self.model,
                'tokens_used': response.usage.total_tokens,
                'prompt_tokens': response.usage.prompt_tokens,
                'completion_tokens': response.usage.completion_tokens,
                'success': True
            }
            
        except Exception as e:
            return {
                'query': query,
                'response': f"Error generating response: {str(e)}",
                'context': context if 'context' in locals() else "No context available",
                'error': str(e),
                'success': False
            }
    
    def get_product_advice(self, product_query: str) -> Dict[str, Any]:
        """Get AI-powered product advice."""
        prompt = f"Provide detailed advice about Muvall products related to: {product_query}. Include specifications, applications, and recommendations."
        return self.generate_response(prompt, max_tokens=800, temperature=0.5)
    
    def get_material_recommendation(self, application: str) -> Dict[str, Any]:
        """Get AI-powered material recommendations."""
        prompt = f"Recommend the best Muvall materials and products for this application: {application}. Explain why these materials are suitable."
        return self.generate_response(prompt, max_tokens=800, temperature=0.6)
    
    def get_technical_support(self, technical_question: str) -> Dict[str, Any]:
        """Get AI-powered technical support."""
        prompt = f"Provide technical support and detailed information for: {technical_question}. Include specifications, safety considerations, and best practices."
        return self.generate_response(prompt, max_tokens=1000, temperature=0.3)
    
    def compare_products(self, product1: str, product2: str) -> Dict[str, Any]:
        """Compare two Muvall products."""
        prompt = f"Compare these two Muvall products: {product1} vs {product2}. Include specifications, applications, advantages, and disadvantages of each."
        return self.generate_response(prompt, max_tokens=1000, temperature=0.4)
    
    def get_application_suggestions(self, industry: str) -> Dict[str, Any]:
        """Get AI-powered application suggestions for an industry."""
        prompt = f"Suggest Muvall products and solutions for the {industry} industry. Include specific product recommendations, applications, and benefits."
        return self.generate_response(prompt, max_tokens=800, temperature=0.6)
    
    def test_api_connection(self) -> Dict[str, Any]:
        """Test OpenAI API connection."""
        try:
            response = openai.ChatCompletion.create(
                model=self.model,
                messages=[{"role": "user", "content": "Hello, this is a test message."}],
                max_tokens=10
            )
            return {
                'success': True,
                'message': 'OpenAI API connection successful',
                'model': self.model,
                'test_response': response.choices[0].message.content
            }
        except Exception as e:
            return {
                'success': False,
                'message': f'OpenAI API connection failed: {str(e)}',
                'error': str(e)
            }

def main():
    """Test the OpenAI integration."""
    print("🤖 Testing Muvall OpenAI Integration")
    print("=" * 50)
    
    # Check for API key
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        print("❌ OPENAI_API_KEY environment variable not set!")
        print("Please set your OpenAI API key:")
        print("export OPENAI_API_KEY='your-api-key-here'")
        print("Or pass it as a parameter to the class.")
        return
    
    try:
        # Initialize integration
        ai_integration = MuvallOpenAIIntegration(api_key)
        
        # Test API connection
        print("🔗 Testing OpenAI API connection...")
        connection_test = ai_integration.test_api_connection()
        if connection_test['success']:
            print("✅ OpenAI API connection successful!")
        else:
            print(f"❌ OpenAI API connection failed: {connection_test['message']}")
            return
        
        # Test queries
        test_queries = [
            "What are the best polyurethane wheels for industrial applications?",
            "Compare nylon vs polyurethane materials for castors",
            "What load capacity do I need for a 500kg machine?",
            "Recommend products for food industry applications"
        ]
        
        print(f"\n{'='*60}")
        print("TESTING AI RESPONSES")
        print(f"{'='*60}")
        
        for query in test_queries:
            print(f"\nQuery: '{query}'")
            print("-" * 40)
            
            # Generate AI response
            result = ai_integration.generate_response(query, max_tokens=500)
            
            if result['success']:
                print(f"✅ Response generated successfully!")
                print(f"Tokens used: {result['tokens_used']}")
                print(f"Response preview: {result['response'][:200]}...")
            else:
                print(f"❌ Error: {result['error']}")
        
        # Test specialized functions
        print(f"\n{'='*60}")
        print("TESTING SPECIALIZED FUNCTIONS")
        print(f"{'='*60}")
        
        # Product advice
        print("\n🔧 Testing Product Advice...")
        advice_result = ai_integration.get_product_advice("heavy duty industrial wheels")
        if advice_result['success']:
            print(f"Advice: {advice_result['response'][:150]}...")
        
        # Material recommendation
        print("\n🏭 Testing Material Recommendation...")
        material_result = ai_integration.get_material_recommendation("warehouse forklift applications")
        if material_result['success']:
            print(f"Recommendation: {material_result['response'][:150]}...")
        
        print(f"\n✅ OpenAI Integration test completed!")
        
    except Exception as e:
        print(f"❌ Error initializing OpenAI integration: {e}")

if __name__ == "__main__":
    main()
