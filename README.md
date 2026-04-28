# AI Product Truth Detector

An AI-powered application designed to analyze product information and reviews, helping users verify claims and make informed purchasing decisions.

## 🚀 Features

- **Review Analysis:** Analyzes user reviews to extract genuine pros and cons.
- **"Why to Buy" & "Why Not to Buy":** Clearly categorized insights extracted using NLP.
- **Product Truth Scoring:** Rates the reliability of the product based on sentiment and fact-checking.
- **Interactive UI:** Beautiful, dynamic dashboard built with Next.js, Framer Motion, and Tailwind CSS.
- **Robust Backend:** High-performance API powered by FastAPI, SQLAlchemy, and Hugging Face Transformers.

## 🛠️ Technology Stack

### Frontend
- **Framework:** Next.js (React 19)
- **Styling:** Tailwind CSS v4
- **Animations:** Framer Motion
- **Data Visualization:** Recharts
- **Icons:** Lucide React

### Backend
- **Framework:** FastAPI (Python)
- **ORM / Database:** SQLAlchemy / PostgreSQL
- **AI & NLP:** PyTorch, Hugging Face Transformers
- **Web Scraping:** BeautifulSoup4, lxml

## 📂 Project Structure

- `/frontend/` - Next.js frontend application
- `/backend/` - FastAPI backend application

## ⚙️ Setup & Installation

### 1. Clone the repository
```bash
git clone https://github.com/sanvipu65/ai-product-truth-detector.git
cd ai-product-truth-detector
```

### 2. Backend Setup
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```
The API will be running on `http://localhost:8000`.

### 3. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```
The frontend will be running on `http://localhost:3000`.

## 📜 License

This project is licensed under the MIT License - see the LICENSE file for details.
