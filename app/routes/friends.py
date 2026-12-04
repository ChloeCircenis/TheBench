from dataclasses import asdict
from flask import Blueprint, request, jsonify
from app.models.friend import Friend


def create_friend_blueprint(service):
    blueprint = Blueprint(
        "friends",
        __name__,
        url_prefix="/api/friends"
    )

    @blueprint.route("", methods=["POST"])
    def add_friend():
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({"error": "Invalid JSON"}), 400

        try:
            friend = Friend(**data)
        except (ValueError, TypeError) as error:
            return jsonify({"error": str(error)}), 400

        try:
            service.add_friend(friend)
        except ValueError as error:
            return jsonify({"error": str(error)}), 409

        return jsonify(asdict(friend)), 201

    @blueprint.route("", methods=["GET"])
    def list_friends():
        friends = service.list_friends()

        return jsonify([
            asdict(friend) for friend in friends
        ]), 200

    
    @blueprint.route("/<nickname>", methods=["GET"])
    def get_friend(nickname):
        friend = service.get_friend(nickname)

        if friend is None:
            return jsonify({"error": "Friend does not exist."}), 404

        return jsonify(asdict(friend)), 200


    @blueprint.route("/<nickname>", methods=["PUT"])
    def update_friend(nickname):
        if service.get_friend(nickname) is None:
            return jsonify({"error": "Friend does not exist."}), 404

        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({"error": "Invalid JSON"}), 400

        try:
            updated_friend = Friend(**data)
        except (ValueError, TypeError) as error:
            return jsonify({"error": str(error)}), 400

        try:
            service.update_friend(nickname, updated_friend)
        except ValueError as error:
            return jsonify({"error": str(error)}), 409

        return jsonify(asdict(updated_friend)), 200


    @blueprint.route("/<nickname>", methods=["DELETE"])
    def delete_friend(nickname):
        if service.get_friend(nickname) is None:
            return jsonify({"error": "Friend does not exist."}), 404

        service.delete_friend(nickname)

        return "", 204


    return blueprint