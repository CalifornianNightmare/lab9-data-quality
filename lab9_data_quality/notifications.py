import json
import os
import smtplib
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path
from data_quality_framework import DataQualityFramework


class NotificationSystem:
    def __init__(self, config_path="config.json", db_path="employees.db"):
        self.config_path = Path(config_path)
        self.db_path = db_path
        self.config = self.load_config()

    def load_config(self):
        if self.config_path.exists():
            return json.loads(self.config_path.read_text(encoding="utf-8"))
        return {
            "email": {
                "enabled": False,
                "smtp_server": "smtp.gmail.com",
                "smtp_port": 587,
                "sender_email": "",
                "sender_password_env": "DQ_EMAIL_APP_PASSWORD",
                "recipient_emails": [],
            }
        }

    def send_console_alert(self, report):
        print("\n" + "=" * 48)
        print("DATA QUALITY ALERT")
        print("=" * 48)
        print(f"Overall score: {report['overall_score']:.1f}%")
        print(f"Passed checks: {report['passed_checks']}/{report['total_checks']}")
        if report["alerts"]:
            for alert in report["alerts"]:
                print(f"- {alert}")
        else:
            print("No alerts. Data quality is good.")
        print("=" * 48)

    def send_email_alert(self, report):
        email = self.config["email"]
        password = os.environ.get(email.get("sender_password_env", "DQ_EMAIL_APP_PASSWORD"))
        if not email.get("sender_email") or not password:
            raise RuntimeError(
                "Set sender_email in config.json and the configured app-password "
                "environment variable before enabling email."
            )

        message = MIMEMultipart()
        message["From"] = email["sender_email"]
        message["To"] = ", ".join(email["recipient_emails"])
        message["Subject"] = (
            f"Data Quality Alert - {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        )
        body = (
            f"Overall score: {report['overall_score']:.1f}%\n"
            f"Passed checks: {report['passed_checks']}/{report['total_checks']}\n\n"
            + "\n".join(report["alerts"])
        )
        message.attach(MIMEText(body, "plain", "utf-8"))

        with smtplib.SMTP(email["smtp_server"], email["smtp_port"]) as server:
            server.starttls()
            server.login(email["sender_email"], password)
            server.send_message(message)

    def check_and_notify(self):
        framework = DataQualityFramework(db_path=self.db_path)
        report = framework.generate_report()
        self.send_console_alert(report)
        email = self.config.get("email", {})
        if report["alerts"] and email.get("enabled", False):
            self.send_email_alert(report)
        return report


if __name__ == "__main__":
    NotificationSystem().check_and_notify()
