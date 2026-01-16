import pandas as pd

df = pd.read_excel('Bss replatform phase-1 test case design (1).xlsx', sheet_name='Sheet1')

print("=" * 80)
print("COMPLETE TEST CASE EXAMPLES FROM MANUAL QA TEAM")
print("=" * 80)

# Show 3 different test cases
for i in [0, 8, 20]:
    tc = df.iloc[i]
    print(f"\n{'='*80}")
    print(f"TEST CASE {i+1}")
    print(f"{'='*80}")
    print(f"\nName: {tc['Test Case Name']}")
    print(f"\nAction Steps:")
    print(tc['Action'])
    print(f"\nExpected Results:")
    print(tc['Expected Result'])
    print(f"\n{'='*80}\n")
