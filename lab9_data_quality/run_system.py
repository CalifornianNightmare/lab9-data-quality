from pathlib import Path
import threading
import time
from dashboard import app, build_report
from notifications import NotificationSystem

BASE_DIR = Path(__file__).resolve().parent


def run_dashboard():
    app.run(debug=False, host="127.0.0.1", port=5000, use_reloader=False)


def run_monitoring():
    notifier = NotificationSystem(
        config_path=BASE_DIR / "config.json",
        db_path=BASE_DIR / "employees.db",
    )
    while True:
        notifier.check_and_notify()
        print("Next quality check in 60 seconds...")
        time.sleep(60)


if __name__ == "__main__":
    initial = build_report()
    print(f"Initial quality score: {initial['overall_score']:.1f}%")

    dashboard_thread = threading.Thread(target=run_dashboard, daemon=True)
    dashboard_thread.start()

    try:
        run_monitoring()
    except KeyboardInterrupt:
        print("\nMonitoring stopped.")
