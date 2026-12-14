# MarketMind AI
### AI-Powered Business Growth and Marketing Automation Platform

MarketMind AI is a business growth and marketing automation platform designed to help businesses understand their customers, identify potential leads, organize customer groups, and prepare targeted marketing content.

The application combines machine learning, customer analytics, and rule-based automation through a web-based dashboard.

## Project Overview

Businesses often have large amounts of customer data but may find it difficult to identify promising leads, understand customer behaviour, and plan suitable marketing activities.

MarketMind AI addresses these challenges through a centralized platform that provides customer insights and marketing assistance.

## Key Features

### 1. Business Dashboard
- Displays overall customer statistics.
- Presents subscription-related metrics.
- Provides an overview of business and customer analytics.

### 2. Lead Scoring
- Evaluates customer information to estimate subscription potential.
- Categorizes leads based on their predicted potential.
- Provides recommendations to support lead engagement decisions.

### 3. Customer Segmentation
- Uses the K-Means clustering algorithm to group customers.
- Displays customer segment distribution.
- Provides insights into the characteristics of different customer groups.

### 4. Marketing Content Generator
- Generates marketing content using predefined templates and rules.
- Supports campaign content preparation.
- Helps businesses create targeted promotional drafts.

### 5. Smart Follow-Up Assistant
- Provides suggested follow-up timing and priority.
- Prepares follow-up message drafts.
- Helps organize customer engagement activities.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend development and data processing |
| Flask | Backend API |
| React | Frontend development |
| Vite | Frontend development server and build tool |
| JavaScript | Frontend functionality |
| Pandas | Data handling and analysis |
| Scikit-learn | Machine learning and customer segmentation |
| NumPy | Numerical operations |
| Matplotlib and Seaborn | Data visualization |
| Joblib / Pickle | Model persistence |

## Machine Learning

The project uses machine learning techniques to support customer analysis.

- **K-Means Clustering:** Groups customers into different segments based on customer data.
- **Lead Scoring:** Uses a trained classification model to estimate the likelihood of customer subscription.
- **Data Analysis:** Examines customer characteristics and subscription patterns.

The Marketing Content Generator and Smart Follow-Up Assistant use predefined rules and templates rather than an external generative AI service.

## Project Structure

```text
MarketMind_AI/
│
├── backend/
│   └── src/
│       ├── app.py
│       ├── app_backup.py
│       ├── explore_data.py
│       ├── segment_customers.py
│       ├── test_api.py
│       ├── train_model.py
│       └── visualize_data.py
│
├── dataset/
│   └── bank-additional-full-separated.csv
│
├── frontend/
│   ├── public/
│   ├── src/
│   ├── package.json
│   └── vite.config.js
│
├── models/
│   └── customer_segmentation_model.pkl
│
├── reports/
│   ├── plots/
│   ├── customer_segments.csv
│   ├── dataset_summary.txt
│   ├── feature_importance.csv
│   └── model_evaluation.json
│
├── .gitignore
├── README.md
└── MarketMind_AI_Final_Project_Report.docx
```

## Installation and Setup

### Prerequisites

- Python installed
- Node.js and npm installed
- Git installed

### 1. Clone the Repository

```bash
git clone https://github.com/sashank-kgvs/MarketMind-AI.git
cd MarketMind-AI
```

### 2. Set Up the Backend

Create a Python virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

Install the backend dependencies:

```bash
pip install flask flask-cors pandas numpy scikit-learn joblib matplotlib seaborn
```

Start the backend:

```bash
python backend\src\app.py
```

The backend runs locally at:

`http://127.0.0.1:5000`

### 3. Set Up the Frontend

Open another terminal and navigate to the frontend folder:

```bash
cd frontend
```

Install the frontend dependencies:

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

Open the local application in your browser:

`http://localhost:5173`

Keep both the backend and frontend terminals running while using the application.

## Dataset and Model Files

The project includes the customer dataset, customer segmentation model, and supporting analytical reports.

The large lead-scoring model file is not included in this GitHub repository because it exceeds GitHub's standard 100 MB individual file limit. It is retained in the local development project. A fresh setup must recreate or obtain this model artifact through the project's training workflow before using the lead-scoring functionality.

## Screenshots and Documentation

The complete project documentation, including application screenshots, architecture, implementation methodology, dataset information, model details, and future enhancements, is available in:

**MarketMind_AI_Final_Project_Report.docx**

The `reports/plots/` directory also contains generated analytical visualizations.

## Current Limitations

- The application is configured for local development.
- The lead-scoring model artifact is not included in the public repository because of its file size.
- Marketing content generation uses predefined templates and rules.
- Follow-up suggestions are recommendations; messages are not automatically delivered to customers.
- Production deployment and external service integrations can be added in future versions.

## Future Enhancements

- Deploy the application to a cloud platform.
- Integrate external marketing and customer-management services.
- Introduce advanced AI-based marketing content generation.
- Enable automated customer communication through supported integrations.
- Improve analytics and reporting capabilities.

## Project Information

**Project Name:** MarketMind AI  
**Project Type:** Business Growth and Marketing Automation Platform  
**Repository:** https://github.com/sashank-kgvs/MarketMind-AI

---

Developed as a hackathon project.