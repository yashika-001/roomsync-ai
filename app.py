import streamlit as st
import pandas as pd

st.set_page_config(page_title="RoomSync AI | PG & Hostel Operations", page_icon="🏢", layout="wide")

# Initialize sample PG bed & resident data
if "residents" not in st.session_state:
    st.session_state.residents = [
        {"Name": "Riya Sharma", "Room": "101", "Sleep": 23, "Study": "Silent", "Cleanliness": 5, "AC": "Moderate", "Dinner": "Confirmed In"},
        {"Name": "Ananya Verma", "Room": "102", "Sleep": 2, "Study": "Music/Group", "Cleanliness": 3, "AC": "Cold", "Dinner": "Opted Out"},
        {"Name": "Sneha Gupta", "Room": "103", "Sleep": 22, "Study": "Silent", "Cleanliness": 4, "AC": "Minimal", "Dinner": "Confirmed In"},
        {"Name": "Kavya Nair", "Room": "104", "Sleep": 1, "Study": "Night Owl", "Cleanliness": 4, "AC": "Cold", "Dinner": "Pending"},
        {"Name": "Pooja Singh", "Room": "105", "Sleep": 23, "Study": "Silent", "Cleanliness": 5, "AC": "Moderate", "Dinner": "Confirmed In"},
        {"Name": "Meera Joshi", "Room": "106", "Sleep": 24, "Study": "Silent", "Cleanliness": 4, "AC": "Moderate", "Dinner": "Pending"},
    ]

# Sidebar Navigation
st.sidebar.title("🏢 RoomSync AI")
st.sidebar.caption("AI-Powered SaaS / PropTech for PGs & Hostels")
view = st.sidebar.radio("Select Portal:", [
    "1. Student Dashboard (Quiz & MealSync)",
    "2. Owner Dashboard & RoomSync Match",
    "3. Mess Dashboard & Mess Insights"
])

# ---------------------------------------------------------
# 1. STUDENT DASHBOARD
# ---------------------------------------------------------
if view == "1. Student Dashboard (Quiz & MealSync)":
    st.title("🎓 Student Dashboard")
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("🍽️ MealSync — Daily Dinner Poll")
        st.info("Confirm dinner attendance before 7:00 PM to help reduce mess food wastage.")
        student = st.selectbox("Logged in as:", [r["Name"] for r in st.session_state.residents])
        status = st.radio("Dinner Attendance Tonight:", ["Confirmed In", "Opted Out"], horizontal=True)
        
        if st.button("Submit MealSync Response", type="primary"):
            for r in st.session_state.residents:
                if r["Name"] == student:
                    r["Dinner"] = status
            st.success(f"MealSync updated: {student} is '{status}' for dinner.")

    with col2:
        st.subheader("📝 Lifestyle Compatibility Questionnaire")
        with st.form("quiz_form"):
            name = st.text_input("Student Name", placeholder="e.g., Tanvi Mehta")
            sleep = st.slider("Usual Sleep Time (22 = 10 PM, 26 = 2 AM)", 21, 27, 23)
            study = st.selectbox("Study Habit", ["Silent", "Music/Group", "Night Owl"])
            clean = st.slider("Cleanliness Preference (1–5)", 1, 5, 4)
            ac = st.selectbox("AC / Cooling Preference", ["Minimal", "Moderate", "Cold"])
            submit = st.form_submit_button("Save Lifestyle Profile")

            if submit and name:
                st.session_state.residents.append({
                    "Name": name,
                    "Room": "Unallocated",
                    "Sleep": sleep if sleep <= 24 else sleep - 24,
                    "Study": study,
                    "Cleanliness": clean,
                    "AC": ac,
                    "Dinner": "Pending"
                })
                st.success(f"Profile saved for {name}! Check RoomSync Match in the Owner Dashboard.")

# ---------------------------------------------------------
# 2. OWNER DASHBOARD & ROOMSYNC MATCH
# ---------------------------------------------------------
elif view == "2. Owner Dashboard & RoomSync Match":
    st.title("🔑 Owner Dashboard & RoomSync Match")
    df = pd.DataFrame(st.session_state.residents)

    # Top Occupancy & SaaS Metrics
    total_beds = 100
    occupied_beds = 88
    c1, c2, c3 = st.columns(3)
    c1.metric("Total PG Capacity", f"{total_beds} Beds")
    c2.metric("Current Occupancy", f"{occupied_beds} Beds (88%)")
    c3.metric("Monthly SaaS Fee (₹25/bed)", f"₹{occupied_beds * 25:,}/mo")

    st.divider()
    st.subheader("🤝 RoomSync Match — Weighted Compatibility Scoring")
    st.caption("Algorithm weights: Sleep Schedule (35%), Cleanliness (30%), Study Habits (20%), AC Preference (15%).")

    target_name = st.selectbox("Select Resident for Room Allocation:", df["Name"].tolist())
    target = df[df["Name"] == target_name].iloc[0]

    def calc_score(row):
        if row["Name"] == target["Name"]:
            return -1
        s1 = target["Sleep"] if target["Sleep"] >= 12 else target["Sleep"] + 24
        s2 = row["Sleep"] if row["Sleep"] >= 12 else row["Sleep"] + 24
        sleep_s = max(0, 100 - abs(s1 - s2) * 20)
        clean_s = max(0, 100 - abs(target["Cleanliness"] - row["Cleanliness"]) * 25)
        study_s = 100 if target["Study"] == row["Study"] else 40
        ac_s = 100 if target["AC"] == row["AC"] else 50
        return round(0.35 * sleep_s + 0.30 * clean_s + 0.20 * study_s + 0.15 * ac_s, 1)

    df["Compatibility Score (%)"] = df.apply(calc_score, axis=1)
    ranked = df[df["Compatibility Score (%)"] >= 0].sort_values(by="Compatibility Score (%)", ascending=False)

    top = ranked.iloc[0]
    st.success(f"✅ Recommended Roommate for **{target_name}**: **{top['Name']}** (Room {top['Room']}) — **{top['Compatibility Score (%)']}% Match**")
    st.dataframe(ranked[["Name", "Room", "Compatibility Score (%)", "Sleep", "Study", "Cleanliness", "AC"]], use_container_width=True)

# ---------------------------------------------------------
# 3. MESS DASHBOARD & MESS INSIGHTS
# ---------------------------------------------------------
elif view == "3. Mess Dashboard & Mess Insights":
    st.title("🍲 Mess Dashboard & Mess Insights")
    df = pd.DataFrame(st.session_state.residents)

    confirmed = (df["Dinner"] == "Confirmed In").sum()
    opted_out = (df["Dinner"] == "Opted Out").sum()
    pending = (df["Dinner"] == "Pending").sum()

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Confirmed Eating In", f"{confirmed} Students")
    m2.metric("Opted Out", f"{opted_out} Students")
    m3.metric("Pending Responses", f"{pending} Students")
    m4.metric("Recommended Prep Count", f"{confirmed + pending} Plates", f"-{opted_out} plates saved")

    st.divider()
    col_a, col_b = st.columns(2)

    with col_a:
        st.subheader("📋 Live MealSync Status")
        st.dataframe(df[["Name", "Room", "Dinner"]], use_container_width=True)

    with col_b:
        st.subheader("📈 Mess Insights — 7-Day Demand Trend")
        trend_data = pd.DataFrame({
            "Day": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
            "Total Occupancy": [88, 88, 88, 88, 88, 88, 88],
            "Confirmed Headcount": [80, 78, 82, 76, 65, 58, 72]
        }).set_index("Day")
        st.line_chart(trend_data)
