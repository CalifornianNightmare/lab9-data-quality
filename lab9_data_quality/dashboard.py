from pathlib import Path
from flask import Flask, render_template, jsonify
from data_quality_framework import DataQualityFramework

BASE_DIR = Path(__file__).resolve().parent
app = Flask(__name__, template_folder=str(BASE_DIR / "templates"),
            static_folder=str(BASE_DIR / "static"))


def build_report():
    framework = DataQualityFramework(
        db_path=BASE_DIR / "employees.db",
        reference_path=BASE_DIR / "data" / "reference_data.csv",
    )
    report = framework.generate_report()
    framework.create_visualizations(BASE_DIR / "static")
    return report


@app.route("/")
def dashboard():
    return render_template("dashboard.html", report=build_report())


@app.route("/api/metrics")
def api_metrics():
    return jsonify(build_report())


@app.route("/api/alerts")
def api_alerts():
    report = build_report()
    return jsonify({
        "alerts": report["alerts"],
        "timestamp": report["timestamp"],
    })


if __name__ == "__main__":
    print("Dashboard: http://127.0.0.1:5000")
    app.run(debug=False, host="127.0.0.1", port=5000)
