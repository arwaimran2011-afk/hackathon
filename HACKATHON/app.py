
# ============================================================
# FOOD DELIVERY PERFORMANCE DASHBOARD
# Streamlit + Pandas + Matplotlib + Groq
# ============================================================

import os
import json

import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st
from groq import Groq


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Food Delivery Performance Dashboard",
    page_icon="🍔",
    layout="wide"
)


# ============================================================
# TITLE
# ============================================================

st.title("🍔 Food Delivery Performance Dashboard")

st.write(
    "Analyze food delivery performance using "
    "traffic, distance, weather, and delivery-person data."
)


# ============================================================
# FIND AND LOAD CSV
# ============================================================

@st.cache_data
def load_data():

    # Get the folder containing app.py
    app_folder = os.path.dirname(
        os.path.abspath(__file__)
    )

    # Find every CSV file in this folder
    csv_files = [
        file
        for file in os.listdir(app_folder)
        if file.lower().endswith(".csv")
    ]

    # --------------------------------------------------------
    # No CSV found
    # --------------------------------------------------------

    if len(csv_files) == 0:

        st.error("❌ No CSV file was found.")

        st.write("Streamlit is searching in:")
        st.code(app_folder)

        st.write("Files currently found in this folder:")
        st.write(os.listdir(app_folder))

        st.stop()


    # --------------------------------------------------------
    # Select CSV if multiple files exist
    # --------------------------------------------------------

    if len(csv_files) == 1:

        selected_file = csv_files[0]

    else:

        st.sidebar.warning(
            "Multiple CSV files were found."
        )

        selected_file = st.sidebar.selectbox(
            "Select your dataset:",
            csv_files
        )


    # --------------------------------------------------------
    # Create full CSV path
    # --------------------------------------------------------

    csv_path = os.path.join(
        app_folder,
        selected_file
    )


    # --------------------------------------------------------
    # Read CSV
    # --------------------------------------------------------

    try:

        df = pd.read_csv(csv_path)

    except Exception as e:

        st.error(
            f"❌ Could not read the CSV file.\n\n{e}"
        )

        st.stop()


    # --------------------------------------------------------
    # Clean column names
    # --------------------------------------------------------

    df.columns = (
        df.columns
        .astype(str)
        .str.strip()
    )


    st.sidebar.success(
        f"Dataset loaded: {selected_file}"
    )


    return df


df = load_data()


# ============================================================
# DATASET INFORMATION
# ============================================================

st.sidebar.markdown("---")

st.sidebar.write(
    f"**Rows:** {len(df):,}"
)

st.sidebar.write(
    f"**Columns:** {len(df.columns)}"
)


# ============================================================
# FIND COLUMN FUNCTION
# ============================================================

def find_column(possible_names):

    """
    Finds a column using several possible names.
    """

    # First try exact matches
    for name in possible_names:

        for column in df.columns:

            if str(column).lower().strip() == name.lower():

                return column


    # Then try partial matches
    for name in possible_names:

        for column in df.columns:

            if name.lower() in str(column).lower():

                return column


    return None


# ============================================================
# FIND IMPORTANT COLUMNS
# ============================================================

time_column = find_column([
    "Time_taken(min)",
    "Time_taken",
    "Delivery Time",
    "Delivery_Time",
    "Time"
])


distance_column = find_column([
    "Delivery_distance",
    "Delivery Distance",
    "Distance",
    "distance"
])


traffic_column = find_column([
    "Road_traffic_density",
    "Traffic Density",
    "Traffic_Density",
    "Traffic"
])


weather_column = find_column([
    "Weatherconditions",
    "Weather_conditions",
    "Weather Condition",
    "Weather"
])


rating_column = find_column([
    "Delivery_person_Ratings",
    "Delivery Person Ratings",
    "Rating",
    "Ratings"
])


age_column = find_column([
    "Delivery_person_Age",
    "Delivery Person Age",
    "Age"
])


# ============================================================
# SHOW DETECTED COLUMNS
# ============================================================

with st.expander("🔎 Detected Dataset Columns"):

    st.write(
        "The dashboard automatically detected:"
    )

    detected_columns = pd.DataFrame({

        "Purpose": [
            "Delivery Time",
            "Delivery Distance",
            "Traffic",
            "Weather",
            "Rating",
            "Age"
        ],

        "Column Found": [
            time_column,
            distance_column,
            traffic_column,
            weather_column,
            rating_column,
            age_column
        ]
    })

    st.dataframe(
        detected_columns,
        use_container_width=True
    )


# ============================================================
# CHECK REQUIRED COLUMNS
# ============================================================

required_columns = {

    "Delivery Time": time_column,

    "Delivery Distance": distance_column,

    "Traffic": traffic_column,

    "Weather": weather_column
}


missing_columns = [
    name
    for name, column in required_columns.items()
    if column is None
]


if missing_columns:

    st.error(
        "❌ Some required columns could not be detected."
    )

    st.write("Missing columns:")

    for column in missing_columns:

        st.write(
            f"- {column}"
        )


    st.write(
        "Your actual dataset columns are:"
    )

    st.write(
        list(df.columns)
    )

    st.stop()


# ============================================================
# DATA CLEANING
# ============================================================

# Convert important numeric columns
numeric_columns = [
    time_column,
    distance_column,
    rating_column,
    age_column
]


for column in numeric_columns:

    if column is not None:

        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )


# Remove exact duplicates
original_rows = len(df)

df = df.drop_duplicates()

duplicates_removed = (
    original_rows - len(df)
)


# Remove missing essential values
before_missing = len(df)

df = df.dropna(
    subset=[
        time_column,
        distance_column
    ]
)

missing_removed = (
    before_missing - len(df)
)


# ============================================================
# SIDEBAR FILTERS
# ============================================================

st.sidebar.header("🎛️ Filters")


# ------------------------------------------------------------
# Traffic Filter
# ------------------------------------------------------------

traffic_values = sorted(
    df[traffic_column]
    .dropna()
    .astype(str)
    .unique()
    .tolist()
)


selected_traffic = st.sidebar.multiselect(
    "Traffic Density",
    traffic_values,
    default=traffic_values
)


# ------------------------------------------------------------
# Weather Filter
# ------------------------------------------------------------

weather_values = sorted(
    df[weather_column]
    .dropna()
    .astype(str)
    .unique()
    .tolist()
)


selected_weather = st.sidebar.multiselect(
    "Weather Condition",
    weather_values,
    default=weather_values
)


# ============================================================
# APPLY FILTERS
# ============================================================

df_filtered = df[
    df[traffic_column]
    .astype(str)
    .isin(selected_traffic)
    &
    df[weather_column]
    .astype(str)
    .isin(selected_weather)
].copy()


# Check if filtered dataset is empty

if df_filtered.empty:

    st.warning(
        "⚠️ No records match your selected filters."
    )

    st.stop()


# ============================================================
# BASIC STATISTICS
# ============================================================

total_deliveries = len(df_filtered)


average_delivery_time = (
    df_filtered[time_column]
    .mean()
)


minimum_delivery_time = (
    df_filtered[time_column]
    .min()
)


maximum_delivery_time = (
    df_filtered[time_column]
    .max()
)


average_distance = (
    df_filtered[distance_column]
    .mean()
)


if rating_column is not None:

    average_rating = (
        df_filtered[rating_column]
        .mean()
    )

else:

    average_rating = None


if age_column is not None:

    average_age = (
        df_filtered[age_column]
        .mean()
    )

else:

    average_age = None


# ============================================================
# HEADER
# ============================================================

st.header("📊 Key Performance Indicators")


# ============================================================
# KPI CARDS
# ============================================================

col1, col2, col3, col4 = st.columns(4)


with col1:

    st.metric(
        "Total Deliveries",
        f"{total_deliveries:,}"
    )


with col2:

    st.metric(
        "Average Delivery Time",
        f"{average_delivery_time:.2f} min"
    )


with col3:

    st.metric(
        "Average Distance",
        f"{average_distance:.2f}"
    )


with col4:

    if average_rating is not None:

        st.metric(
            "Average Rating",
            f"{average_rating:.2f}"
        )

    else:

        st.metric(
            "Average Rating",
            "N/A"
        )


# ============================================================
# BASIC STATISTICS
# ============================================================

st.header("📈 Basic Analysis")


col1, col2, col3, col4 = st.columns(4)


with col1:

    st.write("### Minimum Delivery Time")

    st.write(
        f"{minimum_delivery_time:.2f} minutes"
    )


with col2:

    st.write("### Maximum Delivery Time")

    st.write(
        f"{maximum_delivery_time:.2f} minutes"
    )


with col3:

    st.write("### Average Distance")

    st.write(
        f"{average_distance:.2f}"
    )


with col4:

    st.write("### Average Age")

    if average_age is not None:

        st.write(
            f"{average_age:.2f} years"
        )

    else:

        st.write("N/A")


# ============================================================
# Q1 - TRAFFIC IMPACT
# ============================================================

st.header("🚦 Q1 — Traffic Impact")


traffic_avg = (
    df_filtered
    .groupby(traffic_column)[time_column]
    .mean()
    .sort_values(
        ascending=False
    )
)


worst_traffic = (
    traffic_avg.index[0]
)


worst_traffic_time = (
    traffic_avg.iloc[0]
)


st.success(
    f"🏆 **{worst_traffic}** traffic has "
    f"the highest average delivery time: "
    f"**{worst_traffic_time:.2f} minutes**."
)


# ============================================================
# CHART 1
# ============================================================

st.subheader(
    "📊 Chart 1 — Average Delivery Time by Traffic Density"
)


fig1, ax1 = plt.subplots(
    figsize=(9, 5)
)


traffic_avg.plot(
    kind="bar",
    ax=ax1
)


ax1.set_title(
    "Average Delivery Time by Traffic Density",
    fontsize=14
)


ax1.set_xlabel(
    "Traffic Density",
    fontsize=11
)


ax1.set_ylabel(
    "Average Delivery Time (minutes)",
    fontsize=11
)


ax1.tick_params(
    axis="x",
    rotation=0
)


plt.tight_layout()


st.pyplot(fig1)


plt.close(fig1)


# ============================================================
# Q2 - DISTANCE IMPACT
# ============================================================

st.header("📍 Q2 — Distance Impact")


correlation = (
    df_filtered[distance_column]
    .corr(
        df_filtered[time_column]
    )
)


st.write(
    f"### Distance-Time Correlation: `{correlation:.3f}`"
)


if correlation > 0:

    distance_conclusion = (
        "Delivery time generally increases "
        "as delivery distance increases."
    )

elif correlation < 0:

    distance_conclusion = (
        "Delivery time generally decreases "
        "as delivery distance increases."
    )

else:

    distance_conclusion = (
        "There is little or no linear relationship "
        "between distance and delivery time."
    )


st.info(
    distance_conclusion
)


# ============================================================
# DISTANCE GROUP ANALYSIS
# ============================================================

try:

    df_filtered["Distance_Group"] = pd.cut(
        df_filtered[distance_column],
        bins=5
    )


    distance_group_avg = (
        df_filtered
        .groupby(
            "Distance_Group",
            observed=True
        )[time_column]
        .mean()
        .round(2)
    )


    st.subheader(
        "Average Delivery Time by Distance Group"
    )


    st.dataframe(
        distance_group_avg,
        use_container_width=True
    )


except Exception:

    pass


# ============================================================
# CHART 2
# ============================================================

st.subheader(
    "📍 Chart 2 — Delivery Distance vs Delivery Time"
)


fig2, ax2 = plt.subplots(
    figsize=(9, 5)
)


ax2.scatter(
    df_filtered[distance_column],
    df_filtered[time_column],
    alpha=0.4
)


ax2.set_title(
    "Delivery Distance vs Delivery Time",
    fontsize=14
)


ax2.set_xlabel(
    "Delivery Distance",
    fontsize=11
)


ax2.set_ylabel(
    "Delivery Time (minutes)",
    fontsize=11
)


plt.tight_layout()


st.pyplot(fig2)


plt.close(fig2)


# ============================================================
# Q3 - WEATHER + TRAFFIC
# ============================================================

st.header(
    "🌧️ Q3 — Combined Weather & Traffic"
)


combined_analysis = (
    df_filtered
    .groupby(
        [
            weather_column,
            traffic_column
        ]
    )[time_column]
    .mean()
    .sort_values(
        ascending=False
    )
)


worst_combination = (
    combined_analysis.index[0]
)


worst_combination_time = (
    combined_analysis.iloc[0]
)


st.warning(
    f"⚠️ The worst combination is "
    f"**{worst_combination[0]} weather + "
    f"{worst_combination[1]} traffic**, "
    f"with an average delivery time of "
    f"**{worst_combination_time:.2f} minutes**."
)


# ============================================================
# COMBINED CONDITIONS TABLE
# ============================================================

st.subheader(
    "Weather + Traffic Analysis"
)


combined_table = (
    combined_analysis
    .reset_index()
)


combined_table.columns = [
    "Weather",
    "Traffic",
    "Average Delivery Time"
]


combined_table[
    "Average Delivery Time"
] = (
    combined_table[
        "Average Delivery Time"
    ].round(2)
)


st.dataframe(
    combined_table,
    use_container_width=True
)


# ============================================================
# BUSINESS INSIGHTS
# ============================================================

st.header("💡 Business Insights")


st.markdown(
    f"""
### 1️⃣ Traffic Management

**{worst_traffic}** traffic has the highest average
delivery time of **{worst_traffic_time:.2f} minutes**.

**Business Action:**  
The company should improve route planning and consider
allocating more delivery personnel during high-traffic
conditions.

---

### 2️⃣ Distance Management

The distance-time correlation is **{correlation:.3f}**.

**Business Action:**  
The company can improve delivery zones and assign nearby
delivery personnel to reduce the time required for
long-distance deliveries.

---

### 3️⃣ Weather + Traffic Preparation

The combination of **{worst_combination[0]} weather**
and **{worst_combination[1]} traffic** has the highest
average delivery time of **{worst_combination_time:.2f} minutes**.

**Business Action:**  
The company should prepare additional delivery capacity
and provide customers with realistic delivery-time
expectations during difficult conditions.
"""
)


# ============================================================
# AI RESULTS
# ============================================================

ai_results = {

    "total_deliveries":
        int(total_deliveries),

    "average_delivery_time":
        round(
            float(average_delivery_time),
            2
        ),

    "minimum_delivery_time":
        round(
            float(minimum_delivery_time),
            2
        ),

    "maximum_delivery_time":
        round(
            float(maximum_delivery_time),
            2
        ),

    "average_distance":
        round(
            float(average_distance),
            2
        ),

    "average_rating":
        (
            round(
                float(average_rating),
                2
            )
            if average_rating is not None
            else None
        ),

    "average_age":
        (
            round(
                float(average_age),
                2
            )
            if average_age is not None
            else None
        ),

    "highest_traffic_condition":
        str(worst_traffic),

    "highest_traffic_average_time":
        round(
            float(worst_traffic_time),
            2
        ),

    "distance_time_correlation":
        round(
            float(correlation),
            3
        ),

    "worst_weather_condition":
        str(worst_combination[0]),

    "worst_traffic_condition":
        str(worst_combination[1]),

    "worst_combination_average_time":
        round(
            float(worst_combination_time),
            2
        )
}


# ============================================================
# GROQ AI EXPLANATION
# ============================================================

st.header("🤖 AI-Powered Business Explanation")


st.write(
    "Generate a short business explanation using Groq AI."
)


if st.button(
    "✨ Generate AI Explanation"
):

    # --------------------------------------------------------
    # Get API key from environment
    # --------------------------------------------------------

    api_key = os.getenv(
        "GROQ_API_KEY"
    )


    # --------------------------------------------------------
    # If environment variable doesn't exist,
    # ask the user for the key
    # --------------------------------------------------------

    if not api_key:

        api_key = st.text_input(
            "Enter your Groq API Key",
            type="password"
        )


    # --------------------------------------------------------
    # Generate explanation
    # --------------------------------------------------------

    if api_key:

        try:

            client = Groq(
                api_key=api_key
            )


            prompt = f"""
You are a food-delivery business analyst.

Python and Pandas have already performed
the primary analysis.

Use ONLY the calculated results below.

Do NOT:
- calculate new statistics
- invent numbers
- change the numbers
- make unsupported claims

Explain the findings in simple business language.

Use these sections:

1. Overall Summary
2. Q1 - Traffic Impact
3. Q2 - Distance Impact
4. Q3 - Combined Weather and Traffic
5. Three Business Recommendations
6. Conclusion

Calculated Results:

{json.dumps(ai_results, indent=2)}

Keep the explanation concise,
professional, and suitable for
a student presentation.
"""


            # ------------------------------------------------
            # Groq request
            # ------------------------------------------------

            response = (
                client
                .chat
                .completions
                .create(

                    model="openai/gpt-oss-20b",

                    messages=[

                        {
                            "role": "system",
                            "content": (
                                "You are a professional "
                                "food-delivery business "
                                "analyst. Explain only "
                                "the provided results."
                            )
                        },

                        {
                            "role": "user",
                            "content": prompt
                        }

                    ],

                    temperature=0.3,

                    max_completion_tokens=1500,

                    include_reasoning=False
                )
            )


            # ------------------------------------------------
            # Extract AI response
            # ------------------------------------------------

            ai_explanation = (
                response
                .choices[0]
                .message
                .content
            )


            # ------------------------------------------------
            # Display AI explanation
            # ------------------------------------------------

            st.success(
                "✅ AI explanation generated!"
            )


            st.markdown(
                ai_explanation
            )


        except Exception as e:

            st.error(
                f"❌ Groq API Error: {e}"
            )


    else:

        st.warning(
            "Please enter your Groq API key."
        )


# ============================================================
# DATA CLEANING INFORMATION
# ============================================================

st.header("🧹 Data Cleaning Summary")


col1, col2, col3 = st.columns(3)


with col1:

    st.metric(
        "Original Records",
        f"{original_rows:,}"
    )


with col2:

    st.metric(
        "Duplicates Removed",
        f"{duplicates_removed:,}"
    )


with col3:

    st.metric(
        "Missing Essential Records Removed",
        f"{missing_removed:,}"
    )


# ============================================================
# MISSING VALUES
# ============================================================

with st.expander(
    "📋 Missing Values"
):

    missing_table = (
        df.isnull()
        .sum()
        .sort_values(
            ascending=False
        )
        .reset_index()
    )


    missing_table.columns = [
        "Column",
        "Missing Values"
    ]


    st.dataframe(
        missing_table,
        use_container_width=True
    )


# ============================================================
# DATA TYPES
# ============================================================

with st.expander(
    "🧾 Column Names and Data Types"
):

    datatype_table = pd.DataFrame({

        "Column":
            df.columns,

        "Data Type":
            df.dtypes.astype(str).values

    })


    st.dataframe(
        datatype_table,
        use_container_width=True
    )


# ============================================================
# DATA PREVIEW
# ============================================================

with st.expander(
    "👀 View Dataset"
):

    st.dataframe(
        df_filtered.head(100),
        use_container_width=True
    )


# ============================================================
# FOOTER
# ============================================================

st.markdown("---")

st.caption(
    "Food Delivery Performance Analysis | "
    "Python + Pandas + Matplotlib + Streamlit + Groq"
)
