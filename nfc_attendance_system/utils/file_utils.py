import json
import logging
import os


def ensure_app_directories(root_dir: str):
    """Ensure data and logs directories exist and required files are initialized."""
    os.makedirs(os.path.join(root_dir, "data"), exist_ok=True)
    os.makedirs(os.path.join(root_dir, "logs"), exist_ok=True)

    # Ensure employee store exists
    employees_path = os.path.join(root_dir, "data", "employees.json")
    if not os.path.exists(employees_path):
        logging.info("Creating default employees.json")
        with open(employees_path, "w", encoding="utf-8") as f:
            json.dump([], f, indent=4)

    # Ensure attendance workbook exists (AttendanceService will create if missing)


def load_json(path: str):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_json(path: str, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)


def setup_logging(root_dir: str):
    """Configure logging for the application."""
    log_file = os.path.join(root_dir, "logs", "system.log")
    os.makedirs(os.path.dirname(log_file), exist_ok=True)

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )


def safe_cast(value, to_type, default=None):
    try:
        return to_type(value)
    except Exception:
        return default
