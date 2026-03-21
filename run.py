"""
Entry point for running the Student Portal Flask backend for local development.
"""
from app import create_app

app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
