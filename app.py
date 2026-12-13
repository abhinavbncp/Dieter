import streamlit as st
import pandas as pd
import urllib.parse

st.set_page_config(
    page_title="Dieter | Desi Protein & Weekly Diet Planner",
    page_icon="🥗",
    layout="centered",
)

# ---------------------------------------------------------
# SESSION STATE INITIALIZATION (STATELESS IN-BROWSER FLOW)
# ---------------------------------------------------------
if "step" not in st.session_state:
    st.session_state.step = 1

# Step 1 defaults
st.session_state.setdefault("trainee_name", "")
st.session_state.setdefault("coach_name", "")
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

# Step 3 defaults
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
st.session_state.setdefault("weekly_plan", {day: {} for day in DAYS})

# ---------------------------------------------------------
# INDIAN FOOD DATABASE (ICMR-NIN ALIGNED REFERENCE)
# ---------------------------------------------------------
FOOD_DB = [
    {"Food Item": "Soya Chunks (50g dry)", "Diet": "Vegetarian", "Protein (g)": 26.0, "Calories": 172, "Cost (₹)": 12, "Best Timing": "Lunch / Dinner"},
    {"Food Item": "Moong / Toor Dal (100g raw)", "Diet": "Vegetarian", "Protein (g)": 24.0, "Calories": 345, "Cost (₹)": 18, "Best Timing": "Lunch / Dinner"},
    {"Food Item": "Roasted Chana (50g)", "Diet": "Vegetarian", "Protein (g)": 10.5, "Calories": 180, "Cost (₹)": 10, "Best Timing": "Evening Snack"},
    {"Food Item": "Skimmed Milk (500ml)", "Diet": "Vegetarian", "Protein (g)": 17.5, "Calories": 175, "Cost (₹)": 32, "Best Timing": "Breakfast / Bedtime"},
    {"Food Item": "Low-Fat Curd / Dahi (200g)", "Diet": "Vegetarian", "Protein (g)": 8.0, "Calories": 120, "Cost (₹)": 18, "Best Timing": "Lunch"},
    {"Food Item": "Tofu / Soya Paneer (100g)", "Diet": "Vegetarian", "Protein (g)": 15.0, "Calories": 145, "Cost (₹)": 35, "Best Timing": "Lunch / Dinner"},
    {"Food Item": "Low-Fat Paneer (100g)", "Diet": "Vegetarian", "Protein (g)": 18.0, "Calories": 265, "Cost (₹)": 42, "Best Timing": "Lunch / Dinner"},
    {"Food Item": "Whey Concentrate (1 scoop 30g)", "Diet": "Vegetarian", "Protein (g)": 24.0, "Calories": 120, "Cost (₹)": 65, "Best Timing": "Post-Workout"},
    {"Food Item": "Whole Eggs (3 large)", "Diet": "Eggetarian", "Protein (g)": 18.9, "Calories": 215, "Cost (₹)": 21, "Best Timing": "Breakfast / Post-Workout"},
    {"Food Item": "Egg Whites (5 whites)", "Diet": "Eggetarian", "Protein (g)": 18.0, "Calories": 85, "Cost (₹)": 35, "Best Timing": "Post-Workout / Dinner"},
    {"Food Item": "Chicken Breast (150g raw)", "Diet": "Non-Vegetarian", "Protein (g)": 33.0, "Calories": 180, "Cost (₹)": 55, "Best Timing": "Lunch / Dinner"},
]


def calculate_targets():
    w = st.session_state.weight_kg
    h = st.session_state.height_cm
    a = st.session_state.age
    g = st.session_state.gender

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
    "1. Profile & Body Metrics",
    "2. Diet & Daily Budget",
    "3. Weekly Food Chart",
    "4. Final Results & Share",
]
st.progress(st.session_state.step / 4)
st.caption(f"**Step {st.session_state.step} of 4:** {step_labels[st.session_state.step - 1]}")
st.divider()

# =========================================================
# PAGE 1: PROFILE, BODY METRICS & GOAL
# =========================================================
if st.session_state.step == 1:
    st.subheader("Step 1: Trainee Profile & Body Metrics")

    n1, n2 = st.columns(2)
    with n1:
        st.session_state.trainee_name = st.text_input(
            "Trainee Name (Optional)",
            value=st.session_state.trainee_name,
            placeholder="e.g., Rahul",
        )
    with n2:
        st.session_state.coach_name = st.text_input(
            "Prepared By / Coach Name (Optional)",
            value=st.session_state.coach_name,
            placeholder="e.g., Coach Amit (leave blank if self)",
        )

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
    st.subheader("Step 2: Diet Preference & Daily Budget")

    diet_opts = ["Vegetarian", "Eggetarian", "Non-Vegetarian"]
    st.session_state.diet_type = st.radio(
        "Dietary Preference", diet_opts,
        index=diet_opts.index(st.session_state.diet_type),
        horizontal=True,
    )

    st.session_state.daily_budget = st.slider(
        "Daily Protein Food Budget (₹ per day)",
        min_value=60, max_value=500,
        value=st.session_state.daily_budget, step=10,
        help="Budget allocated specifically for protein-rich foods each day."
    )

    temp_df = pd.DataFrame(FOOD_DB)
    if st.session_state.diet_type == "Vegetarian":
        temp_df = temp_df[temp_df["Diet"] == "Vegetarian"]
    elif st.session_state.diet_type == "Eggetarian":
        temp_df = temp_df[temp_df["Diet"].isin(["Vegetarian", "Eggetarian"])]

    valid_exclusions = [x for x in st.session_state.excluded_items if x in temp_df["Food Item"].tolist()]
    st.session_state.excluded_items = st.multiselect(
        "Optional: Exclude foods the trainee dislikes or cannot prep",
        options=temp_df["Food Item"].tolist(),
        default=valid_exclusions,
    )

    col_back, col_next = st.columns(2)
    with col_back:
        if st.button("⬅️ Back", use_container_width=True):
            st.session_state.step = 1
            st.rerun()
    with col_next:
        if st.button("Next: Build Weekly Chart ➡️", type="primary", use_container_width=True):
            df_filtered = get_filtered_foods()
            target_cal, target_prot = calculate_targets()
            if all(len(v) == 0 for v in st.session_state.weekly_plan.values()):
                smart_day = auto_fill_day(df_filtered, target_prot, target_cal, st.session_state.daily_budget)
                st.session_state.weekly_plan = {day: smart_day.copy() for day in DAYS}
            st.session_state.step = 3
            st.rerun()

# =========================================================
# PAGE 3: FOOD PRICES & CUSTOM WEEKLY CHART BUILDER
# =========================================================
elif st.session_state.step == 3:
    st.subheader("Step 3: Food Prices & Custom Weekly Chart")

    df_foods = get_filtered_foods()
    target_cal, target_prot = calculate_targets()

    if df_foods.empty:
        st.warning("All matching foods were excluded! Go back to Step 2 and keep at least 2 foods.")
        if st.button("⬅️ Back to Step 2"):
            st.session_state.step = 2
            st.rerun()
    else:
        with st.expander("💰 View Available Foods, Timing & Cost Per 10g Protein", expanded=False):
            st.dataframe(
                df_foods[["Food Item", "Best Timing", "Protein (g)", "Calories", "Cost (₹)", "₹ / 10g Protein"]],
                use_container_width=True,
                hide_index=True,
            )

        b1, b2 = st.columns(2)
        with b1:
            if st.button("⚡ Auto-Fill Best Budget Basket (All 7 Days)", use_container_width=True):
                smart_day = auto_fill_day(df_foods, target_prot, target_cal, st.session_state.daily_budget)
                st.session_state.weekly_plan = {day: smart_day.copy() for day in DAYS}
                st.rerun()
        with b2:
            if st.button("🗑️ Clear All Days", use_container_width=True):
                st.session_state.weekly_plan = {day: {} for day in DAYS}
                st.rerun()

        st.markdown("Customize servings per day below (or copy one day across the full week):")
        selected_day = st.selectbox("Select Day to Customize", DAYS)

        current_day_map = st.session_state.weekly_plan.get(selected_day, {})
        updated_day_map = {}

        for _, row in df_foods.iterrows():
            fname = row["Food Item"]
            label = f"{fname} ({row['Best Timing']}) — {row['Protein (g)']}g P | {row['Calories']} kcal | ₹{row['Cost (₹)']}"
            qty = st.number_input(
                label,
                min_value=0,
                max_value=4,
                value=int(current_day_map.get(fname, 0)),
                step=1,
                key=f"{selected_day}_{fname}",
            )
            if qty > 0:
                updated_day_map[fname] = qty

        st.session_state.weekly_plan[selected_day] = updated_day_map

        if st.button(f"📋 Copy {selected_day}'s Selection to All 7 Days", use_container_width=True):
            st.session_state.weekly_plan = {day: updated_day_map.copy() for day in DAYS}
            st.success(f"Copied {selected_day}'s menu to Monday–Sunday!")

        food_lookup = df_foods.set_index("Food Item").to_dict("index")
        day_p = sum(food_lookup[f]["Protein (g)"] * q for f, q in updated_day_map.items() if f in food_lookup)
        day_c = sum(food_lookup[f]["Calories"] * q for f, q in updated_day_map.items() if f in food_lookup)
        day_cost = sum(food_lookup[f]["Cost (₹)"] * q for f, q in updated_day_map.items() if f in food_lookup)

        st.info(
            f"**{selected_day} Totals:** {round(day_p, 1)}g / {target_prot}g Protein | "
            f"{day_c} / {target_cal} kcal | **Cost:** ₹{day_cost} / ₹{st.session_state.daily_budget}"
        )

        col_back, col_next = st.columns(2)
        with col_back:
            if st.button("⬅️ Back", use_container_width=True):
                st.session_state.step = 2
                st.rerun()
        with col_next:
            if st.button("See Final Results ➡️", type="primary", use_container_width=True):
                st.session_state.step = 4
                st.rerun()

# =========================================================
# PAGE 4: FINAL RESULTS & WEEKLY EXPORT
# =========================================================
elif st.session_state.step == 4:
    trainee = st.session_state.trainee_name.strip()
    coach = st.session_state.coach_name.strip()

    header_title = f"Step 4: Weekly Diet Chart for {trainee}" if trainee else "Step 4: Final Weekly Diet & Budget Summary"
    st.subheader(header_title)
    if coach:
        st.caption(f"Prepared by **{coach}** • Goal: **{st.session_state.goal}** • Diet: **{st.session_state.diet_type}**")

    df_foods = get_filtered_foods()
    food_lookup = df_foods.set_index("Food Item").to_dict("index")
    target_cal, target_prot = calculate_targets()

    weekly_rows = []
    total_week_cost = 0
    total_week_protein = 0.0
    total_week_cal = 0

    for day in DAYS:
        day_map = st.session_state.weekly_plan.get(day, {})
        items_str = []
        d_p = 0.0
        d_c = 0
        d_cost = 0

        for fname, qty in day_map.items():
            if fname in food_lookup and qty > 0:
                info = food_lookup[fname]
                items_str.append(f"{fname} x{qty}")
                d_p += info["Protein (g)"] * qty
                d_c += info["Calories"] * qty
                d_cost += info["Cost (₹)"] * qty

        total_week_cost += d_cost
        total_week_protein += d_p
        total_week_cal += d_c

        weekly_rows.append({
            "Day": day,
            "Selected Protein Foods": ", ".join(items_str) if items_str else "No items selected",
            "Protein (g)": round(d_p, 1),
            "Protein kcal": int(d_c),
            "Remaining Staple kcal": max(0, target_cal - int(d_c)),
            "Daily Cost (₹)": int(d_cost),
        })

    results_df = pd.DataFrame(weekly_rows)

    avg_p = round(total_week_protein / 7, 1)
    avg_c = int(total_week_cal / 7)
    avg_cost = int(total_week_cost / 7)

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Avg Daily Protein", f"{avg_p} g", f"Target: {target_prot}g")
    m2.metric("Avg Protein kcal", f"{avg_c} kcal", f"Cap: {target_cal} kcal")
    m3.metric("Avg Daily Spend", f"₹{avg_cost}", f"Budget: ₹{st.session_state.daily_budget}")
    m4.metric("Total Weekly Spend", f"₹{total_week_cost}")

    st.dataframe(results_df, use_container_width=True, hide_index=True)

    st.success(
        "💡 **Daily Meal Completion:** Fill the **Remaining Staple kcal** each day with regular home or mess foods (rotis, rice, sabzi, dal, fruits, and cooking oil)."
    )

    # Build WhatsApp summary text
    title_line = f"🥗 *Weekly Diet Chart{f' for {trainee}' if trainee else ''}*"
    by_line = f"_Prepared by {coach}_ | " if coach else ""
    whatsapp_lines = [
        title_line,
        f"{by_line}Goal: *{st.session_state.goal}* ({st.session_state.diet_type})",
        f"Daily Target: *{target_prot}g Protein* | *{target_cal} kcal* | Weekly Spend: *₹{total_week_cost}*",
        "---",
    ]
    for r in weekly_rows:
        whatsapp_lines.append(
            f"• *{r['Day'][:3]}:* {r['Selected Protein Foods']} ({r['Protein (g)']}g P | ₹{r['Daily Cost (₹)']})"
        )
    whatsapp_lines.append(f"\n_Note: Complete remaining ~{max(0, target_cal - avg_c)} kcal/day with regular roti, rice, sabzi & fruits._")

    whatsapp_text = "\n".join(whatsapp_lines)
    wa_encoded = urllib.parse.quote(whatsapp_text)
    wa_url = f"https://wa.me/?text={wa_encoded}"

    st.link_button("📲 Send Chart Directly via WhatsApp", wa_url, type="primary", use_container_width=True)

    with st.expander("📋 View / Copy Formatted Text"):
        st.code(whatsapp_text, language="text")

    file_prefix = trainee.lower().replace(" ", "_") if trainee else "dieter"
    csv_export = results_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Download 7-Day Weekly Chart (CSV)",
        data=csv_export,
        file_name=f"{file_prefix}_weekly_diet_chart.csv",
        mime="text/csv",
        use_container_width=True,
    )

    col_back, col_restart = st.columns(2)
    with col_back:
        if st.button("⬅️ Edit Weekly Chart", use_container_width=True):
            st.session_state.step = 3
            st.rerun()
    with col_restart:
        if st.button("🔄 New Trainee / Start Over", use_container_width=True):
            st.session_state.step = 1
            st.rerun()

st.divider()
st.caption("⚠️ Educational & general fitness estimation tool only. Nutritional figures are approximate reference values (ICMR-NIN aligned) and retail prices vary by city. Not medical or clinical dietary advice.")
