import pandas as pd
import re

# Read the Excel file
df = pd.read_excel('Bss replatform phase-1 test case design (1).xlsx', sheet_name='Sheet1')

print("=" * 80)
print("MANUAL TEST CASE ANALYSIS - BSS REPLATFORM PHASE-1")
print("=" * 80)

print("\n1. FILE STRUCTURE:")
print(f"   Total Test Cases: {len(df)}")
print(f"   Columns: {list(df.columns)}")
print(f"   Column Types:")
for col in df.columns:
    print(f"      - {col}: {df[col].dtype}")

print("\n2. TEST CASE NAMING PATTERN ANALYSIS:")
names = df['Test Case Name'].dropna()
languages = []
browsers = []
features = []

for name in names:
    # Extract language
    if '_EN_' in name:
        languages.append('EN')
    elif '_FR_' in name:
        languages.append('FR')
    
    # Extract browser/device
    browser_match = re.search(r'_(Chrome|Edge|Firefox|Safari|Iphone|Android)', name)
    if browser_match:
        browsers.append(browser_match.group(1))
    
    # Extract feature
    feature_match = re.search(r'TC\d+_(.+?)_(?:EN|FR)', name)
    if feature_match:
        features.append(feature_match.group(1))

print(f"   Languages: {set(languages)}")
print(f"   Browsers/Devices: {set(browsers)}")
print(f"   Features tested: {list(set(features))[:5]}")  # Show first 5

print("\n3. DETAILED BREAKDOWN OF FIRST 5 TEST CASES:")
for i in range(min(5, len(df))):
    tc = df.iloc[i]
    print(f"\n   --- Test Case {i+1} ---")
    print(f"   Name: {tc['Test Case Name']}")
    
    # Parse action steps
    if pd.notna(tc['Action']):
        actions = tc['Action'].split('\n')
        print(f"   Action Steps ({len(actions)} steps):")
        for j, action in enumerate(actions[:3], 1):  # Show first 3
            print(f"      {j}. {action.strip()}")
        if len(actions) > 3:
            print(f"      ... and {len(actions)-3} more steps")
    
    # Parse expected results
    if pd.notna(tc['Expected Result']):
        results = tc['Expected Result'].split('\n')
        print(f"   Expected Results ({len(results)} validations):")
        for j, result in enumerate(results[:3], 1):  # Show first 3
            print(f"      {j}. {result.strip()}")
        if len(results) > 3:
            print(f"      ... and {len(results)-3} more validations")

print("\n4. PATTERN ANALYSIS:")
print("   Naming Convention: TC<ID>_<Feature>_<Language>_<Browser/Device>")
print("   Example: TC01_Validate Profile tab_EN_Chrome")
print("   Components:")
print("      - TC<ID>: Sequential test case number")
print("      - <Feature>: What is being tested (e.g., 'Validate Profile tab')")
print("      - <Language>: EN (English) or FR (French)")
print("      - <Browser/Device>: Chrome, Edge, Firefox, Iphone mobile, Android Tablet")

print("\n5. ACTION STEPS PATTERN:")
action_sample = df.iloc[0]['Action']
print("   Structure: Numbered steps (1., 2., 3., ...)")
print("   Format: <Step Number>. <Action Description>")
print("   Example:")
for line in action_sample.split('\n')[:3]:
    print(f"      {line}")

print("\n6. EXPECTED RESULTS PATTERN:")
result_sample = df.iloc[0]['Expected Result']
print("   Structure: Numbered validations matching action steps")
print("   Format: <Step Number>. <Expected Outcome>")
print("   Example:")
for line in result_sample.split('\n')[:3]:
    print(f"      {line}")

print("\n7. KEY OBSERVATIONS:")
print("   - Each test case covers ONE feature across different languages/browsers")
print("   - Action steps are sequential and detailed")
print("   - Expected results map 1:1 with action steps")
print("   - Test cases are cross-browser and cross-language")
print("   - Focus on UI validation and user workflows")

print("\n8. EXPORT FULL DATA:")
print("\nAll Test Case Names:")
for i, name in enumerate(df['Test Case Name'].dropna(), 1):
    print(f"{i}. {name}")

print("\n" + "=" * 80)
