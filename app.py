import streamlit as st
import pandas as pd

st.set_page_config(page_title="Dieter | Desi Protein & Diet Optimizer", page_icon="🥗", layout="centered")

st.title("🥗 Dieter: Indian Budget Protein & Diet Chart")
st.caption("Find the cheapest Indian food combinations to hit your daily protein & calorie goals.")

# ---------------------------------------------------------
# 1. USER INPUTS (STATELESS)
# ---------------------------------------------------------
st.subheader("1. Enter Your Daily Targets")

col1, col2 = st.columns(2)
with col1:
    weight_kg = st.number_input("Current Body Weight (kg)", min_value=40.0, max_value=180.0, value=75.0, step=0.5)
    goal = st.selectbox("Primary Goal", ["Fat Loss", "Maintain Weight", "Lean Muscle Gain"])
with col2:
    diet_type = st.selectbox("Dietary Preference", ["Vegetarian", "Eggetarian", "Non-Vegetarian"])
    daily_budget = st.slider("Daily Protein Food Budget (₹)", min_value=60, max_value=500, value=180, step=10)

# Evidence-based general daily estimates
if goal == "Fat Loss":
    target_calories = int(weight_kg * 22)
    target_protein = int(weight_kg * 1.7)
elif goal == "Maintain Weight":
    target_calories = int(weight_kg * 28)
    target_protein = int(weight_kg * 1.6)
else:
    target_calories = int(weight_kg * 32)
    target_protein = int(weight_kg * 1.8)

m1, m2, m3 = st.columns(3)
m1.metric("Est. Daily Calories", f"{target_calories} kcal")
m2.metric("Daily Protein Target", f"{target_protein} g")
m3.metric("Budget / 10g Protein", f"₹{round((daily_budget / target_protein) * 10, 1)}")

st.divider()

# ---------------------------------------------------------
# 2. INDIAN FOOD DATABASE (ICMR-NIN ALIGNED REFERENCE)
# ---------------------------------------------------------
st.subheader("2. Indian Protein Staples Ranked by Cost Efficiency")

foods = [
    {"Food Item (Raw/Dry Weight)": "Soya Chunks (50g)", "Diet": "Vegetarian", "Protein (g)": 26.0, "Calories": 172, "Approx Cost (₹)": 12, "Max Daily Servings": 1},
    {"Food Item (Raw/Dry Weight)": "Moong / Toor Dal (100g raw)", "Diet": "Vegetarian", "Protein (g)": 24.0, "Calories": 345, "Approx Cost (₹)": 18, "Max Daily Servings": 1},
    {"Food Item (Raw/Dry Weight)": "Roasted Chana (50g)", "Diet": "Vegetarian", "Protein (g)": 10.5, "Calories": 180, "Approx Cost (₹)": 10, "Max Daily Servings": 1},
    {"Food Item (Raw/Dry Weight)": "Skimmed Milk (500ml)", "Diet": "Vegetarian", "Protein (g)": 17.5, "Calories": 175, "Approx Cost (₹)": 32, "Max Daily Servings": 1},
    {"Food Item (Raw/Dry Weight)": "Low-Fat Curd / Dahi (200g)", "Diet": "Vegetarian", "Protein (g)": 8.0, "Calories": 120, "Approx Cost (₹)": 18, "Max Daily Servings": 2},
    {"Food Item (Raw/Dry Weight)": "Tofu / Soya Paneer (100g)", "Diet": "Vegetarian", "Protein (g)": 15.0, "Calories": 145, "Approx Cost (₹)": 35, "Max Daily Servings": 1},
    {"Food Item (Raw/Dry Weight)": "Low-Fat Paneer (100g)", "Diet": "Vegetarian", "Protein (g)": 18.0, "Calories": 265, "Approx Cost (₹)": 42, "Max Daily Servings": 1},
    {"Food Item (Raw/Dry Weight)": "Whey Concentrate (1 scoop 30g)", "Diet": "Vegetarian", "Protein (g)": 24.0, "Calories": 120, "Approx Cost (₹)": 65, "Max Daily Servings": 2},
    {"Food Item (Raw/Dry Weight)": "Whole Eggs (3 large)", "Diet": "Eggetarian", "Protein (g)": 18.9, "Calories": 215, "Approx Cost (₹)": 21, "Max Daily Servings": 2},
    {"Food Item (Raw/Dry Weight)": "Egg Whites (5 whites)", "Diet": "Eggetarian", "Protein (g)": 18.0, "Calories": 85, "Approx Cost (₹)": 35, "Max Daily Servings": 2},
    {"Food Item (Raw/Dry Weight)": "Chicken Breast (150g raw)", "Diet": "Non-Vegetarian", "Protein (g)": 33.0, "Calories": 180, "Approx Cost (₹)": 55, "Max Daily Servings": 2},
]

df = pd.DataFrame(foods)

if diet_type == "Vegetarian":
    df = df[df["Diet"] == "Vegetarian"].copy()
elif diet_type == "Eggetarian":
    df = df[df["Diet"].isin(["Vegetarian", "Eggetarian"])].copy()

df["₹ per 10g Protein"] = ((df["Approx Cost (₹)"] / df["Protein (g)"]) * 10).round(1)
df = df.sort_values("₹ per 10g Protein").reset_index(drop=True)

display_df = df.drop(columns=["Diet", "Max Daily Servings"])
st.dataframe(display_df, use_container_width=True, hide_index=True)

# ---------------------------------------------------------
# 3. BUDGET-FIT DAILY DIET BASKET GENERATOR
# ---------------------------------------------------------
st.divider()
st.subheader("3. Suggested Budget-Fit Daily Protein Basket")

remaining_budget = daily_budget
basket_rows = []
total_p = 0.0
total_c = 0

for _, row in df.iterrows():
    servings_used = 0
    while (
        servings_used < row["Max Daily Servings"]
        and remaining_budget >= row["Approx Cost (₹)"]
        and total_p < target_protein
        and (total_c + row["Calories"]) <= target_calories
    ):
        servings_used += 1
        remaining_budget -= row["Approx Cost (₹)"]
        total_p += row["Protein (g)"]
        total_c += row["Calories"]
    if servings_used > 0:
        basket_rows.append({
            "Selected Food": row["Food Item (Raw/Dry Weight)"],
            "Servings": servings_used,
            "Protein (g)": round(row["Protein (g)"] * servings_used, 1),
            "Calories": int(row["Calories"] * servings_used),
            "Est. Cost (₹)": int(row["Approx Cost (₹)"] * servings_used),
        })

if basket_rows:
    basket_df = pd.DataFrame(basket_rows)
    st.dataframe(basket_df, use_container_width=True, hide_index=True)

    spent = daily_budget - remaining_budget
    remaining_kcal = max(0, target_calories - total_c)

    st.success(
        f"**Basket Summary:** ~{round(total_p, 1)} g protein | ~{total_c} kcal | **Est. Cost:** ₹{spent}  \n"
        f"**Remaining Calorie Room (~{remaining_kcal} kcal):** Fill with everyday staples like roti, rice, sabzi, fruits, and cooking oil."
    )

    csv_data = basket_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Download Basket as CSV",
        data=csv_data,
        file_name="dieter_protein_basket.csv",
        mime="text/csv",
    )
else:
    st.warning("Increase your daily budget slightly to generate a multi-item protein basket.")

st.divider()
st.caption("⚠️ Informational & educational fitness estimation tool only. Nutritional figures are approximate reference values (ICMR-NIN aligned) and retail prices vary by city. Not medical or clinical dietary advice.")
