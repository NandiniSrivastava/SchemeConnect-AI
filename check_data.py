import os

total_files = 0
state_counts = {}

for root, dirs, files in os.walk("dataset"):
    txt_files = [f for f in files if f.endswith(".txt")]
    if txt_files:
        state = os.path.basename(root)
        state_counts[state] = len(txt_files)
        total_files += len(txt_files)

print(f"\n📊 TOTAL SCHEMES: {total_files}")
print("\n📁 Schemes per State:")
for state, count in sorted(state_counts.items()):
    print(f"  {state}: {count} schemes")