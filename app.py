
from flask import Flask, request, jsonify
import uuid, random

app = Flask(__name__)

rooms = {}

DEFAULT_POINTS = {
    "Raja": 1000,
    "Mantri": 800,
    "Sipahi": 500,
    "Chor": 0
}

@app.route("/room/create", methods=["POST"])
def create_room():
    room_id = str(uuid.uuid4())[:8]
    rooms[room_id] = {
        "players": [],
        "roles": {},
        "guess": None,
        "scores": {}
    }
    return jsonify({"roomId": room_id})

@app.route("/room/join", methods=["POST"])
def join_room():
    data = request.json
    room_id = data["roomId"]
    name = data["name"]
    if room_id not in rooms:
        return jsonify({"error": "Room not found"}), 404
    if len(rooms[room_id]["players"]) >= 4:
        return jsonify({"error": "Room full"}), 400

    player_id = str(uuid.uuid4())[:6]
    rooms[room_id]["players"].append({"id": player_id, "name": name})
    return jsonify({"playerId": player_id})

@app.route("/room/players/<room_id>", methods=["GET"])
def get_players(room_id):
    return jsonify(rooms[room_id]["players"])

@app.route("/room/assign/<room_id>", methods=["POST"])
def assign_roles(room_id):
    roles = ["Raja", "Mantri", "Chor", "Sipahi"]
    random.shuffle(roles)
    for player, role in zip(rooms[room_id]["players"], roles):
        rooms[room_id]["roles"][player["id"]] = role
        rooms[room_id]["scores"][player["id"]] = DEFAULT_POINTS[role]
    return jsonify({"message": "Roles assigned"})

@app.route("/role/me/<room_id>/<player_id>", methods=["GET"])
def my_role(room_id, player_id):
    return jsonify({"role": rooms[room_id]["roles"].get(player_id)})

@app.route("/guess/<room_id>", methods=["POST"])
def guess(room_id):
    data = request.json
    rooms[room_id]["guess"] = data["guessedPlayerId"]
    return jsonify({"message": "Guess submitted"})

@app.route("/result/<room_id>", methods=["GET"])
def result(room_id):
    roles = rooms[room_id]["roles"]
    guess = rooms[room_id]["guess"]
    chor = [pid for pid, r in roles.items() if r == "Chor"][0]

    if guess != chor:
        rooms[room_id]["scores"][chor] += 800

    return jsonify({
        "roles": roles,
        "scores": rooms[room_id]["scores"]
    })

if __name__ == "__main__":
    app.run(debug=True)
