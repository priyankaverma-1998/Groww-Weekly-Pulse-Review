import json
import re

PII_PATTERNS = [
    r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+', # Emails
    r'\b\d{3}[-.]?\d{4}\b|\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', # Phone numbers
]

def run_tests():
    print("--- Running Phase 5 Validations ---")
    
    # 1. Schema & PII Validation
    try:
        with open('phase3_output.json', 'r', encoding='utf-8') as f:
            data = json.load(f)
            themes = data.get("themes", [])
            print(f"[PASS] Schema Valid: Parsed {len(themes)} themes from LLM.")
    except Exception as e:
        print(f"[FAIL] Schema Validation Failed: {str(e)}")
        return False
        
    for i, theme in enumerate(themes):
        # Check PII
        for key, val in theme.items():
            if isinstance(val, str):
                for pattern in PII_PATTERNS:
                    if re.search(pattern, val):
                        print(f"[FAIL] PII LEAK DETECTED in theme '{theme.get('name')}': {val}")
                        return False
    print("[PASS] Security Check: No PII leaked into the LLM output.")
    
    # 2. Constraint Enforcement Testing (Top 3, 250 words)
    top_3 = themes[:3]
    if len(top_3) != 3:
        print("[FAIL] Constraint Failed: Expected 3 themes to highlight.")
        return False
    print("[PASS] Constraint Passed: Exactly 3 themes are highlighted.")
    
    doc_content = ""
    for i, theme in enumerate(top_3, 1):
        name = theme.get("name", "")
        summary = theme.get("summary", "")
        quote = theme.get("quote", "")
        action = theme.get("actionable_recommendation", "")
        
        # Verify 1 quote, 1 action idea per theme
        if not quote or not action:
            print(f"[FAIL] Constraint Failed: Theme {name} is missing a quote or action idea.")
            return False
            
        doc_content += f"{name} {summary} {quote} {action} "
        
    word_count = len(doc_content.split())
    if word_count > 250:
        print(f"[FAIL] Constraint Failed: Document exceeds 250 words (Count: {word_count}).")
        return False
    print(f"[PASS] Constraint Passed: Document is under 250 words (Count: {word_count}).")
    
    print("\nAll Phase 5 tests passed successfully!")
    return True

if __name__ == "__main__":
    run_tests()
