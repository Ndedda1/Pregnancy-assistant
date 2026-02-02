import streamlit as st
import csv
from datetime import datetime
import plotly.graph_objects as go
import re

CSV_FILE = "assessments.csv"

# --- Signs and symptoms checklist with urgency ---
SIGNS_SYMPTOMS = [
    {"key": "bleeding", "question": "Vaginal bleeding?", "icon": "🩸", "urgency": "emergency", "description": "Could indicate miscarriage, placenta previa, or abruption."},
    {"key": "severe_headache", "question": "Severe headache?", "icon": "🤯", "urgency": "emergency", "description": "May suggest pre-eclampsia."},
    {"key": "blurred_vision", "question": "Blurred vision?", "icon": "👀", "urgency": "emergency", "description": "Can indicate high blood pressure complications."},
    {"key": "convulsions", "question": "Convulsions or seizures?", "icon": "⚡", "urgency": "emergency", "description": "Immediate medical attention needed."},
    {"key": "fever", "question": "Fever above 38°C?", "icon": "🌡️", "urgency": "warning", "description": "Could indicate infection."},
    {"key": "reduced_fetal_movement", "question": "Reduced fetal movement?", "icon": "🤰", "urgency": "emergency", "description": "Needs immediate assessment."},
    {"key": "swelling", "question": "Severe swelling of hands, feet, or face?", "icon": "🖐️", "urgency": "warning", "description": "Could indicate pre-eclampsia."},
    {"key": "nausea", "question": "Nausea or vomiting?", "icon": "🤢", "urgency": "info", "description": "Common in pregnancy, monitor hydration and nutrition."},
    {"key": "fatigue", "question": "Unusual fatigue?", "icon": "😴", "urgency": "info", "description": "Monitor rest and nutrition."},
    {"key": "abdominal_pain", "question": "Abdominal pain?", "icon": "💢", "urgency": "warning", "description": "Could indicate miscarriage or placental issues."},
    {"key": "urinary_issues", "question": "Pain or burning during urination?", "icon": "🚻", "urgency": "warning", "description": "May indicate urinary tract infection."},
]

# --- Routine care and patient advice ---
ROUTINE_CARE_TRIMESTER = {
    "First trimester": """- Take folic acid supplements
- Stay hydrated
- Eat small, frequent meals
- Monitor for severe nausea or bleeding
- Attend first ANC visit""",
    "Second trimester": """- Continue routine ANC visits
- Monitor fetal growth
- Maintain balanced diet and hydration
- Rest as needed
- Check BP regularly""",
    "Third trimester": """- Monitor fetal movement daily
- Prepare for delivery (birth plan)
- Monitor for swelling, high BP, and bleeding
- Continue nutrition and hydration
- Attend all ANC visits"""
}

PATIENT_ADVICE = """- Report immediately if you notice bleeding, severe headache, blurred vision, convulsions, or reduced fetal movement
- Stay hydrated and eat small frequent meals
- Rest when tired and avoid stress
- Follow ANC recommendations
"""

# --- Role & trimester-specific actions per symptom ---
ACTIONS = {
    "bleeding": {
        "CHV": "Refer urgently to higher-level facility.",
        "Nurse": "Refer urgently to higher-level facility.",
        "Other": "Refer urgently to higher-level facility.",
        "Doctor": {
            "First trimester": "Assess for miscarriage, stabilize patient, monitor vitals.",
            "Second trimester": "Assess for placental issues, monitor, consider admission if severe.",
            "Third trimester": "Check for placental abruption or previa, monitor, admit if needed."
        },
        "Clinical Officer": {
            "First trimester": "Assess for miscarriage, stabilize patient, monitor vitals.",
            "Second trimester": "Assess for placental issues, monitor, consider admission if severe.",
            "Third trimester": "Check for placental abruption or previa, monitor, admit if needed."
        }
    },
    "severe_headache": {
        "CHV": "Refer urgently to higher-level facility.",
        "Nurse": "Refer urgently to higher-level facility.",
        "Other": "Refer urgently to higher-level facility.",
        "Doctor": "Check BP for pre-eclampsia, consider antihypertensives, admit if severe.",
        "Clinical Officer": "Check BP for pre-eclampsia, consider antihypertensives, admit if severe."
    },
    "blurred_vision": {
        "CHV": "Refer urgently to higher-level facility.",
        "Nurse": "Refer urgently to higher-level facility.",
        "Other": "Refer urgently to higher-level facility.",
        "Doctor": "Check BP, assess for pre-eclampsia, manage as needed.",
        "Clinical Officer": "Check BP, assess for pre-eclampsia, manage as needed."
    },
    "convulsions": {
        "CHV": "Refer urgently to higher-level facility.",
        "Nurse": "Refer urgently to higher-level facility.",
        "Other": "Refer urgently to higher-level facility.",
        "Doctor": "Stabilize airway, manage seizures, admit immediately.",
        "Clinical Officer": "Stabilize airway, manage seizures, admit immediately."
    },
    "fever": {
        "CHV": "Advise to see a nurse/doctor if persistent.",
        "Nurse": "Assess for infection, give antipyretics, monitor.",
        "Other": "Monitor and advise medical assessment.",
        "Doctor": "Assess cause of fever, manage infection as appropriate.",
        "Clinical Officer": "Assess cause of fever, manage infection as appropriate."
    },
    "reduced_fetal_movement": {
        "CHV": "Refer urgently to higher-level facility.",
        "Nurse": "Monitor and refer urgently if persists.",
        "Other": "Refer urgently to higher-level facility.",
        "Doctor": "Assess fetal wellbeing immediately, consider monitoring/admission.",
        "Clinical Officer": "Assess fetal wellbeing immediately, consider monitoring/admission."
    },
    "swelling": {
        "CHV": "Advise to see nurse/doctor.",
        "Nurse": "Check BP, assess for pre-eclampsia, monitor.",
        "Other": "Advise medical assessment.",
        "Doctor": "Assess BP, consider antihypertensives, monitor.",
        "Clinical Officer": "Assess BP, consider antihypertensives, monitor."
    },
    "nausea": {
        "CHV": "Advise hydration and small frequent meals.",
        "Nurse": "Monitor hydration, consider antiemetics if severe.",
        "Other": "Advise hydration and medical review if persists.",
        "Doctor": "Prescribe antiemetics if necessary, advise hydration and diet.",
        "Clinical Officer": "Prescribe antiemetics if necessary, advise hydration and diet."
    },
    "fatigue": {
        "CHV": "Advise rest and balanced diet.",
        "Nurse": "Monitor nutrition and rest, advise ANC check.",
        "Other": "Advise rest and nutrition.",
        "Doctor": "Investigate for anemia or other causes if persistent.",
        "Clinical Officer": "Investigate for anemia or other causes if persistent."
    },
    "abdominal_pain": {
        "CHV": "Refer to nurse or higher facility.",
        "Nurse": "Assess severity, consider referral.",
        "Other": "Refer to medical professional.",
        "Doctor": "Assess cause (miscarriage, placental), manage appropriately.",
        "Clinical Officer": "Assess cause (miscarriage, placental), manage appropriately."
    },
    "urinary_issues": {
        "CHV": "Advise to see nurse/doctor for possible UTI.",
        "Nurse": "Assess and treat UTI if confirmed.",
        "Other": "Advise medical assessment.",
        "Doctor": "Confirm and treat UTI with appropriate antibiotics.",
        "Clinical Officer": "Confirm and treat UTI with appropriate antibiotics."
    }
}

# --- Initialize session state ---
for var in ["answers", "role_selected", "role", "trimester", "symptom_index", "completed"]:
    if var not in st.session_state:
        if var == "answers":
            st.session_state[var] = {}
        elif var == "symptom_index":
            st.session_state[var] = 0
        else:
            st.session_state[var] = False

# --- Mode selection ---
mode = st.sidebar.radio("Select Mode:", ["Structured Assessment", "Scenario Q&A"])

# --- Role selection ---
if not st.session_state.role_selected:
    role = st.sidebar.selectbox("Select your role:", ["CHV", "Nurse", "Clinical Officer", "Doctor", "Other"])
    if st.sidebar.button("Confirm Role"):
        st.session_state.role = role
        st.session_state.role_selected = True
        st.success(f"Role set as {role}.")

# --- Structured Assessment Mode ---
if mode == "Structured Assessment" and st.session_state.role_selected:
    # --- Gestational age ---
    if "gestational_age" not in st.session_state.answers:
        gest_input = st.sidebar.number_input("Gestational age (weeks)", min_value=1, max_value=42, value=1)
        if st.sidebar.button("Submit Gestational Age"):
            st.session_state.answers["gestational_age"] = int(gest_input)
            if gest_input <= 12:
                st.session_state.trimester = "First trimester"
            elif gest_input <= 26:
                st.session_state.trimester = "Second trimester"
            else:
                st.session_state.trimester = "Third trimester"
            st.success(f"Trimester: {st.session_state.trimester}")

    # --- Symptom assessment loop ---
    if "gestational_age" in st.session_state.answers and not st.session_state.completed:
        if st.session_state.symptom_index < len(SIGNS_SYMPTOMS):
            symptom = SIGNS_SYMPTOMS[st.session_state.symptom_index]
            with st.container():
                st.markdown(f"### {symptom['icon']} {st.session_state.symptom_index+1}. {symptom['question']}")
                ans = st.radio("Answer:", ["Yes", "No"], key=symptom["key"])
                with st.expander("ℹ️ More info"):
                    st.write(symptom.get("description", ""))
                if st.button("Submit Answer", key=f"submit_{symptom['key']}"):
                    st.session_state.answers[symptom["key"]] = ans.lower()
                    st.session_state.symptom_index += 1
        else:
            st.session_state.completed = True

    # --- Results UI ---
    if st.session_state.completed:
        st.subheader("📝 Assessment Results")

        # --- Severity calculation with emergency override ---
        severity_score = 0
        max_score = len(SIGNS_SYMPTOMS)*3
        emergency_detected = False

        for s in SIGNS_SYMPTOMS:
            ans = st.session_state.answers.get(s["key"])
            if ans == "yes":
                if s["urgency"] == "emergency":
                    emergency_detected = True
                    severity_score += 3
                elif s["urgency"] == "warning":
                    severity_score += 2
                else:
                    severity_score += 1

        if emergency_detected:
            severity_percent = max(int((severity_score/max_score)*100), 80)
        else:
            severity_percent = int((severity_score/max_score)*100)

        # --- Gauge ---
        fig = go.Figure(go.Indicator(
            mode = "gauge+number",
            value = severity_percent,
            number={'suffix':'%'},
            title = {'text': "Patient Urgency / Severity", 'font': {'size': 20}},
            gauge = {
                'axis': {'range': [0, 100]},
                'bar': {'color': "darkred" if severity_percent>=66 else "gold" if severity_percent>=33 else "green"},
                'steps': [
                    {'range': [0, 33], 'color': "green"},
                    {'range': [33, 66], 'color': "gold"},
                    {'range': [66, 100], 'color': "red"}
                ],
                'threshold': {
                    'line': {'color': "black", 'width': 4},
                    'thickness': 0.75,
                    'value': severity_percent
                }
            }
        ))
        st.plotly_chart(fig, use_container_width=True)

        if severity_percent >= 66:
            severity_label = "High urgency → Immediate attention"
        elif severity_percent >= 33:
            severity_label = "Medium urgency → Monitor / see soon"
        else:
            severity_label = "Low urgency → Routine care"
        st.markdown(f"**Status:** {severity_label}")

        # --- Detailed symptom cards ---
        st.markdown("### Detailed Symptom Assessment")
        for symptom in SIGNS_SYMPTOMS:
            key = symptom["key"]
            if st.session_state.answers.get(key) == "yes":
                role_action = ACTIONS.get(key, {}).get(st.session_state.role)
                if isinstance(role_action, dict):
                    role_action = role_action.get(st.session_state.trimester, "Monitor and provide routine care")
                emoji = "❌" if symptom["urgency"]=="emergency" else "⚠️" if symptom["urgency"]=="warning" else "ℹ️"
                card_color = "#f8d7da" if symptom["urgency"]=="emergency" else "#fff3cd" if symptom["urgency"]=="warning" else "#d1ecf1"
                text_color = "#721c24" if symptom["urgency"]=="emergency" else "#856404" if symptom["urgency"]=="warning" else "#0c5460"
                with st.container():
                    with st.expander(f"{emoji} {symptom['icon']} {symptom['question']}"):
                        st.markdown(
                            f"<div style='border:2px solid {text_color}; border-radius:10px; padding:10px; background-color:{card_color}; color:{text_color}; font-weight:bold;'>{role_action}<br><small>{symptom.get('description','')}</small></div>",
                            unsafe_allow_html=True
                        )

        # --- Routine care ---
        st.markdown("### ✅ Routine Care Guidance")
        care = ROUTINE_CARE_TRIMESTER.get(st.session_state.trimester, "")
        st.markdown(
            f"<div style='border:2px solid #28a745; border-radius:10px; padding:12px; background-color:#d4edda; color:#155724; font-weight:bold;'>{care.replace(chr(10),'<br>')}</div>",
            unsafe_allow_html=True
        )

        # --- Patient advice ---
        st.markdown("### ❤️ Patient Advice / Counseling")
        st.markdown(
            f"<div style='border:2px solid #004085; border-radius:10px; padding:12px; background-color:#cce5ff; color:#002752; font-weight:bold;'>{PATIENT_ADVICE.replace(chr(10),'<br>')}</div>",
            unsafe_allow_html=True
        )

        st.markdown(f"🗓️ **Trimester:** {st.session_state.trimester}")
        st.markdown("⚠️ **Reminder:** Always follow national guidelines and clinical judgment.")

        # --- CSV logging ---
        row = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "role": st.session_state.role,
            "gestational_age": st.session_state.answers.get("gestational_age", ""),
            "trimester": st.session_state.trimester,
            "severity_percent": severity_percent
        }
        for symptom in SIGNS_SYMPTOMS:
            row[symptom["key"]] = st.session_state.answers.get(symptom["key"], "")
        try:
            with open(CSV_FILE, "x", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=row.keys())
                writer.writeheader()
        except FileExistsError:
            pass
        with open(CSV_FILE, "a", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=row.keys())
            writer.writerow(row)
        st.success(f"✅ Assessment saved to `{CSV_FILE}`.")

        if st.button("Start New Case"):
            for var in ["answers", "symptom_index", "completed", "trimester"]:
                if var == "answers":
                    st.session_state[var] = {}
                elif var == "symptom_index":
                    st.session_state[var] = 0
                else:
                    st.session_state[var] = False

# --- Symptom causes & suggested actions for Scenario Q&A ---
SYMPTOM_CAUSES_REMEDIES = {
    "bleeding": {
        "possible_causes": [
            "Miscarriage (especially in first trimester)",
            "Placenta previa",
            "Placental abruption"
        ],
        "suggested_actions": [
            "Stabilize patient",
            "Monitor vital signs",
            "Urgent referral if severe"
        ]
    },
    "severe_headache": {
        "possible_causes": [
            "Pre-eclampsia",
            "Migraine",
            "Dehydration"
        ],
        "suggested_actions": [
            "Check blood pressure",
            "Consider antihypertensives if indicated",
            "Urgent referral if severe"
        ]
    },
    "blurred_vision": {
        "possible_causes": [
            "Pre-eclampsia",
            "Migraine",
            "Eye strain"
        ],
        "suggested_actions": [
            "Check blood pressure",
            "Assess for pre-eclampsia",
            "Monitor and refer if severe"
        ]
    },
    "convulsions": {
        "possible_causes": ["Eclampsia", "Seizure disorder"],
        "suggested_actions": [
            "Stabilize airway",
            "Manage seizures",
            "Admit immediately"
        ]
    },
    "fever": {
        "possible_causes": ["Urinary tract infection", "Malaria", "Other infections"],
        "suggested_actions": [
            "Measure temperature and vitals",
            "Hydrate patient",
            "Consider antipyretics or antibiotics as appropriate"
        ]
    },
    "reduced_fetal_movement": {
        "possible_causes": ["Fetal distress", "Maternal perception variation"],
        "suggested_actions": [
            "Assess fetal wellbeing immediately",
            "Consider monitoring/admission"
        ]
    },
    "swelling": {
        "possible_causes": ["Pre-eclampsia", "Normal pregnancy swelling"],
        "suggested_actions": [
            "Check blood pressure",
            "Monitor edema",
            "Refer if severe"
        ]
    },
    "nausea": {
        "possible_causes": ["Normal early pregnancy", "Gastroenteritis"],
        "suggested_actions": [
            "Hydrate",
            "Eat small frequent meals",
            "Consider antiemetics if severe"
        ]
    },
    "fatigue": {
        "possible_causes": ["Anemia", "Normal pregnancy fatigue", "Thyroid issues"],
        "suggested_actions": [
            "Ensure rest and balanced diet",
            "Investigate underlying causes if persistent"
        ]
    },
    "abdominal_pain": {
        "possible_causes": ["Miscarriage", "Placental issues", "Braxton Hicks contractions"],
        "suggested_actions": [
            "Assess severity",
            "Monitor vital signs",
            "Refer if concerning"
        ]
    },
    "urinary_issues": {
        "possible_causes": ["Urinary tract infection"],
        "suggested_actions": [
            "Urine test",
            "Antibiotic treatment if confirmed"
        ]
    }
}

# --- Symptom causes & suggested actions for Scenario Q&A ---
SYMPTOM_CAUSES_REMEDIES = {
    "bleeding": {
        "possible_causes": [
            "Miscarriage (especially in first trimester)",
            "Placenta previa",
            "Placental abruption"
        ],
        "suggested_actions": [
            "Stabilize patient",
            "Monitor vital signs",
            "Urgent referral if severe"
        ]
    },
    "severe_headache": {
        "possible_causes": [
            "Pre-eclampsia",
            "Migraine",
            "Dehydration"
        ],
        "suggested_actions": [
            "Check blood pressure",
            "Consider antihypertensives if indicated",
            "Urgent referral if severe"
        ]
    },
    "blurred_vision": {
        "possible_causes": [
            "Pre-eclampsia",
            "Migraine",
            "Eye strain"
        ],
        "suggested_actions": [
            "Check blood pressure",
            "Assess for pre-eclampsia",
            "Monitor and refer if severe"
        ]
    },
    "convulsions": {
        "possible_causes": ["Eclampsia", "Seizure disorder"],
        "suggested_actions": [
            "Stabilize airway",
            "Manage seizures",
            "Admit immediately"
        ]
    },
    "fever": {
        "possible_causes": ["Urinary tract infection", "Malaria", "Other infections"],
        "suggested_actions": [
            "Measure temperature and vitals",
            "Hydrate patient",
            "Consider antipyretics or antibiotics as appropriate"
        ]
    },
    "reduced_fetal_movement": {
        "possible_causes": ["Fetal distress", "Maternal perception variation"],
        "suggested_actions": [
            "Assess fetal wellbeing immediately",
            "Consider monitoring/admission"
        ]
    },
    "swelling": {
        "possible_causes": ["Pre-eclampsia", "Normal pregnancy swelling"],
        "suggested_actions": [
            "Check blood pressure",
            "Monitor edema",
            "Refer if severe"
        ]
    },
    "nausea": {
        "possible_causes": ["Normal early pregnancy", "Gastroenteritis"],
        "suggested_actions": [
            "Hydrate",
            "Eat small frequent meals",
            "Consider antiemetics if severe"
        ]
    },
    "fatigue": {
        "possible_causes": ["Anemia", "Normal pregnancy fatigue", "Thyroid issues"],
        "suggested_actions": [
            "Ensure rest and balanced diet",
            "Investigate underlying causes if persistent"
        ]
    },
    "abdominal_pain": {
        "possible_causes": ["Miscarriage", "Placental issues", "Braxton Hicks contractions"],
        "suggested_actions": [
            "Assess severity",
            "Monitor vital signs",
            "Refer if concerning"
        ]
    },
    "urinary_issues": {
        "possible_causes": ["Urinary tract infection"],
        "suggested_actions": [
            "Urine test",
            "Antibiotic treatment if confirmed"
        ]
    }
}

# --- Updated Scenario Q&A Mode ---
if mode == "Scenario Q&A" and st.session_state.role_selected:
    st.subheader("💬 Scenario Q&A Mode")
    user_input = st.text_area("Describe the patient scenario (gestational age, symptoms, etc.)")

    if st.button("Get Advice"):
        if user_input.strip():
            # --- Extract gestational age ---
            ga_match = re.search(r'(\d+)\s*(week|wk)', user_input.lower())
            if ga_match:
                gest_age = int(ga_match.group(1))
                if gest_age <= 12:
                    trimester = "First trimester"
                elif gest_age <= 26:
                    trimester = "Second trimester"
                else:
                    trimester = "Third trimester"
            else:
                trimester = "Unknown"

            # --- Detect symptoms ---
            detected_symptoms = []
            for s in SIGNS_SYMPTOMS:
                if re.search(s["key"].replace("_"," "), user_input.lower()):
                    detected_symptoms.append(s)

            if not detected_symptoms:
                st.warning("⚠️ Could not detect any symptoms from your input. Try using keywords like 'bleeding', 'headache', 'nausea', etc.")
            else:
                st.markdown(f"**Trimester:** {trimester}")
                st.markdown("### Detected Symptoms and Advice")
                severity_score = 0
                emergency_detected = False
                max_score = len(SIGNS_SYMPTOMS)*3

                for s in detected_symptoms:
                    key = s["key"]
                    emoji = "❌" if s["urgency"]=="emergency" else "⚠️" if s["urgency"]=="warning" else "ℹ️"

                    # --- Role-specific action ---
                    role_action = ACTIONS.get(key, {}).get(st.session_state.role)
                    if isinstance(role_action, dict):
                        role_action = role_action.get(trimester, "Monitor and provide routine care")

                    # --- Possible causes & remedies ---
                    causes = SYMPTOM_CAUSES_REMEDIES.get(key, {}).get("possible_causes", [])
                    remedies = SYMPTOM_CAUSES_REMEDIES.get(key, {}).get("suggested_actions", [])

                    st.markdown(f"#### {emoji} {s['icon']} {s['question']}")
                    st.markdown(f"**Role Action:** {role_action}")
                    if causes:
                        st.markdown(f"**Possible Causes:**<br>- " + "<br>- ".join(causes), unsafe_allow_html=True)
                    if remedies:
                        st.markdown(f"**Suggested Actions / Remedies:**<br>- " + "<br>- ".join(remedies), unsafe_allow_html=True)

                    # --- Severity calculation ---
                    if s["urgency"]=="emergency":
                        emergency_detected = True
                        severity_score +=3
                    elif s["urgency"]=="warning":
                        severity_score +=2
                    else:
                        severity_score +=1

                if emergency_detected:
                    severity_percent = max(int((severity_score/max_score)*100), 80)
                else:
                    severity_percent = int((severity_score/max_score)*100)

                st.markdown(f"**Estimated Severity / Urgency:** {severity_percent}%")
                if severity_percent >= 66:
                    st.markdown("**High urgency → Immediate attention**")
                elif severity_percent >=33:
                    st.markdown("**Medium urgency → Monitor / see soon**")
                else:
                    st.markdown("**Low urgency → Routine care**")

                # --- Routine care ---
                if trimester in ROUTINE_CARE_TRIMESTER:
                    care = ROUTINE_CARE_TRIMESTER[trimester]
                    st.markdown("### ✅ Routine Care Guidance")
                    st.markdown(
                        f"<div style='border:2px solid #28a745; border-radius:10px; padding:12px; background-color:#d4edda; color:#155724; font-weight:bold;'>{care.replace(chr(10),'<br>')}</div>",
                        unsafe_allow_html=True
                    )
                # --- Patient advice ---
                st.markdown("### ❤️ Patient Advice / Counseling")
                st.markdown(
                    f"<div style='border:2px solid #004085; border-radius:10px; padding:12px; background-color:#cce5ff; color:#002752; font-weight:bold;'>{PATIENT_ADVICE.replace(chr(10),'<br>')}</div>",
                    unsafe_allow_html=True
                )
