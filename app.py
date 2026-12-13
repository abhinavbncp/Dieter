import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Dieter | Desi Protein & Diet Optimizer",
    page_icon="🥗",
    layout="centered",
)

# ---------------------------------------------------------
# HEADER
# ---------------------------------------------------------
st.title("🥗 Dieter")
st.markdown("**Indian Budget Protein & Diet Planner** — Hit your daily protein goal using affordable Indian staples without guesswork.")

# ---------------------------------------------------------
# 1. USER PROFILE & TARGETS
# ---------------------------------------------------------
with st.container(border=True):
    st.subheader("Step 1: Your Body & Budget")

    c1, c2 = st.columns(2)
    with c1:
        weight_kg = st.number_input(
            "Current Weight (kg)",
            min_value=40.0,
            max_value=180.0,
            value=75.0,
            step=0.5,
            help="Enter your current morning bodyweight.",
        )
        goal = st.selectbox(
            "Primary Goal",
            ["Fat Loss (Cut)", "Maintain Weight", "Lean Muscle Gain (Bulk)"],
        )
        activity = st.selectbox(
            "Weekly Gym / Activity Level",
            [
                "3–4 Days/Week (Moderate)",
                "5–6 Days/Week (High)",
                "1–2 Days/Week (Light)",
            ],
        )

    with c2:
        diet_type = st.selectbox(
            "Dietary Preference",
            ["Vegetarian", "Eggetarian", "Non-Vegetarian"],
        )
        daily_budget = st.slider(
            "Daily Protein Food Budget (₹)",
            min_value=60,
            max_value=500,
            value=180,
            step=10,
            help="How much you want to spend per day on primary protein foods.",
        )

# Calorie & Protein Calculations (General Lifter Estimates)
activity_factor = {
    "1–2 Days/Week (Light)": 1.0,
    "3–4 Days/Week (Moderate)": 1.08,
    "5–6 Days/Week (High)": 1.15,
}[activity]

if goal == "Fat Loss (Cut)":
    target_calories = int(weight_kg * 21 * activity_factor)
    target_protein = int(weight_kg * 1.75)
elif goal == "Maintain Weight":
    target_calories = int(weight_kg * 26 * activity_factor)
    target_protein = int(weight_kg * 1.6)
else:
    target_calories = int(weight_kg * 30 * activity_factor)
    target_protein = int(weight_kg * 1.8)

# ---------------------------------------------------------
# 2. INDIAN FOOD DATABASE (ICMR-NIN ALIGNED REFERENCE)
# ---------------------------------------------------------
foods = [
    {"Food Item": "Soya Chunks (50g dry)", "Diet": "Vegetarian", "Protein (g)": 26.0, "Calories": 172, "Approx Cost (₹)": 12, "Max Servings": 1, "Prep Tip": "Boil 5 mins, squeeze water out, sauté with basic masalas."},
    {"Food Item": "Moong / Toor Dal (100g raw)", "Diet": "Vegetarian", "Protein (g)": 24.0, "Calories": 345, "Approx Cost (₹)": 18, "Max Servings": 1, "Prep Tip": "Pressure cook 2–3 whistles; pairs easily with roti or rice."},
    {"Food Item": "Roasted Chana (50g)", "Diet": "Vegetarian", "Protein (g)": 10.5, "Calories": 180, "Approx Cost (₹)": 10, "Max Servings": 1, "Prep Tip": "Zero-cooking hostel/college snack; high fiber."},
    {"Food Item": "Skimmed Milk (500ml)", "Diet": "Vegetarian", "Protein (g)": 17.5, "Calories": 175, "Approx Cost (₹)": 32, "Max Servings": 1, "Prep Tip": "Use for overnight oats, cold coffee, or bedtime drink."},
    {"Food Item": "Low-Fat Curd / Dahi (200g)", "Diet": "Vegetarian", "Protein (g)": 8.0, "Calories": 120, "Approx Cost (₹)": 18, "Max Servings": 2, "Prep Tip": "Ready to eat with lunch; supports digestion."},
    {"Food Item": "Tofu / Soya Paneer (100g)", "Diet": "Vegetarian", "Protein (g)": 15.0, "Calories": 145, "Approx Cost (₹)": 35, "Max Servings": 1, "Prep Tip": "Pan-sear in 1 tsp oil with salt, pepper, and turmeric."},
    {"Food Item": "Low-Fat Paneer (100g)", "Diet": "Vegetarian", "Protein (g)": 18.0, "Calories": 265, "Approx Cost (₹)": 42, "Max Servings": 1, "Prep Tip": "Great as bhurji or grilled cubes; watch extra cooking oil."},
    {"Food Item": "Whey Concentrate (1 scoop 30g)", "Diet": "Vegetarian", "Protein (g)": 24.0, "Calories": 120, "Approx Cost (₹)": 65, "Max Servings": 2, "Prep Tip": "Fastest post-workout option; mix in water to save calories."},
    {"Food Item": "Whole Eggs (3 large)", "Diet": "Eggetarian", "Protein (g)": 18.9, "Calories": 215, "Approx Cost (₹)": 21, "Max Servings": 2, "Prep Tip": "Boiled or bhurji; yolks add healthy fats and micronutrients."},
    {"Food Item": "Egg Whites (5 whites)", "Diet": "Eggetarian", "Protein (g)": 18.0, "Calories": 85, "Approx Cost (₹)": 35, "Max Servings": 2, "Prep Tip": "Pure lean protein for fat-loss phases without yolk calories."},
    {"Food Item": "Chicken Breast (150g raw)", "Diet": "Non-Vegetarian", "Protein (g)": 33.0, "Calories": 180, "Approx Cost (₹)": 55, "Max Servings": 2, "Prep Tip": "Marinate with curd + spices; pan-grill or air-fry."},
]

df = pd.DataFrame(foods)

if diet_type == "Vegetarian":
    df = df[df["Diet"] == "Vegetarian"].copy()
elif diet_type == "Eggetarian":
    df = df[df["Diet"].isin(["Vegetarian", "Eggetarian"])].copy()

# Let users exclude items they dislike or can't cook
excluded_items = st.multiselect(
    "Optional: Exclude any foods you don't eat or can't prep",
    options=df["Food Item"].tolist(),
    placeholder="e.g., Soya Chunks (50g dry), Tofu...",
)
if excluded_items:
    df = df[~df["Food Item"].isin(excluded_items)].copy()

df["₹ per 10g Protein"] = ((df["Approx Cost (₹)"] / df["Protein (g)"]) * 10).round(1)
df = df.sort_values("₹ per 10g Protein").reset_index(drop=True)

# ---------------------------------------------------------
# 3. DAILY TARGET METRICS
# ---------------------------------------------------------
st.subheader("Step 2: Your Daily Numbers")
m1, m2, m3 = st.columns(3)
m1.metric("Daily Calories", f"{target_calories} kcal")
m2.metric("Protein Target", f"{target_protein} g")
m3.metric("Max Cost / 10g Protein", f"₹{round((daily_budget / target_protein) * 10, 1)}")

# ---------------------------------------------------------
# 4. CLEAN TABS: RECOMMENDED BASKET VS. FULL COMPARISON
# ---------------------------------------------------------
tab_basket, tab_compare = st.tabs(["🛒 Your Daily Protein Basket", "📊 Compare All Foods (₹ / 10g Protein)"])

with tab_basket:
    remaining_budget = daily_budget
    basket_rows = []
    total_p = 0.0
    total_c = 0

    for _, row in df.iterrows():
        servings_used = 0
        while (
            servings_used < row["Max Servings"]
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
                "Food Item": row["Food Item"],
                "Servings/Day": servings_used,
                "Protein (g)": round(row["Protein (g)"] * servings_used, 1),
                "Calories": int(row["Calories"] * servings_used),
                "Est. Cost (₹)": int(row["Approx Cost (₹)"] * servings_used),
                "Quick Prep Tip": row["Prep Tip"],
            })

    if basket_rows:
        basket_df = pd.DataFrame(basket_rows)
        spent = daily_budget - remaining_budget
        remaining_kcal = max(0, target_calories - total_c)

        # Visual progress bars
        p_ratio = min(1.0, total_p / target_protein)
        b_ratio = min(1.0, spent / daily_budget)

        p_col, b_col = st.columns(2)
        with p_col:
            st.write(f"**Protein Covered:** {round(total_p, 1)}g / {target_protein}g")
            st.progress(p_ratio)
        with b_col:
            st.write(f"**Budget Used:** ₹{spent} / ₹{daily_budget}")
            st.progress(b_ratio)

        st.dataframe(
            basket_df[["Food Item", "Servings/Day", "Protein (g)", "Calories", "Est. Cost (₹)"]],
            use_container_width=True,
            hide_index=True,
        )

        with st.expander("🍳 Quick Prep & Kitchen Tips for Your Basket"):
            for item in basket_rows:
                st.markdown(f"- **{item['Food Item']} (x{item['Servings/Day']}):** {item['Quick Prep Tip']}")

        st.info(
            f"**Remaining Calorie Room (~{remaining_kcal} kcal):** Use these calories for your regular home/mess staples—rotis, rice, sabzi, dal tadka, fruits, and cooking oil."
        )

        # Easy WhatsApp / Notes copy box + CSV Download
        summary_lines = [
            f"Dieter Daily Plan ({goal} | {diet_type})",
            f"Target: {target_protein}g Protein | {target_calories} kcal | Budget: ₹{spent}/₹{daily_budget}",
            "---",
        ]
        for item in basket_rows:
            summary_lines.append(
                f"• {item['Food Item']} x{item['Servings/Day']} -> {item['Protein (g)']}g P | {item['Calories']} kcal | ₹{item['Est. Cost (₹)']}"
            )
        summary_lines.append(f"Remaining ~{remaining_kcal} kcal for roti, rice, sabzi & fruits.")

        with st.expander("📋 Copy List for WhatsApp / Notes"):
            st.code("\n".join(summary_lines), language="text")
