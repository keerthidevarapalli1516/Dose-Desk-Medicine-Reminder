import pandas as pd
import streamlit as st

# Configure page settings to look like a real web app
st.set_page_config(
    page_title="Dose Desk - Medicine Schedule Reminder",
    page_icon="💊",
    layout="wide",
)

# Custom styling: blue background + clearly separated navigation sidebar
st.markdown(
    """
    <style>
    /* Main blue background */
    .stApp {
        background: linear-gradient(160deg, #1d4ed8 0%, #2563eb 50%, #3b82f6 100%);
    }
    [data-testid="stHeader"] { background: transparent; }

    /* White text on the blue background */
    .stApp h1, .stApp h2, .stApp h3, .stApp h4,
    .stApp p, .stApp li, .stApp hr,
    [data-testid="stWidgetLabel"] p,
    [data-testid="stMetricLabel"] p,
    [data-testid="stMetricValue"],
    [data-testid="stCaptionContainer"] {
        color: #ffffff !important;
    }
    hr { border-color: rgba(255,255,255,0.35) !important; }

    /* Navigation sidebar: darker blue, separated by a divider line */
    [data-testid="stSidebar"] {
        background: #0b2a5b;
        border-right: 3px solid #93c5fd;
    }
    [data-testid="stSidebar"] * { color: #ffffff !important; }

    /* Each navigation item as its own divided box */
    [data-testid="stSidebar"] div[role="radiogroup"] { gap: 0; }
    [data-testid="stSidebar"] div[role="radiogroup"] > label {
        border: 1px solid rgba(147,197,253,0.5);
        border-radius: 8px;
        padding: 10px 14px;
        margin-bottom: 8px;
        background: rgba(255,255,255,0.06);
        width: 100%;
    }
    [data-testid="stSidebar"] div[role="radiogroup"] > label:hover {
        background: rgba(255,255,255,0.18);
    }
    [data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) {
        background: #2563eb;
        border-color: #ffffff;
        font-weight: 700;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Initialize session state to store medicines dynamically
if "medicines" not in st.session_state:
  st.session_state.medicines = [
      {
          "id": 1,
          "name": "Paracetamol",
          "dosage": "500mg",
          "time": "08:00 AM",
          "category": "Pain Relief",
          "notes": "Take after breakfast",
          "status": "Pending",
      },
      {
          "id": 2,
          "name": "Vitamin D3",
          "dosage": "1000IU",
          "time": "01:00 PM",
          "category": "Supplements",
          "notes": "With lunch",
          "status": "Pending",
      },
      {
          "id": 3,
          "name": "Cetirizine",
          "dosage": "10mg",
          "time": "09:00 PM",
          "category": "Allergy",
          "notes": "Before bed",
          "status": "Taken",
      },
  ]

# App Header
st.title("💊 Dose Desk – Medicine Schedule Reminder")
st.markdown(
    "*Your personal assistant to manage medication schedules easily and"
    " securely.*"
)
st.markdown("---")

# Sidebar Navigation
menu = st.sidebar.radio(
    "Navigation Menu",
    ["Dashboard", "Today's Schedule", "Add Medicine", "Category Analytics"],
)

# Calculate Dashboard Statistics
total_meds = len(st.session_state.medicines)
taken_meds = sum(1 for m in st.session_state.medicines if m["status"] == "Taken")
pending_meds = total_meds - taken_meds
completion_pct = int((taken_meds / total_meds) * 100) if total_meds > 0 else 0

# --- 1. DASHBOARD ---
if menu == "Dashboard":
  st.header("📊 Dashboard Overview")

  # Metric Cards
  col1, col2, col3, col4 = st.columns(4)
  col1.metric("Total Medicines", total_meds)
  col2.metric("Taken Today", taken_meds)
  col3.metric("Pending Medicines", pending_meds)
  col4.metric("Completion Rate", f"{completion_pct}%")

  st.markdown("---")
  st.subheader("📋 Quick Preview of All Medicines")

  if st.session_state.medicines:
    df = pd.DataFrame(st.session_state.medicines)
    st.dataframe(
        df[["name", "dosage", "time", "category", "status", "notes"]],
        use_container_width=True,
    )
  else:
    st.info("No medicines added yet. Go to 'Add Medicine' to add some!")

# --- 2. TODAY'S SCHEDULE ---
elif menu == "Today's Schedule":
  st.header("⏰ Today's Schedule & Management")

  # Search and Filter Options
  col_s1, col_s2 = st.columns(2)
  with col_s1:
    search_query = st.text_input(
        "🔍 Search by medicine name...", ""
    ).lower()
  with col_s2:
    filter_category = st.selectbox(
        "Filter by Category",
        [
            "All",
            "Pain Relief",
            "Supplements",
            "Allergy",
            "Antibiotic",
            "Other",
        ],
    )

  # Filter Logic
  filtered_meds = st.session_state.medicines
  if search_query:
    filtered_meds = [
        m for m in filtered_meds if search_query in m["name"].lower()
    ]
  if filter_category != "All":
    filtered_meds = [
        m for m in filtered_meds if m["category"] == filter_category
    ]

  st.markdown("---")

  if not filtered_meds:
    st.warning("No medicines found matching your criteria.")
  else:
    for med in filtered_meds:
      with st.container():
        col1, col2, col3, col4 = st.columns([2, 2, 2, 2])
        with col1:
          st.markdown(f"**{med['name']}** ({med['dosage']})")
          st.caption(f"Notes: {med['notes']}")
        with col2:
          st.text(f"🕒 Time: {med['time']}")
          st.caption(f"Category: {med['category']}")
        with col3:
          if med["status"] == "Taken":
            st.success("Status: Taken ✅")
          else:
            st.warning("Status: Pending ⏰ (Overdue)")
        with col4:
          if med["status"] != "Taken":
            if st.button("Mark Taken", key=f"taken_{med['id']}"):
              med["status"] = "Taken"
              st.rerun()
          if st.button("Delete", key=f"del_{med['id']}"):
            st.session_state.medicines = [
                m for m in st.session_state.medicines if m["id"] != med["id"]
            ]
            st.rerun()
        st.markdown("---")

# --- 3. ADD MEDICINE ---
elif menu == "Add Medicine":
  st.header("➕ Add New Medicine")

  with st.form("add_medicine_form"):
    med_name = st.text_input("Medicine Name")
    dosage = st.text_input("Dosage (e.g., 500mg, 1 tablet)")
    time_val = st.time_input("Scheduled Time")
    category = st.selectbox(
        "Category", ["Pain Relief", "Supplements", "Allergy", "Antibiotic", "Other"]
    )
    notes = st.text_area("Notes / Instructions (e.g., Take after food)")

    submitted = st.form_submit_button("Save Medicine")

    if submitted:
      if med_name.strip() == "":
        st.error("Please enter a medicine name.")
      else:
        new_id = (
            max([m["id"] for m in st.session_state.medicines], default=0) + 1
        )
        new_med = {
            "id": new_id,
            "name": med_name,
            "dosage": dosage,
            "time": time_val.strftime("%I:%M %p"),
            "category": category,
            "notes": notes,
            "status": "Pending",
        }
        st.session_state.medicines.append(new_med)
        st.success(
            f"Successfully added **{med_name}** to your Dose Desk schedule!"
        )

# --- 4. CATEGORY ANALYTICS ---
elif menu == "Category Analytics":
  st.header("📈 Category-Wise Distribution Chart")

  if st.session_state.medicines:
    df = pd.DataFrame(st.session_state.medicines)
    category_counts = df["category"].value_counts()
    st.bar_chart(category_counts)
    st.caption("This chart displays the breakdown of your medicine types.")
  else:
    st.info("No data available to display chart. Add some medicines first!")