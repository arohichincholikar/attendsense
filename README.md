# AttendSense

AttendSense is a machine learning-powered attendance planning system designed to help students monitor attendance, predict risk levels, and plan safe absences.

## Features

- Multi-subject attendance tracking
- Attendance risk classification (Safe / Warning / Critical)
- Safe bunk calculation
- Attendance recovery planning
- Semester attendance projection
- Interactive Streamlit dashboard
- CSV report export

## Tech Stack

- Python
- Pandas
- Scikit-learn
- Streamlit
- Joblib

## Machine Learning

A Decision Tree Classifier is trained on attendance scenarios to classify attendance status based on:

- Total Classes
- Classes Attended
- Target Attendance Percentage
- Current Attendance Percentage

## Future Improvements

- Timetable image upload
- OCR-based subject extraction
- Automated class frequency detection
- Attendance forecasting from historical data