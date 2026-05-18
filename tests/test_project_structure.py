from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_required_project_directories_exist():
    """
    Check that the main project directories exist.
    """

    required_directories = [
        "data",
        "data/raw",
        "sql",
        "src",
        "tests",
    ]

    for directory in required_directories:
        directory_path = PROJECT_ROOT / directory
        assert directory_path.exists(), f"Missing directory: {directory}"


def test_required_source_files_exist():
    """
    Check that the main PostgreSQL pipeline source files exist.
    """

    required_files = [
        "src/config.py",
        "src/database.py",
        "src/bronze_load.py",
        "src/silver_validation.py",
        "src/gold_transform.py",
        "src/postgres_sql_views.py",
        "src/postgres_data_quality.py",
        "src/postgres_analytics.py",
        "src/dashboard.py",
    ]

    for file_name in required_files:
        file_path = PROJECT_ROOT / file_name
        assert file_path.exists(), f"Missing source file: {file_name}"


def test_required_docker_files_exist():
    """
    Check that Docker-related project files exist.
    """

    required_files = [
        "Dockerfile",
        "docker-compose.yml",
        ".dockerignore",
    ]

    for file_name in required_files:
        file_path = PROJECT_ROOT / file_name
        assert file_path.exists(), f"Missing Docker file: {file_name}"


def test_required_run_scripts_exist():
    """
    Check that key run scripts exist.
    """

    required_scripts = [
        "run_postgres_pipeline.sh",
        "run_dashboard.sh",
        "run_docker_pipeline.sh",
    ]

    for script_name in required_scripts:
        script_path = PROJECT_ROOT / script_name
        assert script_path.exists(), f"Missing run script: {script_name}"