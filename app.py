import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Dieter | Step-by-Step Desi Diet & Weekly Planner",
    page_icon="🥗",
    layout="centered",
)

# ---------------------------------------------------------
# SESSION STATE INITIALIZATION (STATELESS IN-BROWSER FLOW)
# ---------------------------------------------------------
if "step" not in st.session_state:
    st.session_state.step = 1

# Step 1 defaults
st.session_state.setdefault("weight_kg", 75.0)
st.session_state.setdefault("height_cm", 175)
st.session_state.setdefault("age", 22)
st.session_state.setdefault("gender", "Male")
st.session_state.setdefault("activity", "5–6 Days/Week (High)")
st.session_state.setdefault("goal", "Fat Loss (Cut)")

# Step 2 defaults
st.session_state.setdefault("diet_type", "Vegetarian")
st.session_state.setdefault("daily_budget", 180)
st.session_state.setdefault("excluded_items", [])

# Step 3 defaults (weekly schedule dictionary: day -> {food_item: servings})
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
st.session_state.setdefault("weekly_plan", {day: {} for day in DAYS})

# ---------------------------------------------------------
# INDIAN FOOD DATABASE (ICMR-NIN ALIGNED REFERENCE)
# ---------------------------------------------------------
FOOD_DB = [
    {"Food Item": "Soya Chunks (50g dry)", "Diet": "Vegetarian", "Protein (g)": 26.0, "Calories": 172, "Cost (₹)": 12, "Prep Tip": "Boil 5 mins, squeeze water, sauté with masalas."},
    {"Food Item": "Moong / Toor Dal (100g raw)", "Diet": "Vegetarian", "Protein (g)": 24.0, "Calories": 345, "Cost (₹)": 18, "Prep Tip": "Pressure cook 2–3 whistles; pair with roti or rice."},
    {"Food Item": "Roasted Chana (50g)", "Diet": "Vegetarian", "Protein (g)": 10.5, "Calories": 180, "Cost (₹)": 10, "Prep Tip": "Zero-cooking hostel/college snack; high fiber."},
    {"Food Item": "Skimmed Milk (500ml)", "Diet": "Vegetarian", "Protein (g)": 17.5, "Calories": 175, "Cost (₹)": 32, "Prep Tip": "Use for overnight oats, cold coffee, or bedtime drink."},
    {"Food Item": "Low-Fat Curd / Dahi (200g)", "Diet": "Vegetarian", "Protein (g)": 8.0, "Calories": 120, "Cost (₹)": 18, "Prep Tip": "Ready to eat with lunch; supports digestion."},
    {"Food Item": "Tofu / Soya Paneer (100g)", "Diet": "Vegetarian", "Protein (g)": 15.0, "Calories": 145, "Cost (₹)": 35, "Prep Tip": "Pan-sear in 1 tsp oil with salt, pepper, turmeric."},
    {"Food Item": "Low-Fat Paneer (100g)", "Diet": "Vegetarian", "Protein (g)": 18.0, "Calories": 265, "Cost (₹)": 42, "Prep Tip": "Great as bhurji or grilled cubes."},
    {"Food Item": "Whey Concentrate (1 scoop 30g)", "Diet": "Vegetarian", "Protein (g)": 24.0, "Calories": 120, "Cost (₹)": 65, "Prep Tip": "Fastest post-workout option; mix in water."},
    {"Food Item": "Whole Eggs (3 large)", "Diet": "Eggetarian", "Protein (g)": 18.9, "Calories": 215, "Cost (₹)": 21, "Prep Tip": "Boiled or bhurji; yolks add micronutrients."},
    {"Food Item": "Egg Whites (5 whites)", "Diet": "Eggetarian", "Protein (g)": 18.0, "Calories": 85, "Cost (₹)": 35, "Prep Tip": "Pure lean protein for fat-loss phases."},
    {"Food Item": "Chicken Breast (150g raw)", "Diet": "Non-Vegetarian", "Protein (g)": 33.0, "Calories": 180, "Cost (₹)": 55, "Prep Tip": "Marinate with curd + spices; pan-grill or air-fry."},
]


def calculate_targets():
    w = st.session_state.weight_kg
    h = st.session_state.height_cm
    a = st.session_state.age
    g = st.session_state.gender

    # Mifflin-St Jeor BMR
    bmr = (10 * w) + (6.25 * h) - (5 * a) + (5 if g == "Male" else -161)

    act_mult = {
        "1–2 Days/Week (Light)": 1.35,
        "3–4 Days/Week (Moderate)": 1.50,
        "5–6 Days/Week (High)": 1.65,
    }[st.session_state.activity]

    tdee = bmr * act_mult

    if st.session_state.goal == "Fat Loss (Cut)":
        cal = int(tdee - 450)
        prot = int(w * 1.75)
    elif st.session_state.goal == "Maintain Weight":
        cal = int(tdee)
        prot = int(w * 1.6)
    else:
        cal = int(tdee + 300)
        prot = int(w * 1.8)

    return max(1200, cal), prot


def get_filtered_foods():
    df = pd.DataFrame(FOOD_DB)
    diet = st.session_state.diet_type
    if diet == "Vegetarian":
        df = df[df["Diet"] == "Vegetarian"].copy()
    elif diet == "Eggetarian":
        df = df[df["Diet"].isin(["Vegetarian", "Eggetarian"])].copy()

    if st.session_state.excluded_items:
        df = df[~df["Food Item"].isin(st.session_state.excluded_items)].copy()

    df["₹ / 10g Protein"] = ((df["Cost (₹)"] / df["Protein (g)"]) * 10).round(1)
    df = df.sort_values("₹ / 10g Protein").reset_index(drop=True)
    return df


def auto_fill_day(df, target_protein, target_calories, daily_budget):
    rem_budget = daily_budget
    tot_p = 0.0
    tot_c = 0
    day_items = {}
    for _, row in df.iterrows():
        servings = 0
        while (
            servings < 2
            and rem_budget >= row["Cost (₹)"]
            and tot_p < target_protein
            and (tot_c + row["Calories"]) <= target_calories
        ):
            servings += 1
            rem_budget -= row["Cost (₹)"]
            tot_p += row["Protein (g)"]
            tot_c += row["Calories"]
        if servings > 0:
            day_items[row["Food Item"]] = servings
    return day_items


# ---------------------------------------------------------
# TOP HEADER & STEP PROGRESS BAR
# ---------------------------------------------------------
st.title("🥗 Dieter")
step_labels = [
    "1. Body & Goals",
    "2. Diet & Budget",
    "3. Weekly Food Chart",
    "4. Final Results",
]
st.progress(st.session_state.step / 4)
st.caption(f"**Step {st.session_state.step} of 4:** {step_labels[st.session_state.step - 1]}")
st.divider()

# =========================================================
# PAGE 1: BODY METRICS & FITNESS GOAL
# =========================================================
if st.session_state.step == 1:
    st.subheader("Step 1: Enter Your Body Metrics & Goal")

    c1, c2 = st.columns(2)
    with c1:
        st.session_state.weight_kg = st.number_input(
            "Current Weight (kg)", min_value=40.0, max_value=180.0,
            value=st.session_state.weight_kg, step=0.5
        )
        st.session_state.height_cm = st.number_input(
            "Height (cm)", min_value=130, max_value=220,
            value=st.session_state.height_cm, step=1
        )
        st.session_state.age = st.number_input(
            "Age (years)", min_value=16, max_value=80,
            value=st.session_state.age, step=1
        )
    with c2:
        st.session_state.gender = st.selectbox(
            "Gender", ["Male", "Female"],
            index=["Male", "Female"].index(st.session_state.gender)
        )
        act_opts = ["1–2 Days/Week (Light)", "3–4 Days/Week (Moderate)", "5–6 Days/Week (High)"]
        st.session_state.activity = st.selectbox(
            "Weekly Gym / Activity Level", act_opts,
            index=act_opts.index(st.session_state.activity)
        )
        goal_opts = ["Fat Loss (Cut)", "Maintain Weight", "Lean Muscle Gain (Bulk)"]
        st.session_state.goal = st.selectbox(
            "Primary Goal", goal_opts,
            index=goal_opts.index(st.session_state.goal)
        )

    target_cal, target_prot = calculate_targets()
    st.info(f"🎯 **Estimated Daily Target:** ~{target_cal} kcal | ~{target_prot} g protein")

    if st.button("Next: Diet & Budget ➡️", type="primary", use_container_width=True):
        st.session_state.step = 2
        st.rerun()

# =========================================================
# PAGE 2: DIET PREFERENCE & BUDGET
# =========================================================
elif st.session_state.step == 2:
