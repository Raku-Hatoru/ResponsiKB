from flask import Flask, render_template, request

from systems.expert_system import (
    DISEASE_PROFILES,
    SYMPTOM_CATALOG,
    analyze_case,
    get_symptom_groups,
)
from systems.fuzzy_system import FUZZY_RULE_COUNT, assess_fever


def _to_int(value, default):
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _to_float(value, default):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def create_app():
    app = Flask(__name__)

    @app.context_processor
    def inject_globals():
        return {"project_name": "NadiKecil"}

    @app.route("/")
    def home():
        return render_template(
            "home.html",
            page_name="home",
            dashboard_stats={
                "disease_count": len(DISEASE_PROFILES),
                "symptom_count": len(SYMPTOM_CATALOG),
                "rule_count": FUZZY_RULE_COUNT,
            },
        )

    @app.route("/pakar", methods=["GET", "POST"])
    def expert():
        form_data = {
            "age_months": 8,
            "symptoms": set(),
        }
        result = None

        if request.method == "POST":
            form_data["age_months"] = _to_int(request.form.get("age_months"), 8)
            form_data["symptoms"] = set(request.form.getlist("symptoms"))
            result = analyze_case(
                age_months=form_data["age_months"],
                selected_symptoms=form_data["symptoms"],
            )

        return render_template(
            "expert.html",
            page_name="expert",
            symptom_groups=get_symptom_groups(),
            form_data=form_data,
            result=result,
            expert_overview={
                "symptom_count": len(SYMPTOM_CATALOG),
                "disease_count": len(DISEASE_PROFILES),
            },
        )

    @app.route("/fuzzy", methods=["GET", "POST"])
    def fuzzy():
        form_data = {
            "age_months": 18,
            "temperature_c": 38.1,
            "duration_hours": 10,
            "condition_score": 3,
        }
        result = None

        if request.method == "POST":
            form_data["age_months"] = _to_int(request.form.get("age_months"), 18)
            form_data["temperature_c"] = _to_float(request.form.get("temperature_c"), 38.1)
            form_data["duration_hours"] = _to_int(request.form.get("duration_hours"), 10)
            form_data["condition_score"] = _to_int(request.form.get("condition_score"), 3)
            result = assess_fever(**form_data)

        return render_template(
            "fuzzy.html",
            page_name="fuzzy",
            form_data=form_data,
            result=result,
            fuzzy_overview={
                "rule_count": FUZZY_RULE_COUNT,
                "input_count": 3,
            },
        )

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
