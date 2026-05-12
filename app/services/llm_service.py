import ollama
import json
import re



def fix_json_string(content: str):

    # remove markdown
    content = re.sub(r"```json|```", "", content)

    # extract JSON object
    match = re.search(r"\{.*\}", content, re.DOTALL)

    if match:
        content = match.group(0)

    # fix trailing commas
    content = re.sub(r",\s*}", "}", content)

    return content.strip()



def extract_invoice_llm(text: str):

    prompt = f"""
You are an invoice extraction AI.

Extract these fields:
- invoice_number
- date
- total_amount
- vendor_name

Return ONLY valid JSON.

Rules:
- No explanation
- No markdown
- Only JSON
- total_amount must be final payable amount
- Ignore subtotal, tax, discounts
- Prefer "Grand Total", "Amount Due", "Net Amount"

IMPORTANT:
Your response MUST be valid parsable JSON.
Do not miss commas.
Do not include comments.
Do not include markdown.

Example:
{{
  "invoice_number": "INV-101",
  "date": "2026-04-18",
  "total_amount": 1125.76,
  "vendor_name": "Airtel"
}}

Invoice Text:
{text[:4000]}
"""

    response = ollama.chat(
        model='llama3',
        messages=[
            {
                'role': 'user',
                'content': prompt
            }
        ]
    )

    raw_content = response['message']['content']

    cleaned_content = fix_json_string(raw_content)

    # -------------------------------
    # CLEAN RESPONSE
    # -------------------------------

    # remove markdown ```json ```
    content = re.sub(r"```json|```", "", cleaned_content)

    # extract only JSON object
    match = re.search(r"\{.*\}", content, re.DOTALL)

    if match:
        content = match.group(0)

    try:
        return json.loads(content)

    except Exception as e:
        return {
            "error": str(e),
            "raw_response": content
        }
        
def calculate_accuracy_score(data: dict) -> float:
    score = 0

    if data.get("invoice_number"):
        score += 25

    if data.get("date"):
        score += 25

    if data.get("total_amount"):
        score += 25

    if data.get("vendor_name"):
        score += 25

    return float(score)        


def ask_llm(prompt: str):

    response = ollama.chat(
        model="llama3",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response["message"]["content"]