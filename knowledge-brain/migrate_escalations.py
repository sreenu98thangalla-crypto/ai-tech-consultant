
import json
import uuid
import os

file_path = "data/escalations.jsonl"

if os.path.exists(file_path):
    updated_records = []

    with open(file_path, "r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                record = json.loads(line)

                if "id" not in record:
                    record["id"] = str(uuid.uuid4())

                if "reviewed_answer" not in record:
                    record["reviewed_answer"] = None

                updated_records.append(record)

    with open(file_path, "w", encoding="utf-8") as file:
        for record in updated_records:
            file.write(json.dumps(record) + "\n")

    print("Escalation records updated successfully!")
    print("Total records:", len(updated_records))

else:
    print("Escalation file not found!")
