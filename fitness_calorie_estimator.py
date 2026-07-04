from datetime import datetime, timedelta
import json
import os
import matplotlib.pyplot as plt


class CalorieEstimator:
    def __init__(self):
        self.activities = {
            'walking_slow': {'name': 'Walking (slow pace)', 'met': 3.0},
            'walking_fast': {'name': 'Walking (fast pace)', 'met': 4.5},
            'running_light': {'name': 'Running (light)', 'met': 6.0},
            'running_moderate': {'name': 'Running (moderate)', 'met': 8.0},
            'cycling_leisure': {'name': 'Cycling (leisure)', 'met': 4.0},
            'cycling_moderate': {'name': 'Cycling (moderate)', 'met': 6.8},
            'swimming': {'name': 'Swimming', 'met': 6.0},
            'weightlifting': {'name': 'Weight lifting', 'met': 3.0},
            'yoga': {'name': 'Yoga', 'met': 2.5},
            'dancing': {'name': 'Dancing', 'met': 4.8},
            'hiking': {'name': 'Hiking', 'met': 6.0},
            'basketball': {'name': 'Basketball', 'met': 6.5},
            'tennis': {'name': 'Tennis', 'met': 5.0},
            'soccer': {'name': 'Soccer', 'met': 7.0}
        }

        self.daily_log = {}
        self.data_file = "fitness_data.json"
        self.load_data()

    def calculate_calories(self, activity_key, duration_minutes, weight_kg):
        if activity_key not in self.activities:
            return 0

        met_value = self.activities[activity_key]['met']
        hours = duration_minutes / 60.0
        calories = met_value * weight_kg * hours

        return round(calories, 1)

    def add_activity(self, date, activity_key, duration_minutes, weight_kg):
        if date not in self.daily_log:
            self.daily_log[date] = []

        calories = self.calculate_calories(
            activity_key,
            duration_minutes,
            weight_kg
        )

        activity_entry = {
            'activity': activity_key,
            'activity_name': self.activities[activity_key]['name'],
            'duration': duration_minutes,
            'calories': calories,
            'weight': weight_kg
        }

        self.daily_log[date].append(activity_entry)
        self.save_data()

        return calories

    def get_daily_total(self, date):
        if date not in self.daily_log:
            return 0

        return sum(entry['calories'] for entry in self.daily_log[date])

    def get_weekly_summary(self, end_date):
        weekly_data = {}

        current_date = datetime.strptime(end_date, "%Y-%m-%d")

        for i in range(7):
            date_str = (current_date - timedelta(days=i)).strftime("%Y-%m-%d")
            weekly_data[date_str] = self.get_daily_total(date_str)

        return weekly_data

    def suggest_daily_goal(self, weight_kg, activity_level="moderate"):
        base_goals = {
            "light": weight_kg * 3,
            "moderate": weight_kg * 5,
            "active": weight_kg * 7
        }

        return round(base_goals.get(activity_level, base_goals["moderate"]))

    def get_activity_breakdown(self, date):
        if date not in self.daily_log:
            return {}

        breakdown = {}

        for entry in self.daily_log[date]:
            activity_name = entry["activity_name"]
            breakdown[activity_name] = breakdown.get(
                activity_name, 0
            ) + entry["calories"]

        return breakdown

    def create_daily_chart(self, date):
        breakdown = self.get_activity_breakdown(date)

        if not breakdown:
            print(f"No activities recorded for {date}")
            return

        activities = list(breakdown.keys())
        calories = list(breakdown.values())

        plt.figure(figsize=(10, 6))
        bars = plt.bar(activities, calories)

        plt.title(
            f"Calories Burned by Activity - {date}",
            fontsize=16,
            fontweight="bold"
        )
        plt.xlabel("Activities")
        plt.ylabel("Calories Burned")

        plt.xticks(rotation=45, ha="right")

        for bar, calorie in zip(bars, calories):
            plt.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + 5,
                f"{calorie:.0f}",
                ha="center"
            )

        plt.grid(axis="y", alpha=0.3)

        total_calories = sum(calories)

        plt.suptitle(
            f"Total: {total_calories:.0f} calories",
            y=0.02,
            fontsize=10
        )

        plt.tight_layout()
        plt.show()

    def create_weekly_chart(self, end_date):
        weekly_data = self.get_weekly_summary(end_date)

        sorted_dates = sorted(weekly_data.keys())

        dates = [
            datetime.strptime(date, "%Y-%m-%d").strftime("%m/%d")
            for date in sorted_dates
        ]

        calories = [weekly_data[date] for date in sorted_dates]

        plt.figure(figsize=(12, 6))
        bars = plt.bar(dates, calories, alpha=0.7)

        plt.title(
            "Weekly Calorie Burn Summary",
            fontsize=16,
            fontweight="bold"
        )

        plt.xlabel("Date")
        plt.ylabel("Total Calories Burned")

        for bar, calorie in zip(bars, calories):
            if calorie > 0:
                plt.text(
                    bar.get_x() + bar.get_width() / 2,
                    bar.get_height() + 10,
                    f"{calorie:.0f}",
                    ha="center"
                )

        plt.grid(axis="y", alpha=0.3)

        weekly_total = sum(calories)
        daily_avg = weekly_total / 7

        plt.suptitle(
            f"Weekly Total: {weekly_total:.0f} calories | "
            f"Daily Average: {daily_avg:.0f} calories",
            y=0.02,
            fontsize=10
        )

        plt.tight_layout()
        plt.show()

    def create_pie_chart(self, date):
        breakdown = self.get_activity_breakdown(date)

        if not breakdown:
            print(f"No data for {date}")
            return

        labels = list(breakdown.keys())
        sizes = list(breakdown.values())

        explode = [0.1] + [0] * (len(labels) - 1)

        fig, ax = plt.subplots(
            figsize=(8, 6),
            subplot_kw=dict(aspect="equal")
        )

        ax.pie(
            sizes,
            explode=explode,
            labels=labels,
            autopct="%1.1f%%",
            shadow=True,
            startangle=140
        )

        plt.title(
            f"Calories Burned Breakdown - {date}",
            fontsize=14,
            fontweight="bold"
        )

        plt.show()

    def save_data(self):
        try:
            with open(self.data_file, "w") as f:
                json.dump(self.daily_log, f, indent=2)

        except Exception as e:
            print(f"Error saving data: {e}")

    def load_data(self):
        try:
            if os.path.exists(self.data_file):
                with open(self.data_file, "r") as f:
                    self.daily_log = json.load(f)

        except Exception as e:
            print(f"Error loading data: {e}")
            self.daily_log = {}

    def display_activities(self):
        print("\nAvailable Activities:")
        print("-" * 40)

        for key, info in self.activities.items():
            print(f"{key}: {info['name']} (MET: {info['met']})")

    def get_user_stats(self):
        total_days = len(self.daily_log)

        total_activities = sum(
            len(activities)
            for activities in self.daily_log.values()
        )

        total_calories = sum(
            self.get_daily_total(date)
            for date in self.daily_log.keys()
        )

        return {
            "total_days": total_days,
            "total_activities": total_activities,
            "total_calories": round(total_calories),
            "avg_daily_calories": round(
                total_calories / max(total_days, 1)
            )
        }


def main():
    estimator = CalorieEstimator()

    while True:
        print("\n=== FITNESS CALORIE ESTIMATOR ===")
        print("1. Add Activity")
        print("2. View Daily Summary")
        print("3. View Weekly Chart")
        print("4. View Daily Activity Chart")
        print("5. Get Daily Goal Suggestion")
        print("6. View Available Activities")
        print("7. View Your Stats")
        print("8. Exit")
        print("9. View Daily Pie Chart")

        choice = input("\nEnter your choice (1-9): ").strip()

        if choice == "1":
            try:
                date = input(
                    "Enter date (YYYY-MM-DD) or press Enter for today: "
                ).strip()

                if not date:
                    date = datetime.now().strftime("%Y-%m-%d")

                estimator.display_activities()

                activity = input(
                    "\nEnter activity key: "
                ).strip().lower()

                if activity not in estimator.activities:
                    print("Invalid activity key!")
                    continue

                duration = float(
                    input("Enter duration in minutes: ")
                )

                weight = float(
                    input("Enter your weight in kg: ")
                )

                calories = estimator.add_activity(
                    date,
                    activity,
                    duration,
                    weight
                )

                print(
                    f"\nActivity added! Calories burned: {calories}"
                )

            except ValueError:
                print("Invalid input! Please enter valid numbers.")

        elif choice == "2":
            date = input(
                "Enter date (YYYY-MM-DD) or press Enter for today: "
            ).strip()

            if not date:
                date = datetime.now().strftime("%Y-%m-%d")

            total = estimator.get_daily_total(date)
            breakdown = estimator.get_activity_breakdown(date)

            print(f"\nDaily Summary for {date}")
            print("-" * 30)
            print(f"Total Calories Burned: {total}")

            if breakdown:
                print("\nActivity Breakdown:")
                for activity, cals in breakdown.items():
                    print(f"{activity}: {cals} calories")
            else:
                print("No activities recorded.")

        elif choice == "3":
            date = input(
                "Enter end date (YYYY-MM-DD) or press Enter for today: "
            ).strip()

            if not date:
                date = datetime.now().strftime("%Y-%m-%d")

            estimator.create_weekly_chart(date)

        elif choice == "4":
            date = input(
                "Enter date (YYYY-MM-DD) or press Enter for today: "
            ).strip()

            if not date:
                date = datetime.now().strftime("%Y-%m-%d")

            estimator.create_daily_chart(date)

        elif choice == "5":
            try:
                weight = float(
                    input("Enter your weight in kg: ")
                )

                print("\nActivity Levels:")
                print("1. Light")
                print("2. Moderate")
                print("3. Active")

                level_choice = input(
                    "Choose activity level (1-3): "
                ).strip()

                levels = {
                    "1": "light",
                    "2": "moderate",
                    "3": "active"
                }

                goal = estimator.suggest_daily_goal(
                    weight,
                    levels.get(level_choice, "moderate")
                )

                print(
                    f"\nSuggested daily calorie burn goal: "
                    f"{goal} calories"
                )

            except ValueError:
                print("Invalid weight entered!")

        elif choice == "6":
            estimator.display_activities()

        elif choice == "7":
            stats = estimator.get_user_stats()

            print("\nYour Fitness Stats:")
            print("-" * 20)
            print(f"Days with activities: {stats['total_days']}")
            print(f"Total activities logged: {stats['total_activities']}")
            print(f"Total calories burned: {stats['total_calories']}")
            print(f"Average daily calories: {stats['avg_daily_calories']}")

        elif choice == "8":
            print("Thanks for using the Fitness Calorie Estimator!")
            break

        elif choice == "9":
            date = input(
                "Enter date (YYYY-MM-DD) or press Enter for today: "
            ).strip()

            if not date:
                date = datetime.now().strftime("%Y-%m-%d")

            estimator.create_pie_chart(date)

        else:
            print("Invalid choice! Please enter a number from 1 to 9.")


if __name__ == "__main__":
    main()
    