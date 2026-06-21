import pandas as pd
import numpy as np

data = []

for total_classes in range(10, 101):
    for attended_classes in range(0, total_classes + 1):
        for target_percentage in [65, 70, 75, 80]:
            attendance_percentage = (attended_classes / total_classes) * 100

            if attendance_percentage >= target_percentage + 5:
                risk = "Safe"
            elif attendance_percentage >= target_percentage:
                risk = "Warning"
            else:
                risk = "Critical"

            data.append([
                total_classes,
                attended_classes,
                target_percentage,
                attendance_percentage,
                risk
            ])

df = pd.DataFrame(data, columns=[
    "total_classes",
    "attended_classes",
    "target_percentage",
    "attendance_percentage",
    "risk"
])

df.to_csv("attendance_data.csv", index=False)

print("Dataset created successfully!")
print(df.head())