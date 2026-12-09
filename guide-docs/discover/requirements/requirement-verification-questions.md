# Requirements Verification Questions - Module 2

## 1. How should we handle heading variations in the handbook?
The given `RULE_ID_PATTERN` matches `### **FIN-001 Meals**` format. Should we:

A. **Trust the pattern and only split on headings that match it exactly** (Recommended)
B. Also split on any level-3 heading even without a rule ID
C. Pre-process headings to normalize them before matching
D. Other (please describe)

**Why A:** The pattern is given and tested, and the handbook is controlled. If it matches, we have a rule.

[Answer]: A

---

## 2. What should `full_content` contain exactly?
The docstring says `full_content = f"{rule_id} {title}\n\n{text}"`. Should we:

A. **Use exactly that format with two newlines between title and text** (Recommended)
B. Include the markdown heading markers (###) in full_content
C. Add extra metadata like "Rule:" prefix
D. Other (please describe)

**Why A:** The docstring is explicit, and this gives the embedder a natural passage that starts with the rule's identity.

[Answer]: A

---

## 3. How should `search()` handle Chroma's distance values?
Chroma returns cosine distance (0 = identical, 2 = opposite). Should we:

A. **Score = 1 - distance, clamped to [0, 1]** (Recommended)
B. Score = 1 - distance, allowing negative scores
C. Convert to similarity percentage (score * 100)
D. Other (please describe)

**Why A:** The requirement says "score from 0 to 1" and "1 minus the cosine distance", and the test expects scores in that range.

[Answer]: A

---

## 4. What if a reply mentions a rule ID multiple times?
When `found_rule_ids()` sees "FIN-001... later FIN-001 again...", should we:

A. **Return each rule ID only once, in order of first mention** (Recommended)
B. Return duplicate entries if the rule is mentioned multiple times
C. Return them sorted alphabetically
D. Other (please describe)

**Why A:** The docstring says "in the order the reply first names them", implying we care about first occurrence.

[Answer]: A

---

## 5. How should we match rule IDs in the reply text?
When scanning the reply for rule IDs, should we:

A. **Use the same `RULE_ID` regex pattern from handbook_search.py** (Recommended)
B. Use a looser pattern that might catch partial matches
C. Use exact string matching only
D. Other (please describe)

**Why A:** The module already defines `RULE_ID = re.compile(r"\b[A-Z]+-\d{3}\b")` which is the right format, and word boundaries prevent false matches.

[Answer]: A

---

## 6. What if the search returns no passages or Chroma is empty?
Should `search()`:

A. **Return an empty list** (Recommended)
B. Raise an exception
C. Return a default passage with a warning
D. Other (please describe)

**Why A:** The handler already checks `if passages:` and handles the empty case gracefully.

[Answer]: A

---

## Assumptions

1. **The handbook format is stable:** The cleaned handbook from Module 2's pipeline always has headings in the format `### **RULE-ID Title**`.

2. **Chroma is configured correctly:** The given `open_collection()` returns a collection that uses cosine distance, as set in `build_index.py`.

3. **Rule text is continuous:** A rule's text runs from after its heading line to the start of the next heading (or end of file), with no nested sections.

4. **TOP_K is sufficient:** Returning 5 passages (the given `TOP_K`) is enough for Gemini to find relevant rules.

5. **No duplicate rule IDs in handbook:** Each rule ID appears exactly once as a heading in the handbook.
