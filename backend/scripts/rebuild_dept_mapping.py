"""
Rebuild department mapping with comprehensive rules covering all 773 diseases.
"""
import joblib, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_DIR = os.path.join(BASE_DIR, "models")

meta = joblib.load(os.path.join(MODEL_DIR, "symptom_binarizer.joblib"))
diseases = meta.get("diseases", [])
print(f"Total diseases: {len(diseases)}")

DEPT_RULES = {
    # CARDIOLOGY
    "heart attack": "Cardiology", "myocardial": "Cardiology", "coronary": "Cardiology",
    "angina": "Cardiology", "arrhythmia": "Cardiology", "atrial fibrillation": "Cardiology",
    "heart failure": "Cardiology", "cardiac": "Cardiology", "pericarditis": "Cardiology",
    "endocarditis": "Cardiology", "cardiomyopathy": "Cardiology", "hypertension": "Cardiology",
    "hypertensive": "Cardiology", "sick sinus": "Cardiology", "heart": "Cardiology",
    "aortic": "Cardiology", "mitral": "Cardiology", "valve": "Cardiology",

    # NEUROLOGY
    "migraine": "Neurology", "epilepsy": "Neurology", "seizure": "Neurology",
    "stroke": "Neurology", "parkinson": "Neurology", "alzheimer": "Neurology",
    "dementia": "Neurology", "multiple sclerosis": "Neurology", "meningitis": "Neurology",
    "encephalitis": "Neurology", "neuropathy": "Neurology", "vertigo": "Neurology",
    "paralysis": "Neurology", "bell's palsy": "Neurology", "trigeminal": "Neurology",
    "headache after lumbar": "Neurology", "brain": "Neurology", "spinal": "Neurology",
    "panic disorder": "Neurology", "tinnitus": "Neurology", "transient ischemic": "Neurology",
    "ischemic attack": "Neurology", "restless leg": "Neurology", "narcolepsy": "Neurology",
    "chronic pain": "Neurology", "fibromyalgia": "Neurology", "neuralgia": "Neurology",
    "nerve": "Neurology", "cerebral": "Neurology", "intracranial": "Neurology",

    # PULMONOLOGY
    "pneumonia": "Pulmonology", "asthma": "Pulmonology", "bronchitis": "Pulmonology",
    "tuberculosis": "Pulmonology", "copd": "Pulmonology", "emphysema": "Pulmonology",
    "pleurisy": "Pulmonology", "pulmonary": "Pulmonology", "respiratory": "Pulmonology",
    "lung": "Pulmonology", "pleural": "Pulmonology", "pneumothorax": "Pulmonology",
    "vocal cord": "Pulmonology", "laryngitis": "Pulmonology", "croup": "Pulmonology",
    "atelectasis": "Pulmonology", "bronchiectasis": "Pulmonology", "sarcoidosis": "Pulmonology",
    "sleep apnea": "Pulmonology",

    # GASTROENTEROLOGY
    "gastritis": "Gastroenterology", "gastroenteritis": "Gastroenterology",
    "hepatitis": "Gastroenterology", "cirrhosis": "Gastroenterology", "liver": "Gastroenterology",
    "jaundice": "Gastroenterology", "pancreatitis": "Gastroenterology",
    "pancreatic": "Gastroenterology", "ulcer": "Gastroenterology", "colitis": "Gastroenterology",
    "crohn": "Gastroenterology", "irritable bowel": "Gastroenterology",
    "celiac": "Gastroenterology", "gallstone": "Gastroenterology",
    "cholecystitis": "Gastroenterology", "appendicitis": "Gastroenterology",
    "hernia": "Gastroenterology", "pyloric": "Gastroenterology", "bowel": "Gastroenterology",
    "colon": "Gastroenterology", "rectal": "Gastroenterology", "hemorrhoid": "Gastroenterology",
    "esophageal": "Gastroenterology", "dyspepsia": "Gastroenterology",
    "salivary gland": "Gastroenterology", "peritonitis": "Gastroenterology",
    "choledocholithiasis": "Gastroenterology", "cholangitis": "Gastroenterology",
    "diverticulitis": "Gastroenterology", "intestinal": "Gastroenterology",
    "abdominal": "Gastroenterology", "stomach": "Gastroenterology",

    # ENDOCRINOLOGY
    "diabetes": "Endocrinology", "diabetic": "Endocrinology", "thyroid": "Endocrinology",
    "hyperthyroid": "Endocrinology", "hypothyroid": "Endocrinology",
    "cushing": "Endocrinology", "addison": "Endocrinology", "pituitary": "Endocrinology",
    "adrenal": "Endocrinology", "metabolic disorder": "Endocrinology",
    "obesity": "Endocrinology", "hypoglycemia": "Endocrinology",
    "hyperglycemia": "Endocrinology", "turner syndrome": "Endocrinology",
    "growth hormone": "Endocrinology", "goiter": "Endocrinology",
    "hyperparathyroid": "Endocrinology", "hypoparathyroid": "Endocrinology",

    # DERMATOLOGY
    "acne": "Dermatology", "eczema": "Dermatology", "psoriasis": "Dermatology",
    "dermatitis": "Dermatology", "fungal infection": "Dermatology", "ringworm": "Dermatology",
    "scabies": "Dermatology", "urticaria": "Dermatology", "hives": "Dermatology",
    "rosacea": "Dermatology", "vitiligo": "Dermatology", "melanoma": "Dermatology",
    "skin cancer": "Dermatology", "cellulitis": "Dermatology", "impetigo": "Dermatology",
    "wart": "Dermatology", "abscess of mouth": "Dermatology", "skin": "Dermatology",
    "alopecia": "Dermatology", "nail": "Dermatology", "ingrown toe": "Dermatology",
    "sebaceous": "Dermatology", "folliculitis": "Dermatology", "tinea": "Dermatology",

    # ORTHOPEDICS
    "fracture": "Orthopedics", "arthritis": "Orthopedics", "osteoporosis": "Orthopedics",
    "osteomyelitis": "Orthopedics", "osteochondrosis": "Orthopedics",
    "scoliosis": "Orthopedics", "tendinitis": "Orthopedics", "bursitis": "Orthopedics",
    "carpal tunnel": "Orthopedics", "gout": "Orthopedics", "disc": "Orthopedics",
    "knee": "Orthopedics", "shoulder": "Orthopedics", "bone": "Orthopedics",
    "joint": "Orthopedics", "injury to the": "Orthopedics", "sprain": "Orthopedics",
    "dislocation": "Orthopedics", "rotator cuff": "Orthopedics",
    "spondylitis": "Orthopedics", "spondylosis": "Orthopedics",
    "plantar fasciitis": "Orthopedics", "tendon": "Orthopedics",
    "ligament": "Orthopedics", "muscular": "Orthopedics", "myopathy": "Orthopedics",
    "myositis": "Orthopedics",

    # UROLOGY
    "kidney": "Urology", "renal": "Urology", "urinary tract": "Urology",
    "urinary": "Urology", "bladder": "Urology", "prostate": "Urology",
    "nephrotic": "Urology", "nephritis": "Urology", "urolithiasis": "Urology",
    "kidney stone": "Urology", "cystitis": "Urology", "cryptorchidism": "Urology",
    "hydrocele": "Urology", "urethritis": "Urology", "incontinence": "Urology",

    # HEMATOLOGY
    "anemia": "Hematology", "leukemia": "Hematology", "lymphoma": "Hematology",
    "thalassemia": "Hematology", "hemophilia": "Hematology", "dengue": "Hematology",
    "blood disorder": "Hematology", "platelet": "Hematology",
    "white blood cell": "Hematology", "sickle cell": "Hematology",
    "polycythemia": "Hematology", "thrombocytopenia": "Hematology",
    "thrombophlebitis": "Hematology", "deep vein thrombosis": "Hematology",
    "coagulation": "Hematology",

    # PSYCHIATRY
    "depression": "Psychiatry", "anxiety": "Psychiatry", "bipolar": "Psychiatry",
    "schizophrenia": "Psychiatry", "insomnia": "Psychiatry", "ptsd": "Psychiatry",
    "obsessive": "Psychiatry", "eating disorder": "Psychiatry", "anorexia": "Psychiatry",
    "bulimia": "Psychiatry", "phobia": "Psychiatry", "psychosis": "Psychiatry",
    "autism": "Psychiatry", "adhd": "Psychiatry", "attention deficit": "Psychiatry",
    "substance abuse": "Psychiatry", "substance-related": "Psychiatry",
    "alcohol": "Psychiatry", "mental disorder": "Psychiatry",
    "personality disorder": "Psychiatry", "dissociative": "Psychiatry",
    "somatoform": "Psychiatry",

    # ENT
    "sinusitis": "ENT", "tonsillitis": "ENT", "otitis": "ENT",
    "ear infection": "ENT", "hearing loss": "ENT", "nasal polyp": "ENT",
    "rhinitis": "ENT", "pharyngitis": "ENT", "tonsil": "ENT",
    "adenoid": "ENT", "vocal cord polyp": "ENT", "deviated septum": "ENT",
    "mastoiditis": "ENT", "labyrinthitis": "ENT", "eustachian": "ENT",
    "epistaxis": "ENT", "laryngeal": "ENT",

    # OPHTHALMOLOGY
    "glaucoma": "Ophthalmology", "cataract": "Ophthalmology", "retinal": "Ophthalmology",
    "macular": "Ophthalmology", "conjunctivitis": "Ophthalmology", "uveitis": "Ophthalmology",
    "eye alignment": "Ophthalmology", "strabismus": "Ophthalmology",
    "amblyopia": "Ophthalmology", "eye": "Ophthalmology", "vision": "Ophthalmology",
    "corneal": "Ophthalmology", "retinopathy": "Ophthalmology",
    "chalazion": "Ophthalmology", "blepharitis": "Ophthalmology",
    "keratitis": "Ophthalmology", "optic": "Ophthalmology",

    # ONCOLOGY
    "cancer": "Oncology", "tumor": "Oncology", "malignant": "Oncology",
    "carcinoma": "Oncology", "sarcoma": "Oncology", "lymph node": "Oncology",
    "metastasis": "Oncology", "neoplasm": "Oncology", "adenoma": "Oncology",

    # INFECTIOUS DISEASE
    "malaria": "Infectious Disease", "typhoid": "Infectious Disease",
    "cholera": "Infectious Disease", "hiv": "Infectious Disease",
    "aids": "Infectious Disease", "sepsis": "Infectious Disease",
    "septicemia": "Infectious Disease", "leptospirosis": "Infectious Disease",
    "rabies": "Infectious Disease", "tetanus": "Infectious Disease",
    "diphtheria": "Infectious Disease", "measles": "Infectious Disease",
    "chickenpox": "Infectious Disease", "mumps": "Infectious Disease",
    "rubella": "Infectious Disease", "influenza": "Infectious Disease",
    "covid": "Infectious Disease", "viral infection": "Infectious Disease",
    "bacterial infection": "Infectious Disease", "poisoning": "Infectious Disease",
    "cysticercosis": "Infectious Disease", "parasitic": "Infectious Disease",
    "worm": "Infectious Disease", "schistosomiasis": "Infectious Disease",

    # ALLERGY & IMMUNOLOGY
    "allergy": "Allergy & Immunology", "allergic": "Allergy & Immunology",
    "anaphylaxis": "Allergy & Immunology", "lupus": "Allergy & Immunology",
    "autoimmune": "Allergy & Immunology", "rheumatoid": "Allergy & Immunology",
    "sjogren": "Allergy & Immunology", "vasculitis": "Allergy & Immunology",

    # GYNECOLOGY
    "vaginitis": "Gynecology", "atrophic vaginitis": "Gynecology",
    "endometriosis": "Gynecology", "ovarian": "Gynecology", "uterine": "Gynecology",
    "cervical": "Gynecology", "menstrual": "Gynecology", "pcos": "Gynecology",
    "polycystic": "Gynecology", "pregnancy": "Gynecology", "fibroid": "Gynecology",
    "vaginal": "Gynecology", "vulvar": "Gynecology", "pelvic": "Gynecology",
    "foreign body in the vagina": "Gynecology", "induced abortion": "Gynecology",
    "menopause": "Gynecology", "dysmenorrhea": "Gynecology",

    # PEDIATRICS
    "pediatric": "Pediatrics", "childhood": "Pediatrics", "neonatal": "Pediatrics",
    "infant": "Pediatrics", "teething": "Pediatrics",

    # VASCULAR SURGERY
    "varicose": "Vascular Surgery", "thrombosis": "Vascular Surgery",
    "aneurysm": "Vascular Surgery", "peripheral artery": "Vascular Surgery",
    "ischemia": "Vascular Surgery",

    # NEUROSURGERY
    "hydrocephalus": "Neurosurgery", "subdural": "Neurosurgery",
    "epidural": "Neurosurgery",

    # RHEUMATOLOGY
    "fibromyalgia": "Rheumatology", "spondylitis": "Rheumatology",
    "polymyalgia": "Rheumatology", "gout": "Rheumatology",

    # GENERAL SURGERY
    "peritonitis": "General Surgery", "abscess": "General Surgery",
    "fistula": "General Surgery", "wound": "General Surgery",
}

# Map every disease
disease_dept_map = {}
unmatched = []

for disease in diseases:
    d = disease.lower()
    matched_dept = None
    for kw in sorted(DEPT_RULES.keys(), key=len, reverse=True):
        if kw in d:
            matched_dept = DEPT_RULES[kw]
            break
    if matched_dept:
        disease_dept_map[disease] = matched_dept
    else:
        unmatched.append(disease)

matched_count = len(disease_dept_map)
print(f"Matched: {matched_count}/{len(diseases)} ({matched_count/len(diseases)*100:.1f}%)")
print(f"Unmatched: {len(unmatched)}")
if unmatched:
    print("Still unmatched:", unmatched[:10])

joblib.dump({
    'disease_dept_rules': DEPT_RULES,
    'disease_dept_map': disease_dept_map,
    'specialties': sorted(set(DEPT_RULES.values()))
}, os.path.join(MODEL_DIR, "department_mapping.joblib"))

print("✅ Department mapping rebuilt!")
