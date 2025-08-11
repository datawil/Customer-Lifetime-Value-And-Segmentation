Full-Stack Data Project: Customer Lifetime Value (LTV) & RFM Segmentation

			Executive Summary

This project demonstrates an end-to-end data solution for a mock e-commerce business, moving from raw sales data to a deployed, interactive web application. The system ingests transactional data, transforms it using a modern data stack (Mage, dbt, PostgreSQL), trains machine learning models to predict Customer Lifetime Value (LTV) and segment customers using RFM analysis, and serves these insights through an interactive Streamlit dashboard.

The core business objective is to empower marketing and sales teams with actionable data to personalize campaigns, optimize customer retention strategies, and maximize profitability by identifying high-value customer segments.

Live Application Link: [Link to your deployed Streamlit app will go here]

			The Business Problem & Opportunity

In any e-commerce business, not all customers are created equal. Marketing resources are finite, and applying a one-size-fits-all strategy is inefficient. Key business questions that this project addresses are:

Who are our most valuable customers?

Which customers are at risk of churning?

How can we segment customers to tailor marketing campaigns effectively?

What is the expected future value (LTV) of a newly acquired customer?

By answering these questions, a business can move from reactive to proactive decision-making, focusing retention efforts on high-LTV customers and running targeted re-engagement campaigns for those at risk.

			Technical Solution & Architecture

This project implements a modern, local-first data stack that mirrors enterprise-level architectures. The data flows through several distinct stages, orchestrated by Mage.ai.

			Architecture Diagram:

+----------------+      +----------------+      +--------------------+      +----------------------+      +--------------------+
|   Raw Data     |----->|      Mage      |----->|    PostgreSQL      |----->|         Mage         |----->|    PostgreSQL      |
| (CSV Files)    |      |  (Load Block)  |      |  (Raw Schemas)     |      |  (dbt Transform)     |      | (Analytics Schema) |
+----------------+      +----------------+      +--------------------+      +----------------------+      +--------------------+
       ^                                                                                                           |
       |                                                                                                           |
       |                                                                                                           v
+--------------------+                                                                                +--------------------+
| Interactive App    |<---------------------------------------------------------------------------------|       Mage         |
|   (Streamlit)      |                                                                                | (Train/Predict ML) |
+--------------------+                                                                                +--------------------+

			Data Flow Explained:

1- Data Ingestion: A Mage.ai pipeline begins by loading raw transactional data from CSV files into a raw_data schema in a PostgreSQL database.

2- Data Transformation: Mage then triggers a dbt (data build tool) run. dbt executes a series of SQL models that clean, aggregate, and transform the raw data into a final analytical table, calculating Recency, Frequency, and Monetary (RFM) metrics for each customer. This clean data is stored in a analytics schema in PostgreSQL.

3- Machine Learning: The Mage pipeline continues with a Python script that:

Reads the clean RFM data from PostgreSQL.

Uses Scikit-learn's KMeans to cluster customers into meaningful segments (e.g., "Champions," "At-Risk," "Loyal").

Trains a XGBoost regression model to predict a 6-month Customer Lifetime Value (LTV).

Saves the trained models and the final customer table (with segment and LTV predictions) back to PostgreSQL.

4- Deployment & Visualization: An interactive Streamlit web application reads the final, enriched data from PostgreSQL. It provides business users with a dashboard to visualize customer segments, view LTV distributions, and look up individual customer profiles.

5- Containerization: The entire Streamlit application is containerized using Docker, ensuring its portability and reproducibility.

			Key Skills & Technologies Showcased

Data Orchestration: Mage.ai

Data Warehousing: PostgreSQL

Data Transformation: dbt (data build tool), SQL

Core Language & Libraries: Python, Pandas, Scikit-learn, XGBoost

Machine Learning: Regression (LTV Prediction), Clustering (RFM Segmentation), Feature Engineering

Application Deployment: Streamlit

Containerization: Docker

Version Control: Git / GitHub

Local Setup & Usage

To run this project on your local machine, follow these steps.

Prerequisites:Docker and Docker Compose
Python 3.9+
Git

1. Clone the Repository:

git clone https://github.com/[YourUsername]/ltv-prediction-project.git
cd ltv-prediction-project

2. Download the Data:

Download the "Online Retail II" dataset from the UCI Machine Learning Repository: https://archive.ics.uci.edu/ml/datasets/Online+Retail+II. Unzip the file and place the online_retail_II.csv file inside the data/ directory.

3. Start Services (PostgreSQL & Mage):

Use Docker Compose to launch the PostgreSQL database and Mage.ai services in the background.

docker-compose up -d

4. Run the Mage Pipeline:

Navigate to http://localhost:6789 in your browser.

You will see the ltv_pipeline.

Click "Run@once" to execute the entire data pipeline. This will load, transform, and model the data.

5. Launch the Streamlit Dashboard:

Once the pipeline has successfully completed, open a new terminal window and run the Streamlit application.

streamlit run app/app.py


Navigate to http://localhost:8501 to view and interact with the dashboard.

			Project Structure

ltv-prediction-project/
│
├── app/
│   ├── app.py                # The main Streamlit application script
│   └── Dockerfile              # Dockerfile for the Streamlit app
│
├── data/
│   └── online_retail_II.csv    # (To be added by user) Raw dataset
│
├── mage_pipelines/
│   └── ltv_pipeline/
│       ├── __init__.py
│       ├── data_loaders/
│       │   └── load_raw_data.py  # Mage block to load data to Postgres
│       ├── transformers/
│       │   └── run_dbt_models.py # Mage block to run dbt transformations
│       ├── custom/
│       │   └── train_predict.py  # Mage block for ML training and prediction
│       └── metadata.yaml         # Mage pipeline definition
│
├── dbt_project/
│   ├── models/
│   │   ├── staging/
│   │   │   └── stg_online_retail.sql # Staging model for basic cleaning
│   │   └── marts/
│   │       └── customers.sql       # Final customer model with RFM calcs
│   ├── dbt_project.yml         # dbt project configuration
│   └── profiles.yml            # dbt connection profiles
│
├── .gitignore
├── docker-compose.yml        # Defines and runs multi-container Docker apps (Postgres, Mage)
├── README.md                 # This file
└── requirements.txt          # Python package dependencies
