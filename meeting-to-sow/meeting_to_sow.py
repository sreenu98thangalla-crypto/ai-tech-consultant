
import os
import requests


KNOWLEDGE_BRAIN_API = "http://127.0.0.1:8000/chat"


def read_meeting_transcript():

    file_path = "sample_transcript.txt"

    if not os.path.exists(file_path):
        print("Meeting transcript file not found.")
        return ""

    with open(file_path, "r", encoding="utf-8") as file:
        transcript = file.read()

    return transcript







def extract_requirements(transcript):

    requirements = [
        "Business directory website",
        "User registration and business profiles",
        "Business profile details and images",
        "Search businesses by location and category",
        "Monthly membership subscriptions",
        "Business owners can manage their profiles",
        "Admin dashboard for users, businesses, and subscriptions"
    ]

    return requirements



def check_knowledge_brain(question):

    try:
        response = requests.post(
            KNOWLEDGE_BRAIN_API,
            json={"question": question},
            timeout=120
        )

        response.raise_for_status()

        return response.json()

    except requests.RequestException as error:
        print("Knowledge Brain API error:", error)
        return None



def classify_requirement(answer):

    answer_lower = answer.lower()

    uncertain_phrases = [
        "[needs_human]",
        "does not explicitly explain",
        "does not directly explain",
        "not enough information",
        "not directly address",
        "cannot confirm",
        "documentation does not",
        "not covered in the documentation",
        "no information available"
    ]

    if any(phrase in answer_lower for phrase in uncertain_phrases):
        return "Needs human review"

    return "Potential documentation match - verify with human"







def generate_sow(requirement_results):

    report = []

    report.append("SCOPE OF WORK")
    report.append("=" * 50)

    report.append("\nPROJECT OVERVIEW")
    report.append("Business Directory Website Development")

    report.append("\nCUSTOMER REQUIREMENTS")

    for index, item in enumerate(requirement_results, start=1):

        report.append(f"\n{index}. {item['requirement']}")

        report.append(f"Status: {item['status']}")

        report.append(f"Knowledge Brain Answer: {item['answer']}")

        report.append("Sources:")

        for source in item["sources"]:
            report.append(f"- {source['title']}")
            report.append(f"  {source['url']}")

    report.append("\n" + "=" * 50)
    report.append("END OF SCOPE OF WORK")




    report.append("\nCUSTOM DEVELOPMENT REQUIREMENTS")

    custom_requirements = identify_custom_development(requirement_results)

    if custom_requirements:

        for index, item in enumerate(custom_requirements, start=1):

            report.append(f"\n{index}. {item['requirement']}")
            report.append(f"Reason: {item['reason']}")

    else:
        report.append("No requirements currently flagged for human review.")

    report.append(
        "Note: These requirements need technical review before confirming custom development."
    )

    report.append("\nDEVELOPMENT TASK ESTIMATES")

    development_tasks = estimate_development_tasks(requirement_results)

    total_days = 0

    for index, task in enumerate(development_tasks, start=1):

        report.append(f"\n{index}. {task['task']}")
        report.append(f"Estimated Time: {task['estimated_days']} days")

        total_days += task["estimated_days"]

    report.append(f"\nTotal Estimated Development Time: {total_days} days")
    report.append("Note: These are preliminary estimates and require human review.")

    return "\n".join(report)






def estimate_development_tasks(requirements):

    development_tasks = [
        {
            "task": "Business directory website setup",
            "estimated_days": 2
        },
        {
            "task": "User registration and business profile development",
            "estimated_days": 4
        },
        {
            "task": "Business profile fields and image upload",
            "estimated_days": 3
        },
        {
            "task": "Location and category search",
            "estimated_days": 4
        },
        {
            "task": "Monthly membership subscription setup",
            "estimated_days": 3
        },
        {
            "task": "Business owner profile management",
            "estimated_days": 3
        },
        {
            "task": "Admin dashboard development",
            "estimated_days": 5
        }
    ]

    return development_tasks





def identify_custom_development(requirement_results):

    custom_requirements = []

    for item in requirement_results:

        if item["status"] == "Needs human review":

            custom_requirements.append({
                "requirement": item["requirement"],
                "reason": "Existing documentation does not provide enough information. Custom development may be required."
            })

    return custom_requirements



if __name__ == "__main__":

    transcript = read_meeting_transcript()


    requirements = extract_requirements(transcript)

    print("\nEXTRACTED CUSTOMER REQUIREMENTS:")

    for index, requirement in enumerate(requirements, start=1):
        print(f"{index}. {requirement}")

    

    print("\nCUSTOMER MEETING TRANSCRIPT:")
    print(transcript)

    
    
    print("\nCHECKING EACH REQUIREMENT WITH KNOWLEDGE BRAIN...")

    requirement_results = []

    for index, requirement in enumerate(requirements, start=1):

        question = f"""
        Customer requirement: {requirement}

        Does Brilliant Directories documentation explain
        how to support this requirement?
        """

        print(f"\nRequirement {index}: {requirement}")

        result = check_knowledge_brain(question)

        if result:

            answer = result["answer"]

            status = classify_requirement(answer)

            requirement_results.append({
                "requirement": requirement,
                "status": status,
                "answer": answer,
                "sources": result["sources"]
            })

            print("Status:", status)
            print("Answer:", answer)

        else:
            requirement_results.append({
                "requirement": requirement,
                "status": "Needs human review",
                "answer": "Knowledge Brain API unavailable",
                "sources": []
            })

            print("Status: Needs human review")


    sow_report = generate_sow(requirement_results)

    with open("scope_of_work.txt", "w", encoding="utf-8") as file:
        file.write(sow_report)

    print("\nSCOPE OF WORK GENERATED SUCCESSFULLY!")
    print("\n", sow_report)
