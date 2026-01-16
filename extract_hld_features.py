import PyPDF2
import re

# Read the HLD PDF
pdf = open(r'C:\Users\Molwane.Priyanka\Downloads\High Level Design Document for B_339b247b60924efdb9a1f10c48fec95b-191125-0748-576.pdf', 'rb')
reader = PyPDF2.PdfReader(pdf)

# Extract all text
full_text = ''.join([reader.pages[i].extract_text() for i in range(len(reader.pages))])

print("=" * 80)
print("HLD DOCUMENT ANALYSIS - INPUT FOR TEST CASES")
print("=" * 80)

print("\n1. DOCUMENT OVERVIEW:")
print(f"   Total pages: {len(reader.pages)}")
print(f"   Total characters: {len(full_text)}")

print("\n2. KEY TERMS FREQUENCY:")
terms = ['MBH', 'MyBusinessHub', 'Profile', 'Billing', 'Password', 'Login', 
         'Authentication', 'Account', 'User', 'Portal', 'Language', 'Address']
for term in terms:
    count = full_text.count(term)
    if count > 0:
        print(f"   {term}: {count} occurrences")

print("\n3. EXTRACTING MBH/PROFILE RELATED CONTENT:")
lines = full_text.split('\n')
mbh_contexts = []

for i, line in enumerate(lines):
    if 'MBH' in line or ('Profile' in line and 'tab' in line.lower()):
        # Get context (2 lines before and after)
        start = max(0, i-2)
        end = min(len(lines), i+3)
        context = '\n'.join(lines[start:end])
        mbh_contexts.append(context)

print(f"\n   Found {len(mbh_contexts)} MBH/Profile related sections")
print("\n   Sample sections:")
for i, ctx in enumerate(mbh_contexts[:5], 1):
    print(f"\n   --- Context {i} ---")
    print(f"   {ctx[:300]}...")

print("\n4. SEARCHING FOR FEATURE DESCRIPTIONS:")
# Look for sections that describe features
feature_patterns = [
    r'(Profile\s+tab[^.]*\.)',
    r'(Billing\s+[^.]*\.)',
    r'(Password\s+[^.]*\.)',
    r'(Account\s+[^.]*\.)',
    r'(Login\s+[^.]*\.)'
]

features_found = []
for pattern in feature_patterns:
    matches = re.findall(pattern, full_text, re.IGNORECASE)
    features_found.extend(matches[:3])  # Take first 3 matches

print(f"\n   Found {len(features_found)} feature descriptions:")
for i, feature in enumerate(features_found[:10], 1):
    print(f"   {i}. {feature[:150]}...")

print("\n5. LOOKING FOR FUNCTIONAL REQUIREMENTS:")
# Search for sections with functional requirements
func_req_section = re.search(r'(Functional\s+Requirements.*?)(?=\n\d+\.\d+|\Z)', full_text, re.DOTALL | re.IGNORECASE)
if func_req_section:
    print("   Found Functional Requirements section")
    print(f"   Length: {len(func_req_section.group(1))} chars")
    print(f"   Preview: {func_req_section.group(1)[:500]}...")
else:
    print("   No explicit Functional Requirements section found")

print("\n6. LOOKING FOR USE CASES:")
use_cases = re.findall(r'(UC[:\s]+[^.\n]+)', full_text)
if use_cases:
    print(f"   Found {len(use_cases)} use cases:")
    for uc in use_cases[:10]:
        print(f"   - {uc}")
else:
    print("   No use cases found")

print("\n7. EXTRACTING BUSINESS SOLUTION SUMMARY:")
summary_section = re.search(r'Business Solution Summary(.*?)(?=\n1\.\d+|\Z)', full_text, re.DOTALL | re.IGNORECASE)
if summary_section:
    summary = summary_section.group(1)[:1000]
    print(f"   {summary}")
else:
    print("   No Business Solution Summary found")

print("\n" + "=" * 80)
print("ANALYSIS COMPLETE")
print("=" * 80)

pdf.close()
