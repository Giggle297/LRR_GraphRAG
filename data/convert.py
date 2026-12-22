import pandas as pd
import json
import io

# 1. 模拟你的 CSV 数据 (实际使用时请用 pd.read_csv('your_file.csv'))
csv_input = r'.\raw\learningpath.csv'
result = r'.\raw\learning_path.json'

# 读取 CSV 数据
df = pd.read_csv(csv_input)

# 2. 数据去重
# subset=None (默认) 表示检查所有列。
# 只有当 CourseName, Level 和 Learning Path 三者完全相同时，才视为重复并删除。
# 这满足了你的需求：去除完全重复，保留课程名相同但内容/等级不同的数据。
df_cleaned = df.drop_duplicates()

print(f"原始行数: {len(df)}, 去重后行数: {len(df_cleaned)}")

# 3. 构建目标 JSON 结构
# 由于 JSON 对象的 Key 必须唯一，而 "Data Science" 有多个不同等级的条目，
# 我们不能直接将 CourseName 作为顶层 Key 映射到单个字典，否则会发生覆盖。
# 
# 根据你的需求“独立保留这些数据”，最佳实践是将同一课程下的不同路径放入一个列表中。
# 结构如下：
# {
#   "Data Science": [
#       {"tag": "...", "level": "Intermediate", "Learning Path": "..."},
#       {"tag": "...", "level": "Advanced", "Learning Path": "..."}
#   ],
#   "Node.js": [ ... ]
# }

result_json = {}

for index, row in df_cleaned.iterrows():
    course_name = row['CourseName']
    
    # 构建单个条目对象
    entry = {
        "tag": "CourseName", # 对应你要求的 tag 字段
        "CourseName": row['CourseName'],
        "level": row['Level'],
        "Learning Path": row['Learning Path']
    }
    
    # 如果课程名已存在，追加到列表；否则创建新列表
    if course_name in result_json:
        result_json[course_name].append(entry)
    else:
        result_json[course_name] = [entry]

# 4. 输出 JSON
# indent=4 用于美化输出
json_output = json.dumps(result_json, indent=4, ensure_ascii=False)

print("\n--- 生成的 JSON 数据 ---")
# print(json_output)

# 如果需要保存到文件
with open(result, 'w', encoding='utf-8') as f:
    f.write(json_output)