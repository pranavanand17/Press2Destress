import os

from flask import Flask, jsonify, request
import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl

app = Flask(__name__)

# --- FUZZY SETUP (expanded rule base for student-life factors) ---
sleep = ctrl.Antecedent(np.arange(0, 11, 1), "sleep")
study = ctrl.Antecedent(np.arange(0, 13, 1), "study")
screen = ctrl.Antecedent(np.arange(0, 11, 1), "screen")
workload = ctrl.Antecedent(np.arange(0, 11, 1), "workload")
exercise = ctrl.Antecedent(np.arange(0, 11, 1), "exercise")
caffeine = ctrl.Antecedent(np.arange(0, 11, 1), "caffeine")
stress = ctrl.Consequent(np.arange(0, 11, 1), "stress")

sleep["low"] = fuzz.trimf(sleep.universe, [0, 0, 5])
sleep["medium"] = fuzz.trimf(sleep.universe, [3, 5, 7])
sleep["high"] = fuzz.trimf(sleep.universe, [6, 10, 10])

study["low"] = fuzz.trimf(study.universe, [0, 0, 5])
study["medium"] = fuzz.trimf(study.universe, [4, 6, 8])
study["high"] = fuzz.trimf(study.universe, [6, 12, 12])

screen["low"] = fuzz.trimf(screen.universe, [0, 0, 5])
screen["medium"] = fuzz.trimf(screen.universe, [3, 5, 8])
screen["high"] = fuzz.trimf(screen.universe, [6, 10, 10])

workload["low"] = fuzz.trimf(workload.universe, [0, 0, 5])
workload["medium"] = fuzz.trimf(workload.universe, [3, 5, 7])
workload["high"] = fuzz.trimf(workload.universe, [5, 10, 10])

exercise["low"] = fuzz.trimf(exercise.universe, [0, 0, 4])
exercise["medium"] = fuzz.trimf(exercise.universe, [2, 5, 8])
exercise["high"] = fuzz.trimf(exercise.universe, [6, 10, 10])

caffeine["low"] = fuzz.trimf(caffeine.universe, [0, 0, 4])
caffeine["medium"] = fuzz.trimf(caffeine.universe, [2, 5, 8])
caffeine["high"] = fuzz.trimf(caffeine.universe, [6, 10, 10])

stress["low"] = fuzz.trimf(stress.universe, [0, 0, 4])
stress["medium"] = fuzz.trimf(stress.universe, [3, 5, 7])
stress["high"] = fuzz.trimf(stress.universe, [6, 10, 10])

rules = [
    ctrl.Rule(sleep["low"] & study["high"], stress["high"]),
    ctrl.Rule(sleep["high"] & study["low"], stress["low"]),
    ctrl.Rule(screen["high"] | workload["high"], stress["high"]),
    ctrl.Rule(sleep["medium"] & workload["medium"], stress["medium"]),
    ctrl.Rule(exercise["low"] & sleep["low"], stress["high"]),
    ctrl.Rule(exercise["high"] & workload["high"], stress["medium"]),
    ctrl.Rule(caffeine["high"] & sleep["low"], stress["high"]),
    ctrl.Rule(caffeine["low"] & sleep["high"] & study["medium"], stress["low"]),
    ctrl.Rule(workload["low"] & screen["low"] & exercise["medium"], stress["low"]),
    ctrl.Rule(study["high"] & screen["high"], stress["high"]),
]

stress_ctrl = ctrl.ControlSystem(rules)

WELLNESS_TIPS = [
    {"title": "Pomodoro sprint", "body": "25 minutes focused work, 5-minute break. After four cycles, take a longer 15–30 minute break."},
    {"title": "Sleep windows", "body": "Even 30 minutes earlier sleep for a few nights can lower perceived stress more than cramming an extra hour."},
    {"title": "Movement snack", "body": "Two minutes of walking or stairs between classes counts as exercise for your nervous system."},
    {"title": "Screen horizon", "body": "Put devices across the room during meals; eye strain and doomscrolling both feed the stress fuzzy set."},
    {"title": "Caffeine cutoff", "body": "Avoid new caffeine within 8–10 hours of sleep if you are already running low on rest."},
    {"title": "Paper brain dump", "body": "Spend 3 minutes writing every open loop on paper, then pick one next action per item."},
    {"title": "Box breathing", "body": "Inhale 4, hold 4, exhale 4, hold 4. Four rounds can downshift acute stress."},
    {"title": "Social battery", "body": "Low-effort connection (voice note, study group) beats isolation when workload spikes."},
]


def _level_from_score(score: float) -> str:
    if score < 3.33:
        return "Low"
    if score < 6.67:
        return "Medium"
    return "High"


def _tips_for_inputs(
    score: float,
    sleep_h: float,
    study_h: float,
    screen_h: float,
    workload_v: float,
    exercise_v: float,
    caffeine_v: float,
) -> list[str]:
    tips: list[str] = []
    if sleep_h <= 4:
        tips.append("Prioritize a consistent wind-down: dim lights and same wake time within ~1 hour.")
    if study_h >= 8:
        tips.append("Long study blocks: add active recall every 45 minutes instead of passive re-reading.")
    if screen_h >= 7:
        tips.append("Try app limits or grayscale in the evening to reduce stimulation.")
    if workload_v >= 7:
        tips.append("Negotiate scope: list must-do vs nice-to-do; cut one nice-to-do this week.")
    if exercise_v <= 3:
        tips.append("Schedule movement like a class: short daily slots beat sporadic intense workouts.")
    if caffeine_v >= 7:
        tips.append("High caffeine with low sleep is a classic stress amplifier—taper if you can.")
    if score >= 6:
        tips.append("If stress feels constant for weeks, campus counseling is a strength, not a last resort.")
    if not tips:
        tips.append("Keep tracking habits; small consistent changes beat heroic one-off fixes.")
    return tips[:6]


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"ok": True, "service": "Press2Destress API", "fuzzy_inputs": 6, "rules": len(rules)})


@app.route("/tips", methods=["GET"])
def tips():
    return jsonify({"tips": WELLNESS_TIPS})


@app.route("/predict", methods=["POST"])
def predict():
    data = request.get_json(silent=True) or {}
    s = max(0.0, min(10.0, float(data.get("sleep", 5))))
    stv = max(0.0, min(12.0, float(data.get("study", 6))))
    sc = max(0.0, min(10.0, float(data.get("screen", 5))))
    w = max(0.0, min(10.0, float(data.get("workload", 5))))
    ex = max(0.0, min(10.0, float(data.get("exercise", 5))))
    caf = max(0.0, min(10.0, float(data.get("caffeine", 3))))

    sim = ctrl.ControlSystemSimulation(stress_ctrl)
    sim.input["sleep"] = s
    sim.input["study"] = stv
    sim.input["screen"] = sc
    sim.input["workload"] = w
    sim.input["exercise"] = ex
    sim.input["caffeine"] = caf
    sim.compute()
    score = float(sim.output["stress"])
    level = _level_from_score(score)
    tips = _tips_for_inputs(score, s, stv, sc, w, ex, caf)

    return jsonify(
        {
            "stress_score": round(score, 2),
            "stress_level": level,
            "inputs": {
                "sleep": s,
                "study": stv,
                "screen": sc,
                "workload": w,
                "exercise": ex,
                "caffeine": caf,
            },
            "tips": tips,
            "model": {"type": "Mamdani fuzzy inference", "rules": len(rules)},
        }
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    debug = os.environ.get("FLASK_DEBUG", "1").lower() not in ("0", "false", "no")
    app.run(debug=debug, host="0.0.0.0", port=port)
