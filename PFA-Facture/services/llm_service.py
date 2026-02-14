import requests
import json
import re
from config import Config

def analyze_invoice(text):
    """
    Sends the extracted text to the Ollama LLM for analysis and returns a structured JSON.
    """
    prompt = f"""
    Extract the following fields from the invoice text below and return them as a strict JSON object.
    
    Example Input:
    "Invoice #123 from Acme Corp, Date: 2023-01-01. Total: $100. Tax: $10. Items: 1x Widget ($90)."
    
    Example Output:
    {{
      "supplier_name": "Acme Corp",
      "invoice_date": "2023-01-01",
      "invoice_number": "123",
      "total_amount": 100.0,
      "tax_amount": 10.0
    }}

    Actual Invoice Text:
    {text}
    
    Return ONLY the JSON.
    """

    print(f"DEBUG: Processing text of length {len(text)}")

    payload = {
        "model": Config.OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.1,  # Lower temperature for more deterministic output
            "num_predict": 1000  # Limit output to prevent infinite loops
        }
    }

    try:
        response = requests.post(Config.OLLAMA_API_URL, json=payload, timeout=300)
        response.raise_for_status()
        result = response.json()
        
        # The response from Ollama is in 'response' field
        generated_text = result.get("response", "")
        print(f"DEBUG: Raw LLM Response:\n{generated_text}") # Simple print for console debug
        
        # Try to parse JSON directly
        try:
            return json.loads(generated_text)
        except json.JSONDecodeError:
            # Fallback: try to find JSON block if model was chatty
            # Look for the first outer-most {}
            match = re.search(r'\{.*\}', generated_text, re.DOTALL)
            if match:
                try:
                    return json.loads(match.group(0))
                except:
                    pass
            
            # Additional cleanup for markdown code blocks
            clean_text = re.sub(r'```json\s*|\s*```', '', generated_text).strip()
            
            try:
                return json.loads(clean_text)
            except:
                # Fallback: Attempt to repair truncated JSON by closing brackets
                try:
                    # Naively add closing characters
                    repaired_text = clean_text + '}' * 5
                    # Try to find valid JSON in the repaired text (greedy)
                    for i in range(len(repaired_text), 0, -1):
                        try:
                            return json.loads(repaired_text[:i])
                        except:
                            continue
                except:
                    pass

                # Final Fallback: Regex Extraction
                print("DEBUG: JSON parsing failed, attempting Regex extraction.")
                extracted_data = {}
                
                # Regex patterns for specific fields based on prompt keys
                patterns = {
                    "supplier_name": r'"supplier_name":\s*"([^"]+)"',
                    "invoice_date": r'"invoice_date":\s*"([^"]+)"',
                    "invoice_number": r'"invoice_number":\s*"([^"]+)"',
                    "total_amount": r'"total_amount":\s*([\d\.]+)',
                    "tax_amount": r'"tax_amount":\s*([\d\.]+)',
                }
                
                for key, pattern in patterns.items():
                    match = re.search(pattern, clean_text)
                    if match:
                        value = match.group(1)
                        # Convert numbers
                        if key in ["total_amount", "tax_amount"]:
                            try: value = float(value)
                            except: pass
                        extracted_data[key] = value

                if extracted_data:
                    return extracted_data 

                if extracted_data:
                    return extracted_data
                
                return {"error": "Failed to parse JSON", "raw_response": generated_text}

    except requests.exceptions.RequestException as e:
        return {"error": f"LLM Request failed: {str(e)}"}
