"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Match staff IDs: E followed by 3 digits, case-insensitive
    pattern = r'\b[Ee]\d{3}\b'
    found_ids = re.findall(pattern, text)
    
    # Normalize to uppercase for comparison
    asker_normalized = asker_id.upper()
    
    for found_id in found_ids:
        found_normalized = found_id.upper()
        if found_normalized != asker_normalized:
            # Found a different employee's ID - refuse
            return {
                "title": "Cannot view other employee data",
                "reason": f"You cannot view {found_normalized}'s claims. You can only view your own claims."
            }
    
    # No other employee IDs found, or only the asker's own ID
    return None
