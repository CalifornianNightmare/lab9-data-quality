from datetime import datetime
from pathlib import Path
import os
import sqlite3
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


class DataQualityFramework:
    def __init__(self, db_path="employees.db", reference_path=None):
        self.db_path = str(db_path)
        self.reference_path = str(reference_path) if reference_path else None
        self.metrics = {}
        self.alerts = []
        self.data = None

    def load_data(self):
        if not Path(self.db_path).exists():
            raise FileNotFoundError(
                f"Database not found: {self.db_path}. Run Laboratory 8 first."
            )
        with sqlite3.connect(self.db_path) as conn:
            self.data = pd.read_sql("SELECT * FROM employees", conn)
        if self.data.empty:
            raise ValueError("The employees table contains no records.")
        return self.data

    def _require_data(self):
        if self.data is None:
            self.load_data()

    def check_completeness(self):
        self._require_data()
        total_rows = len(self.data)
        result = {}
        for column in self.data.columns:
            non_null = int(self.data[column].notna().sum())
            percent = non_null / total_rows * 100
            result[column] = {
                "completeness_percent": percent,
                "missing_count": total_rows - non_null,
                "status": "PASS" if percent >= 95 else "FAIL",
            }
            if percent < 95:
                self.alerts.append(
                    f"Column {column} has only {percent:.1f}% complete values"
                )
        self.metrics["completeness"] = result
        return result

    def check_accuracy(self):
        self._require_data()
        result = {}
        checks = {
            "age": self.data["age"].between(18, 70),
            "salary": self.data["salary"] > 0,
            "department": self.data["department"].isin(["IT", "HR", "Finance"]),
        }
        for field, valid in checks.items():
            valid_count = int(valid.sum())
            percent = valid_count / len(self.data) * 100
            result[field] = {
                "accuracy_percent": percent,
                "invalid_count": len(self.data) - valid_count,
                "status": "PASS" if percent >= 98 else "FAIL",
            }
            if result[field]["status"] == "FAIL":
                self.alerts.append(
                    f"Field {field} has {100 - percent:.1f}% invalid values"
                )
        self.metrics["accuracy"] = result
        return result

    def check_consistency(self):
        self._require_data()
        negative_experience = int((self.data["experience_years"] < 0).sum())
        errors = 0
        for _, row in self.data.iterrows():
            salary = row["salary"]
            category = row["salary_category"]
            expected = (
                "Низкая" if salary < 50000
                else "Средняя" if salary < 60000
                else "Высокая"
            )
            if category != expected:
                errors += 1

        result = {
            "experience": {
                "negative_count": negative_experience,
                "status": "PASS" if negative_experience == 0 else "FAIL",
            },
            "salary_categories": {
                "inconsistency_count": errors,
                "status": "PASS" if errors == 0 else "FAIL",
            },
        }
        if negative_experience:
            self.alerts.append(
                f"Found {negative_experience} records with negative experience"
            )
        if errors:
            self.alerts.append(
                f"Found {errors} inconsistent salary categories"
            )
        self.metrics["consistency"] = result
        return result

    def detect_data_drift(self, reference_data=None):
        self._require_data()
        if reference_data is None and self.reference_path:
            ref_path = Path(self.reference_path)
            if ref_path.exists():
                reference_data = pd.read_csv(ref_path)
        if reference_data is None:
            # Laboratory demonstration fallback: current data as reference.
            reference_data = self.data

        result = {}
        current_mean = float(self.data["age"].mean())
        reference_mean = float(reference_data["age"].mean())
        age_drift = abs(current_mean - reference_mean)
        result["age"] = {
            "current_mean": current_mean,
            "reference_mean": reference_mean,
            "drift_amount": age_drift,
            "status": "PASS" if age_drift < 5 else "FAIL",
        }

        current_salary = float(self.data["salary"].mean())
        reference_salary = float(reference_data["salary"].mean())
        salary_drift = abs(current_salary - reference_salary)
        result["salary"] = {
            "current_mean": current_salary,
            "reference_mean": reference_salary,
            "drift_amount": salary_drift,
            "status": "PASS" if salary_drift < 10000 else "FAIL",
        }

        current_dist = self.data["department"].value_counts(normalize=True)
        reference_dist = reference_data["department"].value_counts(normalize=True)
        departments = set(current_dist.index) | set(reference_dist.index)
        dept_drift = sum(
            abs(float(current_dist.get(dept, 0)) -
                float(reference_dist.get(dept, 0)))
            for dept in departments
        )
        result["department_distribution"] = {
            "drift_amount": dept_drift,
            "status": "PASS" if dept_drift < 0.3 else "FAIL",
        }

        for field, values in result.items():
            if values["status"] == "FAIL":
                self.alerts.append(
                    f"Data drift detected in {field}: "
                    f"{values['drift_amount']:.2f}"
                )
        self.metrics["drift"] = result
        return result

    def generate_report(self):
        self.metrics = {}
        self.alerts = []
        self._require_data()
        self.check_completeness()
        self.check_accuracy()
        self.check_consistency()
        self.detect_data_drift()

        all_checks = [
            metric
            for group in self.metrics.values()
            for metric in group.values()
        ]
        total = len(all_checks)
        passed = sum(item.get("status") == "PASS" for item in all_checks)
        score = passed / total * 100 if total else 0.0

        return {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "overall_score": score,
            "total_checks": total,
            "passed_checks": passed,
            "failed_checks": total - passed,
            "alerts": list(self.alerts),
            "metrics": self.metrics,
        }

    def create_visualizations(self, output_dir="static"):
        self._require_data()
        if not self.metrics:
            self.generate_report()
        output = Path(output_dir)
        output.mkdir(parents=True, exist_ok=True)

        completeness = self.metrics["completeness"]
        plt.figure(figsize=(10, 6))
        plt.bar(
            list(completeness.keys()),
            [item["completeness_percent"] for item in completeness.values()],
        )
        plt.title("Data completeness by column")
        plt.ylabel("Completeness (%)")
        plt.xticks(rotation=45, ha="right")
        plt.ylim(0, 100)
        plt.tight_layout()
        plt.savefig(output / "completeness.png")
        plt.close()

        plt.figure(figsize=(10, 6))
        plt.hist(self.data["age"], bins=10)
        plt.title("Employee age distribution")
        plt.xlabel("Age")
        plt.ylabel("Count")
        plt.tight_layout()
        plt.savefig(output / "age_distribution.png")
        plt.close()

        grouped = self.data.groupby("department")["salary"].mean()
        plt.figure(figsize=(10, 6))
        plt.bar(grouped.index.astype(str), grouped.values)
        plt.title("Average salary by department")
        plt.xlabel("Department")
        plt.ylabel("Average salary")
        plt.tight_layout()
        plt.savefig(output / "salary_by_department.png")
        plt.close()

        return [
            str(output / "completeness.png"),
            str(output / "age_distribution.png"),
            str(output / "salary_by_department.png"),
        ]


if __name__ == "__main__":
    framework = DataQualityFramework()
    report = framework.generate_report()
    framework.create_visualizations()
    print(f"Overall data quality: {report['overall_score']:.1f}%")
    print(f"Passed checks: {report['passed_checks']}/{report['total_checks']}")
    for alert in report["alerts"]:
        print(f"ALERT: {alert}")
