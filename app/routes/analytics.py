from flask import Blueprint, jsonify


def create_analytics_blueprint(service):
    blueprint = Blueprint(
        "analytics",
        __name__,
        url_prefix="/api/analytics"
    )

    @blueprint.route("", methods=["GET"])
    def get_analytics():
        results = service.get_analytics()

        if results is None:
            return jsonify({"status": "pending"}), 202

        return jsonify(results), 200

    return blueprint