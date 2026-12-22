import json

file_path = r'.\raw\deduplicated_data.json'

with open(file_path, 'r') as f:
    data = json.load(f)

print(len(data))


# len(new_learningpath.json) = 140