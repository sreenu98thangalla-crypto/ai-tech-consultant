import requests
import json
import os

KNOWLEDGE_BRAIN_API = "http://127.0.0.1:8000/chat"


def get_knowledge_answer(customer_question):

    response = requests.post(
        KNOWLEDGE_BRAIN_API,
        json={"question": customer_question},
        timeout=120
    )

    response.raise_for_status()

    return response.json()






def get_email_type(email):

    text = (email["subject"] + " " + email["body"]).lower()

    if "domain" in text:
        return "domain_support"

    elif "payment" in text:
        return "payment_support"

    elif "login" in text or "password" in text:
        return "login_support"

    else:
        return "general_support"






def update_approval_tracking(email_type, unchanged):

    file_path = "approval_tracking.json"

    if os.path.exists(file_path):
        with open(file_path, "r", encoding="utf-8") as file:
            tracking = json.load(file)
    else:
        tracking = {}

    if email_type not in tracking:
        tracking[email_type] = {
            "consecutive_approvals": 0,
            "autonomous_allowed": False
        }

    if unchanged:
        tracking[email_type]["consecutive_approvals"] += 1
    else:
        tracking[email_type]["consecutive_approvals"] = 0
        tracking[email_type]["autonomous_allowed"] = False

    if tracking[email_type]["consecutive_approvals"] >= 20:
        tracking[email_type]["autonomous_allowed"] = True

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(tracking, file, indent=4)

    return tracking[email_type]








def learn_from_feedback():

    file_path = "human_feedback.jsonl"

    if not os.path.exists(file_path):
        print("\nNo human feedback available.")
        return []

    feedback_records = []

    with open(file_path, "r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                feedback_records.append(json.loads(line))

    print("\nHuman Feedback Summary:")
    print("Total corrections:", len(feedback_records))

    return feedback_records








def get_feedback_opening(email_type):

    feedback_records = learn_from_feedback()

    for record in reversed(feedback_records):

        if record.get("email_type") == email_type:

            lines = [
                line.strip()
                for line in record["edited_draft"].splitlines()
                if line.strip()
            ]

            if len(lines) >= 2:
                return lines[1]

            elif len(lines) == 1:
                return lines[0]

    return "Thank you for contacting us."






def read_customer_email():

    with open("sample_email.json", "r", encoding="utf-8") as file:
        email = json.load(file)

    return email






def create_reply_draft(email, knowledge_result):

    answer = knowledge_result["answer"]

    # Check whether human support is required
    if knowledge_result.get("needs_human", False) or "[needs_human]" in answer.lower():

        return f"""
Hi {email["customer_name"]},

Thank you for contacting our support team.

We don't currently have enough information to answer your question accurately.
Your question needs to be reviewed by our support team.

We appreciate your patience.

Best regards,
Customer Support Team
"""

    email_type = get_email_type(email)

    opening = get_feedback_opening(email_type)

    reply = f"""
Hi {email["customer_name"]},

{opening}

{answer}

Please let us know if you need any further assistance.

Best regards,
Customer Support Team
"""

    return reply






def save_email_draft(email, draft):

    draft_data = {
        "customer_name": email["customer_name"],
        "customer_email": email["customer_email"],
        "subject": "Re: " + email["subject"],
        "draft_reply": draft,
        "status": "pending_approval",
        "human_edited": False,
        "email_type": get_email_type(email)
    }

    with open("email_drafts.json", "w", encoding="utf-8") as file:
        json.dump(draft_data, file, indent=4)

    print("\nEmail draft saved successfully!")







def approve_email_draft():

    choice = input("\nDo you approve this email draft? (yes/no): ")

    with open("email_drafts.json", "r", encoding="utf-8") as file:
        draft_data = json.load(file)

    if choice.lower() == "yes":

        draft_data["status"] = "approved"

        with open("email_drafts.json", "w", encoding="utf-8") as file:
            json.dump(draft_data, file, indent=4)

        print("\nEmail draft approved successfully!")

        return True

    else:

        draft_data["status"] = "rejected"

        with open("email_drafts.json", "w", encoding="utf-8") as file:
            json.dump(draft_data, file, indent=4)

        print("\nEmail draft was not approved.")

        return False




def edit_email_draft():

    with open("email_drafts.json", "r", encoding="utf-8") as file:
        draft_data = json.load(file)

    print("\nCurrent Email Draft:")
    print(draft_data["draft_reply"])

    print("\nEnter your edited reply.")
    print("Type END on a new line when finished:")

    edited_lines = []

    while True:
        line = input()

        if line == "END":
            break

        edited_lines.append(line)

    edited_reply = "\n".join(edited_lines)

    original_draft = draft_data["draft_reply"]

    if edited_reply.strip():

        if edited_reply.strip() != original_draft.strip():

            draft_data["original_draft"] = original_draft
            draft_data["draft_reply"] = edited_reply
            draft_data["human_edited"] = True

            with open("email_drafts.json", "w", encoding="utf-8") as file:
                json.dump(draft_data, file, indent=4)

            feedback = {
                "customer_email": draft_data["customer_email"],
                "subject": draft_data["subject"],
                "email_type": draft_data["email_type"],
                "original_draft": original_draft,
                "edited_draft": edited_reply
            }

            with open("human_feedback.jsonl", "a", encoding="utf-8") as file:
                file.write(json.dumps(feedback) + "\n")

            print("\nHuman-edited reply saved successfully!")

        else:
            print("\nNo changes were made.")

    else:
        print("\nNo changes were made.")






if __name__ == "__main__":


    # Load previous human feedback
    feedback_records = learn_from_feedback()

    
    # Read the customer email
    email = read_customer_email()

    # Get an answer from Knowledge Brain
    result = get_knowledge_answer(email["body"])

    print("\nCustomer Details:")
    print("Name:", email["customer_name"])
    print("Email:", email["customer_email"])
    print("Subject:", email["subject"])

    print("\nCustomer Question:")
    print(email["body"])

    print("\nKnowledge Brain Answer:")
    print(result["answer"])

    print("\nSources:")
    print(result["sources"])



    # Create an email reply draft
    draft = create_reply_draft(email, result)

    print("\nGenerated Email Reply:")
    print(draft)

    # Save the email draft
    save_email_draft(email, draft)


    # Allow human to edit the email draft
    edit_email_draft()

 
    # Ask for human approval
    approved = approve_email_draft()

    # Update approval tracking
    with open("email_drafts.json", "r", encoding="utf-8") as file:
        draft_data = json.load(file)

    email_type = draft_data["email_type"]

    unchanged = not draft_data["human_edited"]

    tracking = update_approval_tracking(email_type, unchanged and approved)

    print("\nApproval Tracking:")
    print("Email Type:", email_type)
    print("Consecutive Approvals:", tracking["consecutive_approvals"])
    print("Autonomous Sending Allowed:", tracking["autonomous_allowed"])
