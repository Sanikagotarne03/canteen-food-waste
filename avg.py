import re
import subprocess
import sys

out = subprocess.run([sys.executable, "compare.py"], capture_output=True, text=True, check=True).stdout
print(out)

scores = {}
for name, value in re.findall(r"(\w+): MAE ([\d.]+)", out):
    scores.setdefault(name, []).append(float(value))

print("Average over all 3 hidden weeks")
for name, values in scores.items():
    print(f"  {name}: MAE {sum(values) / len(values):.2f}")