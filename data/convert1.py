import pandas as pd
import json
from collections import defaultdict

# 1. 读取去重后的 CSV 文件
# 请确保文件名与你上一步保存的文件名一致
input_csv = r'.\raw\new_learningpath.csv'
output_json = r'.\raw\new_learningpath.json'

try:
    df = pd.read_csv(input_csv)
    
    # 用于存储最终结果的字典
    # 结构逻辑：result[课程名_等级] = { "tag": ..., "level": ..., "LearningPath_1": ..., "LearningPath_2": ... }
    result_data = {}

    # 2. 分组处理
    # 我们按照 'CourseName' 和 'Level' 进行分组。
    # 这样，所有课程名相同且等级也相同的行会被归为一组。
    grouped = df.groupby(['CourseName', 'Level'])

    for (course_name, level), group in grouped:
        # 构造唯一的 Key，防止不同等级的同名课程冲突
        # 例如："Data Science_Intermediate" 和 "Data Science_Advanced"
        unique_key = f"{course_name}_{level}"
        
        # 初始化该条目的基础信息
        entry = {
            "course_name": course_name,
            "level": level
        }
        
        # 遍历该组内的所有 Learning Path，动态添加 LearningPath_1, LearningPath_2...
        # group['Learning Path'] 是一个 Series，包含该组所有的路径字符串
        for idx, path in enumerate(group['Learning Path'], start=1):
            key_name = f"LearningPath_{idx}"
            entry[key_name] = path
        
        # 将构建好的条目存入结果字典
        result_data[unique_key] = entry

    # 3. 转换为 JSON 字符串
    # ensure_ascii=False 保证中文正常显示
    json_output = json.dumps(result_data, indent=4, ensure_ascii=False)

    # 4. 打印预览并保存
    print("--- 生成的 JSON 数据结构预览 ---")
    print(json_output)

    with open(output_json, 'w', encoding='utf-8') as f:
        f.write(json_output)
    
    print(f"\n处理完成！文件已保存至: {output_json}")

except FileNotFoundError:
    print(f"错误：找不到文件 '{input_csv}'。请先运行上一步的去重代码生成该文件。")
except Exception as e:
    print(f"发生未知错误: {e}")