import streamlit as st
import joblib
import pandas as pd

model = joblib.load("attendance_model.pkl")

st.set_page_config(page_title="AttendSense", page_icon="📊", layout="wide")

st.title("AttendSense")
st.write("Smart Attendance Risk Planner using ML")

st.sidebar.header("Settings")

target_percentage = st.sidebar.number_input(
    "Target Attendance %",
    min_value=1,
    max_value=100,
    value=75
)

weeks_remaining = st.sidebar.number_input(
    "Weeks Remaining in Semester",
    min_value=0,
    max_value=30,
    value=8
)

uploaded_file = st.sidebar.file_uploader("Load saved attendance CSV", type=["csv"])

subjects_data = []

if uploaded_file:
    loaded_df = pd.read_csv(uploaded_file)
    st.success("Saved attendance data loaded!")
else:
    loaded_df = None

num_subjects = st.sidebar.number_input(
    "Number of Subjects",
    min_value=1,
    max_value=10,
    value=5 if loaded_df is None else len(loaded_df)
)

st.subheader("Enter Attendance Details")

for i in range(num_subjects):
    default_subject = f"Subject {i + 1}"
    default_total = 30
    default_attended = 22
    default_weekly = 4

    if loaded_df is not None and i < len(loaded_df):
        default_subject = loaded_df.loc[i, "Subject"]
        default_total = int(loaded_df.loc[i, "Total Classes"])
        default_attended = int(loaded_df.loc[i, "Attended"])
        default_weekly = int(loaded_df.loc[i, "Classes Per Week"])

    with st.expander(f"{default_subject}", expanded=True):
        subject = st.text_input(
            "Subject Name",
            value=default_subject,
            key=f"subject_{i}"
        )

        col1, col2, col3 = st.columns(3)

        with col1:
            total_classes = st.number_input(
                "Total Classes Held",
                min_value=1,
                value=default_total,
                key=f"total_{i}"
            )

        with col2:
            attended_classes = st.number_input(
                "Classes Attended",
                min_value=0,
                max_value=int(total_classes),
                value=min(default_attended, int(total_classes)),
                key=f"attended_{i}"
            )

        with col3:
            classes_per_week = st.number_input(
                "Classes Per Week",
                min_value=0,
                max_value=20,
                value=default_weekly,
                key=f"weekly_{i}"
            )

        attendance_percentage = (attended_classes / total_classes) * 100

        input_data = pd.DataFrame([[
            total_classes,
            attended_classes,
            target_percentage,
            attendance_percentage
        ]], columns=[
            "total_classes",
            "attended_classes",
            "target_percentage",
            "attendance_percentage"
        ])

        risk = model.predict(input_data)[0]

        # safe skips
        safe_skips = 0
        temp_total = total_classes
        temp_attended = attended_classes

        while True:
            new_percentage = (temp_attended / (temp_total + 1)) * 100
            if new_percentage >= target_percentage:
                safe_skips += 1
                temp_total += 1
            else:
                break

        # classes needed to recover
        classes_needed = 0
        temp_total = total_classes
        temp_attended = attended_classes

        while (temp_attended / temp_total) * 100 < target_percentage:
            temp_total += 1
            temp_attended += 1
            classes_needed += 1

        # semester projection
        future_classes = classes_per_week * weeks_remaining
        projected_total = total_classes + future_classes
        projected_attended = attended_classes + future_classes
        projected_percentage = (projected_attended / projected_total) * 100

        # required future attendance
        required_future_attendance = max(
            0,
            int((target_percentage / 100 * projected_total) - attended_classes)
        )

        subjects_data.append({
            "Subject": subject,
            "Total Classes": total_classes,
            "Attended": attended_classes,
            "Classes Per Week": classes_per_week,
            "Attendance %": round(attendance_percentage, 2),
            "Risk": risk,
            "Safe Skips": safe_skips,
            "Classes Needed": classes_needed,
            "Future Classes": future_classes,
            "Projected Attendance %": round(projected_percentage, 2),
            "Required Future Attendance": required_future_attendance
        })

if st.button("Generate Attendance Report"):
    df = pd.DataFrame(subjects_data)

    st.subheader("Dashboard Overview")

    overall_attended = df["Attended"].sum()
    overall_total = df["Total Classes"].sum()
    overall_percentage = (overall_attended / overall_total) * 100

    lowest_subject = df.loc[df["Attendance %"].idxmin(), "Subject"]
    best_subject = df.loc[df["Attendance %"].idxmax(), "Subject"]
    critical_count = len(df[df["Risk"] == "Critical"])

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Overall Attendance", f"{overall_percentage:.2f}%")
    col2.metric("Lowest Subject", lowest_subject)
    col3.metric("Best Subject", best_subject)
    col4.metric("Critical Subjects", critical_count)

    st.subheader("Attendance Table")
    st.dataframe(df, use_container_width=True)

    st.subheader("Attendance Chart")
    st.bar_chart(df.set_index("Subject")["Attendance %"])

    st.subheader("Projected End-Sem Attendance")
    st.bar_chart(df.set_index("Subject")["Projected Attendance %"])

    st.subheader("Subject-wise Advice")

    for _, row in df.iterrows():
        st.markdown(f"### {row['Subject']}")
        st.write(f"Current Attendance: **{row['Attendance %']}%**")
        st.write(f"Risk Level: **{row['Risk']}**")
        st.write(f"Projected Attendance if all future classes are attended: **{row['Projected Attendance %']}%**")

        st.progress(min(row["Attendance %"] / 100, 1.0))

        if row["Risk"] == "Safe":
            st.success(f"You can skip around {row['Safe Skips']} class(es) without falling below target.")
        elif row["Risk"] == "Warning":
            st.warning("You are close to the target. Avoid unnecessary bunks.")
        else:
            st.error(f"You need to attend at least {row['Classes Needed']} more class(es) continuously to recover.")

        if row["Required Future Attendance"] > row["Future Classes"]:
            st.error("Even attending all remaining projected classes may not reach the target.")
        else:
            st.info(
                f"To stay near {target_percentage}%, attend at least "
                f"{row['Required Future Attendance']} out of {row['Future Classes']} upcoming classes."
            )

    csv = df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download Attendance Report CSV",
        data=csv,
        file_name="attendance_report.csv",
        mime="text/csv"
    )