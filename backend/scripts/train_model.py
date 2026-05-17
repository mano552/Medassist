"""
MedAssist - Complete Model Training Script
Uses all 5 datasets:
1. Disease-Symptom Dataset.csv     → Disease prediction model (Random Forest)
2. Disease & Symptom Dataset.csv   → Additional symptom mapping
3. Drug Dataset.csv                → Drug recommendation by patient profile
4. Side Effects Dataset.csv        → Medicine → condition → side effects mapping
5. Medical Transcription.csv       → Department mapping from medical specialty
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score, classification_report
import joblib
import os
import json

print("=" * 60)
print("🚀 MedAssist - Full Model Training Pipeline")
print("=" * 60)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data", "raw")
MODEL_DIR = os.path.join(BASE_DIR, "models")
os.makedirs(MODEL_DIR, exist_ok=True)

# ─────────────────────────────────────────────────────────────
# STEP 1: Disease Prediction Model (Disease-Symptom Dataset)
# ─────────────────────────────────────────────────────────────
print("\n📊 STEP 1: Training Disease Prediction Model...")

df1 = pd.read_csv(os.path.join(DATA_DIR, "Disease-Symptom Dataset.csv"))
df1.columns = df1.columns.str.strip()

disease_col = next((c for c in df1.columns if 'disease' in c.lower()), None)
if not disease_col:
    print("❌ Disease column not found in Disease-Symptom Dataset!")
    exit()

y1 = df1[disease_col]
X1 = df1.drop(columns=[disease_col])
X1 = X1.dropna(axis=1, thresh=len(X1) * 0.3).fillna(0)

X_train, X_test, y_train, y_test = train_test_split(X1, y1, test_size=0.2, random_state=42)

model = RandomForestClassifier(
    n_estimators=200,
    max_depth=30,
    min_samples_split=4,
    min_samples_leaf=2,
    n_jobs=-1,
    random_state=42,
    class_weight='balanced'
)
model.fit(X_train, y_train)
acc = accuracy_score(y_test, model.predict(X_test))
print(f"   ✅ Disease Model Accuracy: {acc * 100:.2f}%")
print(f"   Features: {X1.shape[1]} | Diseases: {y1.nunique()}")

joblib.dump(model, os.path.join(MODEL_DIR, "disease_model.joblib"))
joblib.dump({
    'symptoms': X1.columns.tolist(),
    'disease_col': disease_col,
    'diseases': y1.unique().tolist()
}, os.path.join(MODEL_DIR, "symptom_binarizer.joblib"))

# ─────────────────────────────────────────────────────────────
# STEP 2: Build Symptom → Disease Lookup from Dataset 2
# ─────────────────────────────────────────────────────────────
print("\n📊 STEP 2: Building Symptom-Disease Lookup Map...")

df2 = pd.read_csv(os.path.join(DATA_DIR, "Disease & Symptom Dataset.csv"))
df2.columns = df2.columns.str.strip()

symptom_cols = [c for c in df2.columns if 'symptom' in c.lower()]
disease_col2 = next((c for c in df2.columns if 'disease' in c.lower()), None)

symptom_disease_map = {}
for _, row in df2.iterrows():
    disease = str(row[disease_col2]).strip()
    for col in symptom_cols:
        sym = str(row[col]).strip().lower().replace(' ', '_')
        if sym and sym != 'nan':
            if sym not in symptom_disease_map:
                symptom_disease_map[sym] = []
            if disease not in symptom_disease_map[sym]:
                symptom_disease_map[sym].append(disease)

# Also build disease → symptoms map
disease_symptoms_map = {}
for _, row in df2.iterrows():
    disease = str(row[disease_col2]).strip()
    syms = []
    for col in symptom_cols:
        sym = str(row[col]).strip().lower().replace(' ', '_')
        if sym and sym != 'nan':
            syms.append(sym)
    if disease not in disease_symptoms_map:
        disease_symptoms_map[disease] = list(set(syms))

print(f"   ✅ Mapped {len(symptom_disease_map)} unique symptoms")
print(f"   ✅ Mapped {len(disease_symptoms_map)} diseases with symptoms")

joblib.dump({
    'symptom_to_diseases': symptom_disease_map,
    'disease_to_symptoms': disease_symptoms_map
}, os.path.join(MODEL_DIR, "symptom_lookup.joblib"))

# ─────────────────────────────────────────────────────────────
# STEP 3: Drug Recommendation Model (Drug Dataset)
# ─────────────────────────────────────────────────────────────
print("\n📊 STEP 3: Training Drug Recommendation Model...")

df3 = pd.read_csv(os.path.join(DATA_DIR, "Drug Dataset.csv"))
df3.columns = df3.columns.str.strip()
print(f"   Columns: {df3.columns.tolist()}")

# Encode categorical columns
le_sex = LabelEncoder()
le_bp = LabelEncoder()
le_chol = LabelEncoder()
le_drug = LabelEncoder()

df3['Sex_enc'] = le_sex.fit_transform(df3['Sex'])
df3['BP_enc'] = le_bp.fit_transform(df3['BP'])
df3['Cholesterol_enc'] = le_chol.fit_transform(df3['Cholesterol'])
df3['Drug_enc'] = le_drug.fit_transform(df3['Drug'])

X_drug = df3[['Age', 'Sex_enc', 'BP_enc', 'Cholesterol_enc', 'Na_to_K']]
y_drug = df3['Drug_enc']

X_tr, X_te, y_tr, y_te = train_test_split(X_drug, y_drug, test_size=0.2, random_state=42)

drug_model = RandomForestClassifier(n_estimators=100, random_state=42)
drug_model.fit(X_tr, y_tr)
drug_acc = accuracy_score(y_te, drug_model.predict(X_te))
print(f"   ✅ Drug Model Accuracy: {drug_acc * 100:.2f}%")

joblib.dump(drug_model, os.path.join(MODEL_DIR, "drug_model.joblib"))
joblib.dump({
    'le_sex': le_sex,
    'le_bp': le_bp,
    'le_chol': le_chol,
    'le_drug': le_drug,
    'features': ['Age', 'Sex', 'BP', 'Cholesterol', 'Na_to_K']
}, os.path.join(MODEL_DIR, "drug_encoders.joblib"))

# ─────────────────────────────────────────────────────────────
# STEP 4: Side Effects Lookup (Side Effects Dataset)
# ─────────────────────────────────────────────────────────────
print("\n📊 STEP 4: Building Side Effects & Medicine Lookup...")

df4 = pd.read_csv(os.path.join(DATA_DIR, "Side Effects Dataset.csv"))
df4.columns = df4.columns.str.strip()

# Build condition → medicines map
condition_medicine_map = {}
medicine_side_effects_map = {}

for _, row in df4.iterrows():
    condition = str(row.get('medical_condition', '')).strip().lower()
    drug = str(row.get('drug_name', '')).strip()
    side_effects = str(row.get('side_effects', '')).strip()
    rating = row.get('rating', 'N/A')
    drug_class = str(row.get('drug_classes', '')).strip()

    if condition and condition != 'nan' and drug and drug != 'nan':
        if condition not in condition_medicine_map:
            condition_medicine_map[condition] = []
        # Store top-rated medicines (avoid duplicates)
        existing = [m['name'] for m in condition_medicine_map[condition]]
        if drug not in existing:
            condition_medicine_map[condition].append({
                'name': drug,
                'rating': rating,
                'drug_class': drug_class if drug_class != 'nan' else ''
            })

    if drug and drug != 'nan' and side_effects and side_effects != 'nan':
        # Store first 300 chars of side effects
        medicine_side_effects_map[drug.lower()] = side_effects[:300]

# Sort each condition's medicines by rating (descending)
for cond in condition_medicine_map:
    meds = condition_medicine_map[cond]
    def safe_rating(m):
        try:
            r = str(m['rating']).replace('%', '')
            return float(r)
        except:
            return 0
    condition_medicine_map[cond] = sorted(meds, key=safe_rating, reverse=True)[:5]

print(f"   ✅ Mapped medicines for {len(condition_medicine_map)} conditions")
print(f"   ✅ Side effects for {len(medicine_side_effects_map)} medicines")

joblib.dump({
    'condition_to_medicines': condition_medicine_map,
    'medicine_side_effects': medicine_side_effects_map
}, os.path.join(MODEL_DIR, "medicine_lookup.joblib"))

# ─────────────────────────────────────────────────────────────
# STEP 5: Department Mapping (Medical Transcription Dataset)
# ─────────────────────────────────────────────────────────────
print("\n📊 STEP 5: Building Department Mapping from Transcriptions...")

df5 = pd.read_csv(os.path.join(DATA_DIR, "Medical Transcription.csv"))
df5.columns = df5.columns.str.strip()

# Build specialty → department map
specialty_dept_map = {}
for _, row in df5.iterrows():
    specialty = str(row.get('medical_specialty', '')).strip()
    if specialty and specialty != 'nan':
        # Clean up specialty name
        dept = specialty.strip()
        if dept not in specialty_dept_map:
            specialty_dept_map[dept] = 0
        specialty_dept_map[dept] += 1

print(f"   ✅ Found {len(specialty_dept_map)} medical specialties")

# Build disease → department mapping using keywords
disease_dept_rules = {
    # Cardiology
    'heart': 'Cardiology', 'cardiac': 'Cardiology', 'hypertension': 'Cardiology',
    'coronary': 'Cardiology', 'arrhythmia': 'Cardiology', 'chest pain': 'Cardiology',
    # Neurology
    'migraine': 'Neurology', 'epilepsy': 'Neurology', 'stroke': 'Neurology',
    'parkinson': 'Neurology', 'alzheimer': 'Neurology', 'seizure': 'Neurology',
    'vertigo': 'Neurology', 'paralysis': 'Neurology',
    # Pulmonology
    'pneumonia': 'Pulmonology', 'asthma': 'Pulmonology', 'bronchitis': 'Pulmonology',
    'tuberculosis': 'Pulmonology', 'copd': 'Pulmonology', 'lung': 'Pulmonology',
    # Gastroenterology
    'gastro': 'Gastroenterology', 'liver': 'Gastroenterology', 'hepatitis': 'Gastroenterology',
    'ulcer': 'Gastroenterology', 'jaundice': 'Gastroenterology', 'diarrhea': 'Gastroenterology',
    'constipation': 'Gastroenterology', 'ibs': 'Gastroenterology',
    # Endocrinology
    'diabetes': 'Endocrinology', 'thyroid': 'Endocrinology', 'hyperthyroid': 'Endocrinology',
    'hypothyroid': 'Endocrinology', 'obesity': 'Endocrinology',
    # Dermatology
    'acne': 'Dermatology', 'eczema': 'Dermatology', 'psoriasis': 'Dermatology',
    'fungal': 'Dermatology', 'skin': 'Dermatology', 'rash': 'Dermatology',
    # Orthopedics
    'arthritis': 'Orthopedics', 'fracture': 'Orthopedics', 'bone': 'Orthopedics',
    'joint': 'Orthopedics', 'back pain': 'Orthopedics', 'osteoporosis': 'Orthopedics',
    # Urology
    'kidney': 'Urology', 'urinary': 'Urology', 'uti': 'Urology',
    'renal': 'Urology', 'bladder': 'Urology',
    # Hematology
    'anemia': 'Hematology', 'blood': 'Hematology', 'leukemia': 'Hematology',
    'thalassemia': 'Hematology', 'dengue': 'Hematology',
    # Psychiatry
    'depression': 'Psychiatry', 'anxiety': 'Psychiatry', 'bipolar': 'Psychiatry',
    'schizophrenia': 'Psychiatry', 'insomnia': 'Psychiatry',
    # ENT
    'ear': 'ENT', 'nose': 'ENT', 'throat': 'ENT', 'tonsil': 'ENT',
    'sinusitis': 'ENT', 'hearing': 'ENT',
    # Ophthalmology
    'eye': 'Ophthalmology', 'vision': 'Ophthalmology', 'cataract': 'Ophthalmology',
    'glaucoma': 'Ophthalmology',
    # Oncology
    'cancer': 'Oncology', 'tumor': 'Oncology', 'malignant': 'Oncology',
    # Infectious Disease
    'malaria': 'Infectious Disease', 'typhoid': 'Infectious Disease',
    'covid': 'Infectious Disease', 'viral': 'Infectious Disease',
    'infection': 'Infectious Disease', 'fever': 'Infectious Disease',
    # Allergy
    'allergy': 'Allergy & Immunology', 'allergic': 'Allergy & Immunology',
}

joblib.dump({
    'disease_dept_rules': disease_dept_rules,
    'specialties': list(specialty_dept_map.keys())
}, os.path.join(MODEL_DIR, "department_mapping.joblib"))

print(f"   ✅ Department mapping rules saved")

# ─────────────────────────────────────────────────────────────
# SUMMARY
# ─────────────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("✅ ALL MODELS TRAINED SUCCESSFULLY!")
print("=" * 60)
print(f"📁 Models saved to: {MODEL_DIR}")
print(f"   • disease_model.joblib       - Disease prediction (RF)")
print(f"   • symptom_binarizer.joblib   - Symptom features metadata")
print(f"   • symptom_lookup.joblib      - Symptom ↔ Disease lookup")
print(f"   • drug_model.joblib          - Drug recommendation (RF)")
print(f"   • drug_encoders.joblib       - Drug model encoders")
print(f"   • medicine_lookup.joblib     - Condition → Medicines + Side Effects")
print(f"   • department_mapping.joblib  - Disease → Department rules")
print("=" * 60)
