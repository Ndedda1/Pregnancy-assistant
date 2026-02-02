# pregnancy_chatbot.py

# Knowledge base of danger signs
DANGER_SIGNS = {
    "bleeding": {
        "description": "Any vaginal bleeding during pregnancy",
        "action": "Immediate referral to higher-level facility",
        "urgency": "emergency"
    },
    "severe_headache": {
        "description": "Severe headache, especially with blurred vision or swelling",
        "action": "Urgent referral (possible pre-eclampsia)",
        "urgency": "emergency"
    },
    "blurred_vision": {
        "description": "Blurred vision",
        "action": "Urgent referral (possible pre-eclampsia)",
        "urgency": "emergency"
    },
    "convulsions": {
        "description": "Seizures or convulsions",
        "action": "Immediate emergency referral",
        "urgency": "emergency"
    },
    "fever": {
        "description": "Fever above 38°C",
        "action": "Referral if severe or persistent",
        "urgency": "warning"
    },
    "reduced_fetal_movement": {
        "description": "Reduced fetal movements",
        "action": "Urgent referral",
        "urgency": "emergency"
    },
    "swelling": {
        "description": "Severe swelling of hands, feet, or face",
        "action": "Urgent referral (possible pre-eclampsia)",
        "urgency": "emergency"
    }
}

# Questions to ask, in order
QUESTIONS = [
    {"key": "gestational_age", "question": "How many weeks pregnant is the woman?", "type": "number"},
    {"key": "main_symptom", "question": "What is the main symptom or concern today?", "type": "text"},
    {"key": "bleeding", "question": "Is there any vaginal bleeding? (Yes/No)", "type": "yesno"},
    {"key": "severe_headache", "question": "Is there a severe headache? (Yes/No)", "type": "yesno"},
    {"key": "blurred_vision", "question": "Is there blurred vision? (Yes/No)", "type": "yesno"},
    {"key": "convulsions", "question": "Any convulsions or seizures? (Yes/No)", "type": "yesno"},
    {"key": "fever", "question": "Is there a fever above 38°C? (Yes/No)", "type": "yesno"},
    {"key": "reduced_fetal_movement", "question": "Is there reduced fetal movement? (Yes/No)", "type": "yesno"},
    {"key": "swelling", "question": "Is there severe swelling of hands, feet, or face? (Yes/No)", "type": "yesno"},
]

def run_chat():
    print("Hello! I can help you assess pregnancy cases safely.")
    print("I am not a substitute for clinical judgment. Let's start with some questions.\n")
    
    answers = {}

    for q in QUESTIONS:
        while True:
            user_input = input(q["question"] + " ").strip()
            
            if q["type"] == "number":
                try:
                    answers[q["key"]] = int(user_input)
                    break
                except ValueError:
                    print("Please enter a valid number.")
            elif q["type"] == "yesno":
                if user_input.lower() in ["yes", "no"]:
                    answers[q["key"]] = user_input.lower()
                    break
                else:
                    print("Please answer 'Yes' or 'No'.")
            else:
                answers[q["key"]] = user_input
                break

    print("\nAssessment Results:")
    flagged = False
    for key, value in answers.items():
        if key in DANGER_SIGNS and value == "yes":
            flagged = True
            sign = DANGER_SIGNS[key]
            print(f"- Danger sign detected: {sign['description']}")
            print(f"  Action: {sign['action']}")
    
    if not flagged:
        print("- No major danger signs detected. Monitor and provide routine care.")
    
    print("\nRemember: Always follow national guidelines and clinical judgment.")

if __name__ == "__main__":
    run_chat()
