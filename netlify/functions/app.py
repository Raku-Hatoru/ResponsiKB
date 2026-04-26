import importlib.util
import sys
from pathlib import Path

import awsgi


ROOT_DIR = Path(__file__).resolve().parents[2]
APP_PATH = ROOT_DIR / "app.py"

if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

spec = importlib.util.spec_from_file_location("flask_root_app", APP_PATH)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
flask_app = module.app


def handler(event, context):
    return awsgi.response(flask_app, event, context)
