from flask import Blueprint, render_template, jsonify
from app.extensions import mongo

main = Blueprint("main", __name__)

@main.route("/")
def index():
    return render_template("index.html")

@main.route("/events")
def get_events():
    events = list(
        mongo.db.events.find({}, {"_id": 0})
        .sort("timestamp", -1)
        .limit(20)
    )
    return jsonify(events)
 

