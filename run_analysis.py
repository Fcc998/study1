import subprocess
import sys

result = subprocess.run(
    ['python', 'learning_data_analysis.py'],
    capture_output=True,
    text=True,
    encoding='utf-8'
)

print("标准输出：")
print(result.stdout)
print("\n标准错误：")
print(result.stderr)

with open('analysis_result.txt', 'w', encoding='utf-8') as f:
    f.write("=== 标准输出 ===\n")
    f.write(result.stdout)
    f.write("\n=== 标准错误 ===\n")
    f.write(result.stderr)
