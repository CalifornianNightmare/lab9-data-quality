from pathlib import Path
import shutil
import sqlite3
import pandas as pd
import pytest
from data_quality_framework import DataQualityFramework

ROOT = Path(__file__).resolve().parent


@pytest.fixture
def framework(tmp_path):
    db_path = tmp_path / "employees.db"
    source_db = ROOT / "employees.db"
    if not source_db.exists():
        pytest.skip("Run the Laboratory 8 setup to create employees.db")
    shutil.copy2(source_db, db_path)
    return DataQualityFramework(db_path=db_path)


def test_data_loading(framework):
    data = framework.load_data()
    assert data is not None
    assert len(data) > 0
    assert {"id", "name", "age", "salary", "department"}.issubset(data.columns)


def test_completeness_check(framework):
    result = framework.check_completeness()
    for column in ["id", "name", "age", "salary", "department"]:
        assert column in result
    for metric in result.values():
        assert 0 <= metric["completeness_percent"] <= 100


def test_accuracy_check(framework):
    result = framework.check_accuracy()
    assert {"age", "salary", "department"}.issubset(result)
    for metric in result.values():
        assert 0 <= metric["accuracy_percent"] <= 100


def test_consistency_check(framework):
    result = framework.check_consistency()
    assert {"experience", "salary_categories"}.issubset(result)


def test_drift_detection(framework):
    result = framework.detect_data_drift()
    assert {"age", "salary", "department_distribution"}.issubset(result)


def test_report_generation(framework):
    report = framework.generate_report()
    assert 0 <= report["overall_score"] <= 100
    assert report["total_checks"] > 0
    assert report["passed_checks"] + report["failed_checks"] == report["total_checks"]
    assert isinstance(report["alerts"], list)


def test_visualizations_creation(framework, tmp_path):
    framework.generate_report()
    paths = framework.create_visualizations(tmp_path / "static")
    assert len(paths) == 3
    assert all(Path(path).exists() for path in paths)


def test_report_resets_alerts(framework):
    first = framework.generate_report()
    second = framework.generate_report()
    assert first["alerts"] == second["alerts"]
