# Telco Customer Churn Analysis

Finding out **where and why customers leave** a telecom provider, and turning that into targets for two marketing campaigns.
A personal data analytics portfolio project, completed during my Data Analyst training: from raw SQL data to cleaned features, statistical analysis and business recommendations.

## Business problem
Teleconfia, a (fictional) telecom provider entering the US market, offered new customers in Florida a cheap one-year phone plan. Many customers churned (left). Management planned two campaigns against churn:
1. **Poster campaign** in the 4 urban areas with the highest churn rate
2. **Personal phone calls** with special offers to individual customers who are likely to churn

## Data
`data/telco_churn.db` is a SQLite database with two tables:
- `churn_data`: 3,333 customers, with account length, plans (international, voicemail), call minutes, calls and charges by day/evening/night, customer service calls, and churn
- `cities`: area codes mapped to 12 Florida urban areas

The overall churn rate is **14.5%**.

## Approach
1. **Data loading:** SQL queries with SQLAlchemy, joining customers to cities
2. **Cleaning:** fixing data types, replacing impossible values (negative service calls) with NaN, handling missing values and outliers, dropping redundant columns
3. **Exploration:** churn rates by category (crosstabs), boxplots, pair plots and a correlation heatmap
4. **Modelling:** logistic regression (statsmodels) of churn on daytime call minutes, to find a decision threshold
5. **Visualisation and recommendations** for management

## Key findings
| Question | Finding |
|---|---|
| Urban areas with the highest churn | **Jacksonville (29.8%), Orlando1 (23.7%), Cape Coral (21.8%), Orlando2 (19.1%)**, against a 14.5% average |
| Categorical indicator | **International plan**: 42.4% churn vs. 11.5% without it, so **186** current customers to contact |
| Integer indicator | **Customer service calls**: churn jumps from about 10–13% to **46% at 4+ calls**, so **129** current customers to contact |
| Float indicator (logistic regression) | **Total day minutes**: churn probability reaches 50% at **351 min** and 40% at **315 min** |

**Recommendations**
- Run the poster campaign in Jacksonville, Orlando1, Cape Coral and Orlando2.
- Call customers on the international plan, and customers who have called customer service 4 or more times, before they leave. Prioritise customers who show several risk signals at once.
- Treat customers above about 315 daytime minutes as high risk.

## Tech stack
Python 3.8 · SQL (SQLite, SQLAlchemy) · pandas · NumPy · Matplotlib · seaborn · statsmodels · Jupyter

## How to run
```bash
pip install -r requirements.txt
jupyter notebook telco_churn_analysis.ipynb   # or: python telco_churn_analysis.py
```
The notebook's explanations and comments are in German.

## Data source
The dataset describes a fictional telecom provider (Teleconfia) and is used for analysis practice only.
