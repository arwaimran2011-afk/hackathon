# 🍔 Food Delivery Performance Analysis

## 1. Project Overview

This project analyzes a food-delivery dataset containing delivery records and information about delivery time, distance, traffic, weather, delivery-person details, vehicle condition, and other factors.

The main goal is to use **Python and Pandas** to discover factors that affect delivery performance and turn the findings into useful business decisions.

The project does **not** use Machine Learning. The primary analysis is performed using Python and Pandas.

---

## 2. Project Objectives

The project aims to:

* Load and understand the food-delivery dataset.
* Clean missing, duplicate, invalid, and incorrectly typed data.
* Calculate important delivery statistics.
* Analyze the impact of traffic on delivery time.
* Analyze the relationship between delivery distance and delivery time.
* Analyze the combined effect of weather and traffic.
* Create meaningful data visualizations.
* Identify business insights.
* Use Groq AI to explain the calculated findings.
* Provide an interactive Streamlit dashboard.

---

## 3. Dataset

The dataset contains approximately **38,964 delivery records and 22 columns**.

Important information includes:

* Delivery-person age
* Delivery-person rating
* Restaurant location
* Delivery location
* Order time
* Weather condition
* Road traffic density
* Vehicle condition
* Multiple deliveries
* City
* Delivery distance
* Delivery time

The CSV file used in this project is:

```text
delivery_data.csv
```

---

## 4. Technologies Used

The project uses the following technologies:

* **Python**
* **Pandas** — data loading, cleaning, and analysis
* **Matplotlib** — data visualization
* **Streamlit** — interactive dashboard
* **Groq API** — AI-powered explanation
* **JSON** — transferring calculated results to the AI model

---

## 5. Project Structure

```text
food_delivery_project/
│
├── app.py
├── delivery_data.csv
├── requirements.txt
└── README.md
```

---

# 6. Data Loading and Understanding

The CSV dataset is loaded using Pandas.

The project checks:

* Number of rows
* Number of columns
* Column names
* Data types
* Missing values
* Duplicate records

Example:

```python
df = pd.read_csv("delivery_data.csv")

print(df.shape)
print(df.columns)
print(df.dtypes)
print(df.isnull().sum())
print(df.duplicated().sum())
```

---

# 7. Data Cleaning

Several data-cleaning steps are performed before analysis.

## 7.1 Column Names

Extra spaces are removed from column names:

```python
df.columns = df.columns.str.strip()
```

This helps prevent errors caused by spaces in column names.

---

## 7.2 Numeric Columns

Columns containing numerical information are converted to numeric data types.

Invalid values are converted to missing values using:

```python
pd.to_numeric(
    df[column],
    errors="coerce"
)
```

This prevents text or invalid values from causing calculation errors.

---

## 7.3 Missing Values

Missing values in important analysis columns are handled before calculating statistics.

For example, records without delivery time or delivery distance are removed because these values are necessary for the main analysis.

```python
df = df.dropna(
    subset=[
        time_column,
        distance_column
    ]
)
```

---

## 7.4 Duplicate Records

Duplicate records are investigated using:

```python
df.duplicated().sum()
```

If duplicate records are confirmed to be exact duplicate delivery records, they can be removed using:

```python
df = df.drop_duplicates()
```

The purpose is to prevent the same delivery from being counted more than once.

---

## 7.5 Cleaning Decisions

The cleaning process focuses on preserving valid delivery records while removing or correcting values that could produce incorrect analysis.

The main decisions were:

1. Remove extra spaces from column names.
2. Convert numerical columns to numeric types.
3. Convert invalid numerical values to missing values.
4. Remove records missing essential delivery-time or distance information.
5. Investigate duplicate records before removing them.
6. Avoid inventing values to replace missing data.

---

# 8. Basic Analysis

The following statistics are calculated:

* Total deliveries
* Average delivery time
* Minimum delivery time
* Maximum delivery time
* Average delivery distance
* Average delivery-person rating
* Average delivery-person age

These statistics provide an overall understanding of delivery performance.

---

# 9. Competition Questions

## Q1 — Traffic Impact

### Question

**Which road traffic condition has the highest average delivery time?**

The analysis groups deliveries by traffic density and calculates the average delivery time for each condition.

```python
traffic_avg = (
    df.groupby(traffic_column)[time_column]
    .mean()
    .sort_values(ascending=False)
)

worst_traffic = traffic_avg.index[0]
worst_traffic_time = traffic_avg.iloc[0]
```

The traffic condition at the top of the sorted results is the condition with the highest average delivery time.

### Business Meaning

The company can use this information to prepare additional delivery resources and improve route planning during high-delay traffic conditions.

---

# Q10. Q2 — Distance Impact

### Question

**How does delivery distance affect delivery time?**

The relationship is measured using correlation:

```python
correlation = df[
    distance_column
].corr(
    df[time_column]
)
```

A positive correlation indicates that delivery time generally increases as delivery distance increases.

The analysis also groups deliveries into distance ranges to make the relationship easier to understand.

### Business Meaning

Longer delivery routes can require more time. The company can improve performance by optimizing delivery zones, assigning nearby delivery personnel, and improving route planning.

---

# 11. Q3 — Combined Conditions

### Question

**Which combination of weather condition and traffic density has the highest average delivery time?**

The project groups the data by both weather and traffic:

```python
combined_analysis = (
    df.groupby(
        [
            weather_column,
            traffic_column
        ]
    )[time_column]
    .mean()
    .sort_values(ascending=False)
)
```

The combination with the highest average delivery time is identified programmatically.

### Business Meaning

The worst weather and traffic combination can be used to identify situations where the company is most likely to experience delivery delays.

The company can prepare additional delivery capacity and improve customer communication during these conditions.

---

# 12. Data Visualizations

Two required visualizations are included.

## Chart 1 — Average Delivery Time by Traffic Density

A bar chart compares average delivery time across different traffic conditions.

```text
Average Delivery Time by Traffic Density
```

This chart makes it easy to identify which traffic condition creates the longest delivery times.

---

## Chart 2 — Delivery Distance vs Delivery Time

A scatter plot shows the relationship between delivery distance and delivery time.

```text
Delivery Distance vs Delivery Time
```

Each point represents a delivery record.

The chart helps visually determine whether longer delivery distances are associated with longer delivery times.

---

# 13. Business Insights

The project identifies at least three important business insights.

### Insight 1 — Traffic Management

If a traffic condition has a high average delivery time, the company should consider allocating more delivery personnel and improving route planning during that condition.

### Insight 2 — Distance Management

If delivery distance has a positive relationship with delivery time, the company should optimize delivery zones and assign delivery personnel based on location.

### Insight 3 — Weather and Traffic Preparation

The worst combination of weather and traffic represents a high-risk situation for delivery delays.

The company can prepare additional delivery capacity and provide customers with more accurate delivery-time expectations during these conditions.

---

# 14. AI-Powered Explanation

The project uses the **Groq API** to generate a business explanation of the analysis.

Python and Pandas perform the actual calculations first.

The calculated results are stored in a dictionary:

```python
ai_results = {
    "total_deliveries": ...,
    "average_delivery_time": ...,
    "average_distance": ...,
    "highest_traffic_condition": ...,
    "distance_time_correlation": ...,
    "worst_weather_condition": ...,
    "worst_traffic_condition": ...
}
```

These results are then sent to a Groq language model.

The AI is instructed:

* Not to calculate new statistics.
* Not to invent numbers.
* Not to change the calculated values.
* Only to explain the findings.
* Provide practical business recommendations.

This ensures that **Python/Pandas remains responsible for the primary analysis**, while AI is used only for interpretation and explanation.

---

# 15. Streamlit Dashboard

An interactive Streamlit dashboard was created to present the analysis.

The dashboard includes:

* Total deliveries
* Average delivery time
* Minimum delivery time
* Maximum delivery time
* Average distance
* Average rating
* Average age
* Traffic analysis
* Traffic visualization
* Distance vs delivery-time visualization
* Weather and traffic analysis
* Business insights
* Groq AI explanation
* Dataset preview
* Traffic filters
* Weather filters

---

# 16. How to Run the Project

## Step 1 — Install Python

Make sure Python is installed on your computer.

## Step 2 — Install Requirements

Open the project folder in a terminal and run:

```bash
pip install -r requirements.txt
```

## Step 3 — Check Project Files

Make sure the folder contains:

```text
app.py
delivery_data.csv
requirements.txt
README.md
```

## Step 4 — Run Streamlit

Run:

```bash
streamlit run app.py
```

The Streamlit dashboard will open in a web browser.

---

# 17. Groq API Key

The Groq API key should **not be hard-coded** into the source code.

The application can request the API key securely using a password input.

For example:

```python
api_key = st.text_input(
    "Enter your Groq API Key",
    type="password"
)
```

Never upload or publish a real API key in GitHub or in the submitted source code.

---

# 18. Requirements

The main Python libraries required are:

```text
pandas
matplotlib
streamlit
groq
```

They are included in:

```text
requirements.txt
```

---

# 19. Final Results

The project provides answers to the three required competition questions:

### Q1 — Traffic Impact

Identifies the traffic condition with the highest average delivery time.

### Q2 — Distance Impact

Measures and visualizes the relationship between delivery distance and delivery time.

### Q3 — Combined Conditions

Identifies the weather and traffic combination with the highest average delivery time.

All three answers are calculated programmatically using Python and Pandas rather than being hard-coded.

---

# 20. Conclusion

This project demonstrates how food-delivery data can be transformed into useful business decisions.

The analysis focuses on three major factors:

* Traffic
* Delivery distance
* Weather combined with traffic

The visualizations make the patterns easier to understand, while the Streamlit dashboard provides an interactive way to explore the results.

The Groq AI integration converts the calculated results into a simple business explanation and provides practical recommendations.

Overall, the project follows the workflow:

```text
Load
  ↓
Clean
  ↓
Analyze
  ↓
Visualize
  ↓
Interpret
  ↓
AI Explanation
  ↓
Business Decisions
```

**Challenge Goal: Turn Data into Decisions.**
