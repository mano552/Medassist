# MedAssist Setup Guide

## 1. Clone Repository

```bash
git clone https://github.com/mano552/Medassist.git
cd Medassist
```

---

# Backend Setup

## Install Requirements

```bash
cd backend
pip install -r requirements.txt
```

---

## Initialize Database

```bash
python scripts/init_db.py
```

---

## Seed Sample Data (Optional)

```bash
python scripts/seed_data.py
```

---

## Train AI Models

```bash
python scripts/train_model.py
```

Optional NLP training:

```bash
python scripts/train_nlp_models.py
```

---

## Start Backend

```bash
.\start.bat
```

Backend will run on:

```txt
http://127.0.0.1:8000
```

---

# Frontend Setup

Open new terminal:

```bash
cd frontend
```

Install packages:

```bash
npm install
```

Run frontend:

```bash
npm run dev
```

Frontend will run on:

```txt
http://localhost:5173
```
