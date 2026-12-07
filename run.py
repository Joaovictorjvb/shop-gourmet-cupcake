"""Ponto de entrada: `flask --app run init-db` e `flask --app run run`."""
from app import create_app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
