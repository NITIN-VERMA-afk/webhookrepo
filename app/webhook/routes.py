from flask import Blueprint, json, request
from app.extensions import mongo

webhook = Blueprint('Webhook', __name__, url_prefix='/webhook')

@webhook.route("/receiver", methods=["POST"])
def receiver():
    event_type = request.headers.get("X-GitHub-Event")
    payload = request.json

    print(f"Received Webhook Event: {event_type}")

    if event_type == "push":
        print("INSERTING INTO MONGO")
        author = payload["pusher"]["name"]
        to_branch = payload["ref"].split("/")[-1]
        timestamp = payload["head_commit"]["timestamp"]

        print(f'{author} pushed to {to_branch} on {timestamp}')

        mongo.db.events.insert_one({
            "action_type": "PUSH",
            "author": author,
            "to_branch": to_branch,
            "timestamp": timestamp
        })

    elif event_type == "pull_request":
        pr = payload["pull_request"]
        author = pr["user"]["login"]
        from_branch = pr["head"]["ref"]
        to_branch = pr["base"]["ref"]

        if payload["action"] == "opened":
            timestamp = pr["created_at"]
            print(f'{author} submitted a pull request from {from_branch} to {to_branch} on {timestamp}')

            mongo.db.events.insert_one({
                "action_type": "PULL_REQUEST",
                "author": author,
                "from_branch": from_branch,
                "to_branch": to_branch,
                "timestamp": timestamp
            })

        elif payload["action"] == "synchronize" or payload["action"] == "opened":
            # Handle PR updates (pushes to PR) same as open/re-open or just log it
            timestamp = pr["updated_at"]
            print(f'{author} updated pull request from {from_branch} to {to_branch} on {timestamp}')
            
            mongo.db.events.insert_one({
                "action_type": "PULL_REQUEST",
                "author": author,
                "from_branch": from_branch,
                "to_branch": to_branch,
                "timestamp": timestamp
            })

        elif payload["action"] == "closed" and pr["merged"]:
            timestamp = pr["merged_at"]
            print(f'{author} merged branch {from_branch} to {to_branch} on {timestamp}')

            mongo.db.events.insert_one({
                "action_type": "MERGE",
                "author": author,
                "from_branch": from_branch,
                "to_branch": to_branch,
                "timestamp": timestamp
            })

    return {}, 200



