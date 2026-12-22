# 数据清洗和转换任务

import json
import os

def process_learning_paths(input_file, output_file):
    # 1. 读取本地 JSON 文件
    if not os.path.exists(input_file):
        print(f"错误：找不到文件 '{input_file}'，请确认文件名和路径是否正确。")
        return

    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        print(f"成功读取文件：{input_file}")
    except json.JSONDecodeError as e:
        print(f"JSON 格式错误：{e}")
        return
    except Exception as e:
        print(f"读取文件时发生未知错误：{e}")
        return

    # 2. 数据处理逻辑
    processed_data = {}

    for course_key, course_info in data.items():
        new_course_info = {}
        
        all_skills_ordered = []
        seen_skills = set()
        keys_to_remove = []

        for key, value in course_info.items():
            # 识别所有以 LearningPath_ 开头的键
            if key.startswith("LearningPath_"):
                keys_to_remove.append(key)
                
                # 分割字符串并去除首尾空格
                # 注意：这里假设分隔符是逗号，如果数据中有其他分隔符需调整
                skills = [s.strip() for s in value.split(",")]
                
                for skill in skills:
                    if not skill: 
                        continue
                    if skill not in seen_skills:
                        seen_skills.add(skill)
                        all_skills_ordered.append(skill)
            else:
                # 保留其他字段 (course_name, level 等)
                new_course_info[key] = value

        # 生成合并后的字符串
        if all_skills_ordered:
            merged_path = ", ".join(all_skills_ordered)
            new_course_info["LearningPath"] = merged_path
        else:
            # 如果没有找到任何 LearningPath，可以选择不添加该键或设为空字符串
            new_course_info["LearningPath"] = ""
        
        processed_data[course_key] = new_course_info

    # 3. 保存结果到新的 JSON 文件
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            # indent=4 美化输出，ensure_ascii=False 保证中文正常显示
            json.dump(processed_data, f, indent=4, ensure_ascii=False)
        print(f"处理完成！结果已保存至：{output_file}")
    except Exception as e:
        print(f"保存文件时发生错误：{e}")

# --- 主程序入口 ---
if __name__ == "__main__":
    # 配置输入和输出文件名
    input_filename = r".\raw\new_learningpath.json"   # 你的原始数据文件
    output_filename = r".\raw\deduplicated_data.json" # 处理后生成的新文件

    # 执行处理
    process_learning_paths(input_filename, output_filename)

