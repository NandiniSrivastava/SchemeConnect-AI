# SchemeConnect-AI

An AI-powered recommendation platform that helps Indian citizens discover relevant government welfare schemes based on their eligibility profile. The system combines rule-based eligibility filtering, TF-IDF ranking, cosine similarity, and GPT-powered summaries to deliver personalized and easy-to-understand scheme recommendations.

---

# Table of Contents

- [Introduction](#introduction)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [System Architecture](#system-architecture)
- [Dataset](#dataset)
- [Modules](#modules)
- [Installation](#installation)
- [Project Structure](#project-structure)
- [API Endpoints](#api-endpoints)
- [Recommendation Workflow](#recommendation-workflow)
- [Algorithms Used](#algorithms-used)
- [Fallback Mechanism](#fallback-mechanism)
- [Future Enhancements](#future-enhancements)
- [Limitations](#limitations)
- [Screenshots](#screenshots)
- [Contributors](#contributors)
- [Project Guide](#project-guide)
- [Acknowledgement](#acknowledgement)
- [License](#license)

---

# Introduction

Thousands of Indian citizens struggle to access government welfare schemes due to scattered information, complex eligibility conditions, and lack of personalized guidance. Existing platforms often require users to manually search through large collections of schemes without proper recommendations.

SchemeConnect-AI solves this problem using artificial intelligence and machine learning techniques to recommend suitable government schemes based on user details such as:

- State/UT
- Gender
- Social Category
- Rural/Urban Area

The platform applies eligibility filtering and relevance ranking to provide accurate scheme suggestions along with simplified AI-generated summaries.

---

# Features

- AI-powered government scheme recommendations
- Rule-based eligibility filtering
- TF-IDF based relevance ranking
- Cosine similarity matching
- GPT-generated scheme summaries
- Supports central and state government schemes
- Metadata-only fallback mechanism
- Fast and lightweight recommendation engine
- User-friendly Flask web application
- AWS deployment support

---

# Tech Stack

## Backend
- Python
- Flask
- Scikit-learn
- Pandas
- NumPy

## Frontend
- HTML
- CSS
- JavaScript

## AI / NLP
- TF-IDF Vectorization
- Cosine Similarity
- OpenAI GPT API

## Deployment & Cloud
- AWS EC2
- AWS VPC

## Development Tools
- VS Code
- Jupyter Notebook
- Git & GitHub

---

# System Architecture

The project follows a three-tier architecture:

1. Frontend Layer
2. Flask Backend Server
3. AI Recommendation & Data Layer

The recommendation engine pipeline includes:

- Dataset preprocessing
- Metadata extraction
- Eligibility filtering
- TF-IDF vectorization
- Cosine similarity ranking
- GPT summary enrichment

---

# Dataset

The system uses an open-source dataset sourced from IIT Delhi via Kaggle.

## Dataset Details

- 1,524 government scheme documents
- 25 Indian states
- 3 Union Territories
- Central government welfare schemes

Each document contains:
- Scheme name
- Eligibility criteria
- Benefits
- Application process
- Official links

---

# Modules

## 1. Eligibility Filtering Module

Filters schemes using:
- State/UT
- Gender
- Category
- Rural/Urban area

Only eligible schemes proceed to ranking.

---

## 2. TF-IDF Ranking Module

Converts scheme descriptions and user input into numerical vectors using TF-IDF.

The system then:
- Computes cosine similarity
- Ranks schemes by relevance score
- Returns top matching schemes

---

## 3. GPT Summary Enrichment Module

Uses OpenAI GPT API to generate:
- Scheme overview
- Eligibility details
- Benefits offered
- Application process

The summaries are simplified for easy understanding.

---

# Installation

## Clone Repository

```bash
git clone https://github.com/NandiniSrivastava/SchemeConnect-AI.git
cd SchemeConnect-AI
```

---

## Create Virtual Environment

### Windows

```bash
python -m venv venv
venv\Scripts\activate
```

### Linux/macOS

```bash
python3 -m venv venv
source venv/bin/activate
```

---

## Install Dependencies

```bash
pip install -r requirements.txt
```

---

# Run the Application

```bash
python app.py
```

The application will run on:

```bash
http://127.0.0.1:5000/
```

---

# Project Structure

```bash
SchemeConnect-AI/
│
├── app.py
├── templates/
│   ├── index.html
│   ├── results.html
│   └── details.html
│
├── static/
│   ├── css/
│   ├── js/
│   └── images/
│
├── dataset/
│
├── models/
│   ├── scheme_model.pkl
│   └── schemes_metadata.json
│
├── build_metadata.py
├── train_model.py
├── requirements.txt
├── README.md
└── .gitignore
```

---

# API Endpoints

| Endpoint | Method | Description |
|----------|---------|-------------|
| `/api/predict` | POST | Returns recommended schemes |
| `/api/scheme-details` | POST | Returns detailed scheme information |
| `/api/new-schemes` | GET | Returns supplementary schemes |

---

# Recommendation Workflow

1. User enters profile information
2. Input normalization
3. Eligibility filtering
4. TF-IDF vectorization
5. Cosine similarity calculation
6. Relevance ranking
7. GPT summary generation
8. Final scheme recommendations displayed

---

# Algorithms Used

## TF-IDF (Term Frequency–Inverse Document Frequency)

Converts text into weighted numerical vectors.

### Formula

```text
TF-IDF(t, d, D) = TF(t, d) × IDF(t, D)
```

Used for:
- Identifying important keywords
- Representing scheme descriptions numerically

---

## Rule-Based Eligibility Filtering

Filters schemes based on:
- State
- Category
- Gender
- Area type

Ensures only eligible schemes are recommended.

---

## Cosine Similarity

Measures similarity between:
- User profile vector
- Scheme description vector

### Formula

```text
Cos(θ) = (q · s) / (||q|| ||s||)
```

Where:
- `q` = user query vector
- `s` = scheme vector

---

# Fallback Mechanism

If the trained TF-IDF model fails to load:

- The system switches to metadata-only mode
- Eligibility filtering still works
- Recommendations continue without ranking

This ensures uninterrupted functionality.

---

# Future Enhancements

- Regional language support
- Mobile application
- Real-time government scheme updates
- Deep learning embeddings
- User feedback learning system
- Voice assistant integration

---

# Limitations

- Static dataset
- English-only scheme support
- Keyword-based metadata extraction
- External API dependency for GPT summaries
- Limited eligibility factor handling

---

# Screenshots

## Homepage
<img width="945" height="522" alt="image" src="https://github.com/user-attachments/assets/6bfe05c1-ae4b-4983-b2c5-479e2de375c8" />

## Filter Selection
<img width="949" height="521" alt="image" src="https://github.com/user-attachments/assets/573f3e0a-95bd-455d-a0f9-77931852c29c" />


## Recommendation Results
<img width="949" height="524" alt="image" src="https://github.com/user-attachments/assets/ebe0713c-df6d-439f-9fa6-cd0c6873c20a" />


## Scheme Details
<img width="945" height="520" alt="image" src="https://github.com/user-attachments/assets/cf97c305-f5a3-4af4-8828-49c2889f1204" />


## AWS Deployment
<img width="773" height="384" alt="image" src="https://github.com/user-attachments/assets/5b8c37fb-02e7-4fca-8f76-60a700989049" />

---

# Contributors

- Nandini Srivastava
- Parth Pachauri
- Prachita Srivastava

---

# Project Guide

**Dr. Sandeep Pratap Singh**  
Assistant Professor  
School of Computer Science  
UPES Dehradun

---

# Acknowledgement

We sincerely thank UPES Dehradun, our faculty mentor, and all contributors who supported the development of this project. Their guidance and encouragement played a major role in the successful completion of this project.

---

# License

This project is developed for academic and educational purposes only.

---
