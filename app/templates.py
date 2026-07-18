import json
from pathlib import Path
from fastapi.templating import Jinja2Templates
from markupsafe import Markup

BASE_DIR = Path(__file__).resolve().parent.parent
templates = Jinja2Templates(directory=BASE_DIR / "templates")
templates.env.filters["tojson"] = lambda v: Markup(json.dumps(v))
