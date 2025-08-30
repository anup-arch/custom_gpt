# OpenAI API Setup Guide for Muvall Knowledge Base

## 🔑 **API Key Setup**

### **Step 1: Get Your OpenAI API Key**

1. **Visit OpenAI**: Go to [https://platform.openai.com/](https://platform.openai.com/)
2. **Sign Up/Login**: Create an account or log in
3. **Get API Key**: 
   - Go to "API Keys" section
   - Click "Create new secret key"
   - Copy the generated key (starts with `sk-`)

### **Step 2: Set Environment Variable**

#### **Windows (PowerShell)**
```powershell
$env:OPENAI_API_KEY="sk-your-api-key-here"
```

#### **Windows (Command Prompt)**
```cmd
set OPENAI_API_KEY=sk-your-api-key-here
```

#### **Linux/Mac (Terminal)**
```bash
export OPENAI_API_KEY="sk-your-api-key-here"
```

#### **Permanent Setup (Linux/Mac)**
Add to your `~/.bashrc` or `~/.zshrc`:
```bash
echo 'export OPENAI_API_KEY="sk-your-api-key-here"' >> ~/.bashrc
source ~/.bashrc
```

### **Step 3: Verify Setup**

```bash
# Test if the environment variable is set
echo $OPENAI_API_KEY

# Run the OpenAI integration test
python openai_integration.py
```

## 🚀 **Usage Examples**

### **Basic AI Chat**
```python
from openai_integration import MuvallOpenAIIntegration

# Initialize with API key
ai_integration = MuvallOpenAIIntegration("sk-your-api-key-here")

# Generate AI response
result = ai_integration.generate_response("What are the best wheels for industrial use?")
print(result['response'])
```

### **Product Advice**
```python
# Get AI-powered product advice
advice = ai_integration.get_product_advice("heavy duty castors")
print(advice['response'])
```

### **Material Recommendations**
```python
# Get material recommendations
recommendation = ai_integration.get_material_recommendation("food industry applications")
print(recommendation['response'])
```

## 🌐 **API Endpoints**

Once you set up the API key, these new endpoints become available:

### **AI Chat Endpoint**
```bash
curl -X POST http://localhost:5000/api/ai-chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What are the best polyurethane wheels?", "max_tokens": 500}'
```

### **Product Advice**
```bash
curl -X POST http://localhost:5000/api/ai-product-advice \
  -H "Content-Type: application/json" \
  -d '{"query": "industrial castors"}'
```

### **Material Recommendations**
```bash
curl -X POST http://localhost:5000/api/ai-material-recommendation \
  -H "Content-Type: application/json" \
  -d '{"application": "warehouse forklift"}'
```

### **Product Comparison**
```bash
curl -X POST http://localhost:5000/api/ai-compare-products \
  -H "Content-Type: application/json" \
  -d '{"product1": "polyurethane wheels", "product2": "nylon wheels"}'
```

### **Check OpenAI Status**
```bash
curl http://localhost:5000/api/openai-status
```

## 💰 **Cost Management**

### **Token Usage**
- **Input tokens**: ~2000 tokens per query (context + prompt)
- **Output tokens**: ~500-1000 tokens per response
- **Total cost**: ~$0.01-0.03 per query (using GPT-3.5-turbo)

### **Cost Optimization**
1. **Reduce context size**: Lower `max_tokens` in context generation
2. **Use shorter prompts**: Optimize system prompts
3. **Cache responses**: Implement response caching for common queries
4. **Monitor usage**: Track token usage in responses

### **Usage Monitoring**
```python
# Check token usage in responses
result = ai_integration.generate_response("Your question here")
print(f"Total tokens: {result['tokens_used']}")
print(f"Cost estimate: ${result['tokens_used'] * 0.000002:.4f}")
```

## 🔧 **Configuration Options**

### **Model Selection**
```python
# Use different models
ai_integration = MuvallOpenAIIntegration(
    api_key="sk-your-key",
    model="gpt-4"  # or "gpt-3.5-turbo", "gpt-4-turbo-preview"
)
```

### **Response Parameters**
```python
# Customize response generation
result = ai_integration.generate_response(
    query="Your question",
    max_tokens=800,      # Maximum response length
    temperature=0.5      # Creativity level (0.0-1.0)
)
```

## 🛡️ **Security Best Practices**

### **API Key Security**
1. **Never commit API keys** to version control
2. **Use environment variables** instead of hardcoding
3. **Rotate keys regularly** for production use
4. **Monitor usage** for unusual activity

### **Rate Limiting**
```python
# Implement rate limiting in your application
import time

def rate_limited_request(ai_integration, query, delay=1.0):
    result = ai_integration.generate_response(query)
    time.sleep(delay)  # Wait between requests
    return result
```

## 🚨 **Troubleshooting**

### **Common Issues**

#### **"API key not found"**
```bash
# Check if environment variable is set
echo $OPENAI_API_KEY

# Set it if missing
export OPENAI_API_KEY="sk-your-api-key-here"
```

#### **"Invalid API key"**
- Verify the key starts with `sk-`
- Check if the key is active in OpenAI dashboard
- Ensure you have sufficient credits

#### **"Rate limit exceeded"**
- Implement delays between requests
- Use a paid OpenAI plan for higher limits
- Consider caching responses

#### **"Model not available"**
- Check if the model name is correct
- Ensure you have access to the selected model
- Use `gpt-3.5-turbo` for basic access

### **Testing Connection**
```python
# Test API connection
ai_integration = MuvallOpenAIIntegration("sk-your-key")
test_result = ai_integration.test_api_connection()
print(test_result)
```

## 📊 **Integration with Existing Systems**

### **WordPress Plugin**
The WordPress plugin will automatically detect the API key and enable AI features:

```php
// Check OpenAI status in WordPress admin
$response = wp_remote_get($api_url . '/openai-status');
$status = json_decode(wp_remote_retrieve_body($response), true);

if ($status['available']) {
    echo "✅ AI features enabled";
} else {
    echo "⚠️ AI features disabled - set OPENAI_API_KEY";
}
```

### **Custom GPT Integration**
```python
# For custom GPTs, use the API endpoints
import requests

def get_ai_response(question):
    response = requests.post('http://localhost:5000/api/ai-chat', json={
        'message': question,
        'max_tokens': 500
    })
    return response.json()['response']
```

## ✅ **Complete Setup Checklist**

- [ ] Get OpenAI API key from platform.openai.com
- [ ] Set OPENAI_API_KEY environment variable
- [ ] Install OpenAI package: `pip install openai`
- [ ] Test connection: `python openai_integration.py`
- [ ] Start API server: `python wordpress_integration.py`
- [ ] Test AI endpoints with curl or Postman
- [ ] Monitor token usage and costs
- [ ] Implement rate limiting if needed

## 🎯 **Next Steps**

1. **Set up your API key** using the steps above
2. **Test the integration** with the provided scripts
3. **Deploy to production** with proper security measures
4. **Monitor usage** and optimize costs
5. **Customize prompts** for your specific use cases

**Your Muvall knowledge base will now provide AI-powered responses using OpenAI's GPT models!** 🚀
