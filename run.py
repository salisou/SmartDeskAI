"""Punto di ingresso per avviare SmartDesk AI."""

import os

from app import create_app

app = create_app()


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=int(os.getenv("PORT", "8800")),
        debug=app.config["DEBUG"],
    )
