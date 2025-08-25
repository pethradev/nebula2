from flask import Flask, render_template, request, redirect, url_for
from game_data import RESOURCES, FRAGMENTS, EVENT_CARDS, consume_for_vaccines, categorize_fragments
import random

app = Flask(__name__)

players = []
sheet = {
    "selected_roles": ["Tripulante"],
    "resources": {k: 0 for k in (RESOURCES["vitais"] + RESOURCES["taticos"] + RESOURCES["pressao"])},
    "frag_counts": {},
    "vaccines": 0,
    "notes": "",
    "suspects": {}
}

@app.route("/")
def index():
    return redirect(url_for("setup"))

@app.route("/setup", methods=["GET", "POST"])
def setup():
    global players
    if request.method == "POST":
        name = request.form.get("name")
        if name:
            players.append({"id": len(players)+1, "name": name})
    return render_template("setup.html", players=players)

@app.route("/remove_player/<int:pid>")
def remove_player(pid):
    global players
    players = [p for p in players if p["id"] != pid]
    return redirect(url_for("setup"))

@app.route("/sheet", methods=["GET", "POST"])
def player_sheet():
    global sheet
    if request.method == "POST":
        notes = request.form.get("notes")
        if notes is not None:
            sheet["notes"] = notes
    return render_template("sheet.html", sheet=sheet, players=players, resources=RESOURCES, frags=FRAGMENTS, categorize_fragments=categorize_fragments)

@app.route("/update_resource/<res>/<action>")
def update_resource(res, action):
    if res in sheet["resources"]:
        if action == "inc":
            sheet["resources"][res] += 1
        elif action == "dec" and sheet["resources"][res] > 0:
            sheet["resources"][res] -= 1
    return redirect(url_for("player_sheet"))

@app.route("/update_fragment/<fname>/<action>")
def update_fragment(fname, action):
    current = sheet["frag_counts"].get(fname, 0)
    if action == "inc":
        current += 1
    elif action == "dec" and current > 0:
        current -= 1
    sheet["frag_counts"][fname] = current
    result = consume_for_vaccines(sheet["frag_counts"])
    sheet["frag_counts"] = result["fragCounts"]
    sheet["vaccines"] += result["vaccinesGained"]
    return redirect(url_for("player_sheet"))

@app.route("/toggle_suspect/<int:pid>")
def toggle_suspect(pid):
    sheet["suspects"][str(pid)] = not sheet["suspects"].get(str(pid), False)
    return redirect(url_for("player_sheet"))

@app.route("/cards", methods=["GET", "POST"])
def cards():
    last_card = None
    category_filter = request.form.get("filter", "Todas")
    event_type = request.form.get("type", "Nave")

    all_cards = [c for c in EVENT_CARDS if c["type"] == event_type]
    categories = ["Todas"] + sorted(set([c["category"] for c in all_cards]))
    pool = all_cards if category_filter == "Todas" else [c for c in all_cards if c["category"] == category_filter]

    if request.method == "POST" and "draw" in request.form:
        if pool:
            last_card = random.choice(pool)

    return render_template("cards.html", categories=categories, filter=category_filter, type=event_type, last_card=last_card)

if __name__ == "__main__":
    app.run(debug=True)
