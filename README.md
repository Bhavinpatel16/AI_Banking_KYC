# AI Banking KYC Verification System

An AI-powered customer onboarding platform that automates the **Know Your
Customer (KYC)** process for banks. Built with Streamlit, TensorFlow,
OpenCV, and EasyOCR, it lets bank staff register customers, upload identity
documents, capture a live selfie, extract information via OCR, verify
identity using AI-based face verification, and generate professional PDF
verification reports.

>**Disclaimer:** This is a portfolio/demo project. It does **not**
> connect to UIDAI, Aadhaar, PAN, or any real government verification
> service. All data is stored locally in SQLite for demonstration purposes.

---

## Features

-  Secure admin login with session management
-  Dashboard with live KYC stats and charts (daily/monthly trends, approval rate)
-  Customer registration with auto-generated Customer IDs
-  Document upload (Aadhaar / PAN / Passport / Driving License) with preview
-  OCR-based information extraction (EasyOCR + OpenCV preprocessing)
-  Live selfie capture via webcam
-  AI face verification (TensorFlow-based facial embeddings via DeepFace) with similarity scoring
-  Full customer management (search, view, edit, delete)
-  Verification history search
-  Downloadable PDF verification reports (ReportLab)

---

## 🛠️ Tech Stack

| Layer         | Technology                          |
|---------------|--------------------------------------|
| Frontend      | Streamlit                            |
| Backend       | Python                               |
| Database      | SQLite                               |
| AI / CV       | TensorFlow, DeepFace, OpenCV, EasyOCR|
| Reports       | ReportLab                            |

---

## 📂 Project Structure

```
AI_Banking_KYC/
│── app.py                     # Entry point: login + navigation
│── database/
│   ├── kyc.db                 # SQLite DB (auto-created on first run)
│   └── database.py            # All DB schema + CRUD operations
│── pages/
│   ├── 1_Dashboard.py
│   ├── 2_Registration.py
│   ├── 3_Upload_Document.py
│   ├── 4_Face_Verification.py
│   ├── 5_Customer_Management.py
│   ├── 6_Verification_History.py
│   ├── 7_Reports.py
│   └── 8_Settings.py
│── uploads/
│   ├── documents/              # Uploaded ID document images
│   └── selfies/                # Captured live selfies
│── reports/                    # Generated PDF reports
│── utils/
│   ├── ocr.py                  # OCR extraction logic
│   ├── face_match.py           # AI face verification logic
│   └── pdf_report.py           # PDF report generation
│── requirements.txt
└── README.md
```

---

##  Getting Started

### 1. Clone the repository
```bash
git clone https://github.com/<your-username>/AI_Banking_KYC.git
cd AI_Banking_KYC
```

### 2. Create a virtual environment (recommended)
```bash
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

> **Note:** `easyocr` and `deepface`/`tensorflow` will download model
> weights the first time they run — this requires an internet connection
> and may take a few minutes.

### 4. Run the app
```bash
streamlit run app.py
```

### 5. Log in
- **Username:** `admin`
- **Password:** `admin123`

---

##  Application Workflow

1. Admin logs into the system
2. Register a new customer → Customer ID auto-generated
3. Upload identity document (front/back)
4. OCR automatically extracts Name, DOB, Document Number, Address
5. Capture the customer's live selfie via webcam
6. AI compares the selfie with the ID photo and generates a similarity score
7. View the verification result (VERIFIED / REJECTED)
8. Generate and download a PDF verification report

---

##  Screenshots

*(Add screenshots of your Dashboard, Registration, and Face Verification
pages here once you've run the app locally — this makes your GitHub repo
and resume link much more compelling!)*

---

##  Skills Demonstrated

Python · Streamlit · TensorFlow · OpenCV · Deep Learning · Computer Vision ·
OCR · Face Verification · SQLite · Dashboard Development · Image Processing ·
PDF Report Generation · Business Process Automation

---

## 📄 License

This project is open-source and available for portfolio/educational use.
