import calendar
import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import geocoder
import matplotlib.pyplot as plt
from astral import LocationInfo
from astral.sun import sun

coordinates = geocoder.ip("me")
if not coordinates or not coordinates.latlng:
    raise RuntimeError("Could not determine your location from IP.")

timezone_name = (coordinates.json or {}).get("raw", {}).get("timezone") or "UTC"
latitude = coordinates.latlng[0]
longitude = coordinates.latlng[1]

year = datetime.date.today().year
month_text = input("Which month should be graphed? (for example, April or 4): ").strip()

if month_text.isdigit():
    month_number = int(month_text)
    if not 1 <= month_number <= 12:
        raise ValueError("Please enter a month number from 1 to 12.")
else:
    month_number = 0
    for candidate_number, candidate_name in enumerate(calendar.month_name):
        if candidate_name and candidate_name.lower() == month_text.lower():
            month_number = candidate_number
            break
    if month_number == 0:
        raise ValueError("Please enter a month name like 'April' or a number from 1 to 12.")

month_name = calendar.month_name[month_number]
days_in_month = calendar.monthrange(year, month_number)[1]

location = LocationInfo("Current Location", coordinates.country or "", timezone_name, latitude, longitude)
observer = location.observer
tzinfo = ZoneInfo(timezone_name)

times_by_day: dict[int, tuple[float, float]] = {}

for day in range(1, days_in_month + 1):
    current_date = datetime.date(year, month_number, day)
    sun_times = sun(observer, date=current_date, tzinfo=tzinfo)
    sunrise_time = sun_times["sunrise"]
    sunset_time = sun_times["sunset"]

    sunrise_hour = sunrise_time.hour + (sunrise_time.minute / 60) + (sunrise_time.second / 3600)
    sunset_hour = sunset_time.hour + (sunset_time.minute / 60) + (sunset_time.second / 3600)
    times_by_day[day] = (sunrise_hour, sunset_hour)

figure, axis = plt.subplots(figsize=(9, 11))
axis.set_title(f"{month_name} Day Cycles", fontsize=16, pad=14)

for day in range(1, days_in_month + 1):
    sunrise_hour, sunset_hour = times_by_day[day]
    axis.broken_barh([(0, sunrise_hour)], (day - 0.35, 0.7), facecolors="#111111")
    axis.broken_barh([(sunrise_hour, sunset_hour - sunrise_hour)], (day - 0.35, 0.7), facecolors="#f4b400")
    axis.broken_barh([(sunset_hour, 24 - sunset_hour)], (day - 0.35, 0.7), facecolors="#000000")

axis.set_xlim(0, 24)
axis.set_ylim(0.5, days_in_month + 0.5)
axis.set_xticks([0, 4, 8, 12, 16, 20, 24])
axis.set_xticklabels(["12am", "4am", "8am", "12pm", "4pm", "8pm", "12am"])
axis.set_yticks(range(1, days_in_month + 1, 2))
axis.set_xlabel("Time", fontsize=14)
axis.set_ylabel("Date", fontsize=14)
axis.grid(axis="x", color="#c8c8c8", linestyle="-", linewidth=0.8, alpha=0.7)
axis.invert_yaxis()

figure.tight_layout(rect=(0, 0, 1, 0.95))
output_path = Path(f"{month_name.lower()}_day_cycles.png")
figure.savefig(output_path, dpi=150, bbox_inches="tight")
plt.close(figure)

print(f"Saved chart to {output_path.resolve()}")