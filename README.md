# 💊 Medication Adherence System
An AI-powered full-stack application that helps users manage their medications by extracting prescription details from uploaded prescriptions and sending timely reminders via email.

## 🚀 Overview

The **Medication Adherence System** is designed to improve patient compliance by:

* 📄 Extracting medicine details from prescriptions using OCR + AI
* ⏰ Scheduling automated reminders
* 📧 Sending email alerts at the correct time
* 🔐 Providing secure authentication for each user

## ✨ Features

### 🔐 Authentication
* User Registration & Login
* JWT-based secure authentication
* Password hashing with bcrypt

### 📄 Prescription Processing
* Upload prescription images/files
* OCR extraction of text
* AI/NLP pipeline to detect medicines

### 💊 Medicine Intelligence
* Extract:
  * Brand name
  * Generic name
  * Frequency (e.g., TDS)
  * Schedule (timings)

### ⏰ Reminder System
* Automatic scheduling using APScheduler
* Runs background jobs every minute
* Tracks medication duration

### 📧 Notifications
* Email reminders at scheduled time
* Gmail SMTP integration

### 📊 User Dashboard
* View personal reminders
* Upload prescriptions
* Track medications
---
## 🤖 NLP & Machine Learning Pipeline
The system uses a hybrid **OCR + NLP pipeline** to extract structured medical information from unstructured prescription text.
---

### 🔍 1. OCR (Text Extraction)
* Extracts raw text from prescription images
* Handles noisy, handwritten-like inputs
* Output is normalized into lowercase text for processing
---

### 🧹 2. Text Preprocessing
Techniques used:
* Lowercasing
* Noise removal (special characters, symbols)
* Tokenization (splitting text into words)
* Rule-based normalization (e.g., "tab", "cap", "syp")

Example:
```text
"Tab. Dolo 650 TDS" → ["tab", "dolo", "650", "tds"]
```
### 🧠 3. Named Entity Recognition (NER)
A hybrid approach is used:

#### ✅ Rule-Based Matching
* Matches tokens against a curated **Indian Drug Database**
* Handles brand names like:
  * dolo
  * pantocid
  * grilinctus

#### ✅ Dictionary-Based Lookup
* Uses pre-built dataset (`indian_drug_map.json`)
* Maps:
  * Brand → Generic name
  * Brand → RxNorm ID
---

### 🔗 4. External Knowledge Integration
* **RxNorm API**
  * Standardizes drug names
  * Provides medical identifiers

* **OpenFDA API**
  * Enriches drug metadata (optional)
---

### 📊 5. Dosage & Frequency Extraction
Uses rule-based NLP parsing:
| Pattern | Meaning     |
| ------- | ----------- |
| TDS     | 3 times/day |
| BD      | 2 times/day |
| OD      | once/day    |
---

### ⏰ 6. Schedule Generation
Converts frequency into real-world time slots:

* TDS → `[09:00, 15:00, 21:00]`
* BD → `[09:00, 21:00]`
* OD → `[09:00]`
---

### 📈 7. Confidence Scoring
Each extracted medicine includes a confidence score based on:
* Exact match (100%)
* Partial match (lower confidence)
* Unknown tokens (ignored)
---

### 🔁 8. Pipeline Flow
```text
Prescription Image
        ↓
OCR Extraction
        ↓
Text Cleaning
        ↓
Tokenization
        ↓
Drug Matching (NER)
        ↓
Frequency Parsing
        ↓
Schedule Generation
        ↓
Structured Output (JSON)
```

### 📦 Example Output
```json
[
  {
    "brand": "dolo",
    "generic": "acetaminophen",
    "frequency": "3 times a day",
    "schedule": ["09:00", "15:00", "21:00"],
    "confidence": 100.0
  }
]
```

### ⚙️ Design Approach
This system uses a **hybrid NLP architecture**:
* Rule-based NLP (high precision)
* Dictionary-based entity recognition
* External API enrichment

👉 Chosen over deep learning due to:
* Limited labeled prescription data
* Need for deterministic outputs
* Faster inference in production
---

### 🚀 Future ML Improvements
* Transformer-based NER (BERT, BioBERT)
* Handwritten OCR enhancement
* Context-aware dosage extraction
* Sequence labeling models (BiLSTM-CRF)
---


## 🏗️ Tech Stack
### 🔹 Backend
* **FastAPI** – API framework
* **MongoDB** – Database
* **Pymongo** – DB connector
* **Passlib (bcrypt)** – Password hashing
* **Python-JOSE (JWT)** – Authentication
* **APScheduler** – Background jobs
* **Pyttsx3** – Voice alerts (local only)
* **OCR + NLP Pipeline**

  * Custom processing logic
  * Drug mapping datasets
---

### 🔹 Frontend
* **Next.js (App Router)**
* **React**
* **JavaScript / TypeScript**
* **Tailwind CSS**
---

### 🔹 External Services
* **MongoDB Atlas** – Cloud database
* **Render** – Backend hosting
* **Vercel** – Frontend hosting
* **Gmail SMTP** – Email service
---

## 📂 Project Structure

```
medication-adhere-system/
│
├── app/                        # FastAPI backend
│   ├── routes/                # API routes
│   ├── services/              # Business logic
│   ├── models/                # Data models
│   ├── utils/                 # Helper functions
│   ├── db/                    # Database connection
│   └── main.py                # Entry point
│
├── medication-frontend/       # Next.js frontend
│
├── requirements.txt
└── README.md
```

## ⚙️ Installation & Setup
### 🔹 1. Clone Repository
```bash
git clone https://github.com/your-username/medication-adhere-system.git
cd medication-adhere-system
```

### 🔹 2. Backend Setup
```bash
python -m venv .venv
.venv\Scripts\activate   # Windows

pip install -r requirements.txt
```

### 🔹 3. Environment Variables
Create a `.env` file:
```
SECRET_KEY=SUPER_SECRET_KEY
MONGO_URL=your_mongodb_url
EMAIL_SENDER=your_email@gmail.com
EMAIL_PASSWORD=your_app_password
---

### 🔹 4. Run Backend
```bash
uvicorn app.main:app --reload
```

👉 API Docs:
http://127.0.0.1:8000/docs
---

### 🔹 5. Frontend Setup
```bash
cd medication-frontend
npm install
npm run dev
```

👉 Frontend:
http://localhost:3000
---

## 🔐 Authentication Usage
After login, you receive a JWT token:
```
Authorization: Bearer <access_token>
```

Use this token for protected routes like:
* Upload prescription
* Get reminders
---

## 📡 API Endpoints
### Auth
* `POST /auth/register`
* `POST /auth/login`

### Prescription
* `POST /upload-prescription`
* 
### Reminders
* `GET /reminders`
---

## 🔄 Workflow
1. User registers
2. User logs in
3. Uploads prescription
4. System extracts medicines
5. Reminder schedules are created
6. Email reminders are sent automatically
---

## ⏰ Reminder System
* Background scheduler runs every minute
* Matches current time with schedule
* Sends:

  * 📧 Email reminders
  * 🔊 Voice alerts (local only)
---

## ⚠️ Important Notes
* Voice alerts work only locally (not on servers)
* Use Gmail **App Password**, not your real password
* MongoDB Atlas is recommended for deployment
---

## 🌐 Deployment
### Backend
* Platform: Render
* Start command:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 10000
```

### Frontend
* Platform: Vercel
* Environment variable:

```
NEXT_PUBLIC_API_URL=https://your-backend-url
```

## 📊 Sample Output
```json
[
  {
    "brand": "dolo",
    "frequency": "3 times a day",
    "schedule": ["09:00", "15:00", "21:00"]
  }
]
```
## 👨‍💻 Author
**Pardhu**
---

## 🚀 Future Enhancements

* Push notifications (instead of voice)
* Mobile app integration
* Doctor dashboard
* Improved OCR accuracy
* Multi-language support
---

## 📜 License
This project is for educational and research purposes.
