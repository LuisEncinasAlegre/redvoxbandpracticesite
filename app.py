import json
from functools import lru_cache
from pathlib import Path
from flask import Flask, render_template, url_for, abort, jsonify

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"

app = Flask(__name__, static_folder="static", template_folder="templates")


@lru_cache(maxsize=4)
def load_json(filename):
    path = DATA_DIR / filename
    if not path.exists():
        return {}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def get_albums_and_songs():
    data = load_json("canciones.json")
    albums = data.get("albumes", [])
    canciones = data.get("canciones", [])
    albums_by_id = {a["albumid"]: a for a in albums}

    for a in albums:
        a["canciones"] = []

    for c in canciones:
        album = albums_by_id.get(c.get("albumid"))
        if album is not None:
            album["canciones"].append(c)
    return albums, canciones


@app.route("/")
def index():
    albums, canciones = get_albums_and_songs()
    tour = load_json("tour.json").get("fechas", [])
    galeria = load_json("galeria.json").get("items", [])
    redes = load_json("redes.json") if (DATA_DIR / "redes.json").exists() else {}
    return render_template("indice.html", albums=albums, canciones=canciones, tour=tour, galeria=galeria, redes=redes)


@app.route("/discografia")
def discografia():
    albums, _ = get_albums_and_songs()
    return render_template("discografia.html", albums=albums)


@app.route("/galeria")
def galeria():
    galeria_data = load_json("galeria.json").get("items", [])
    return render_template("galeria.html", items=galeria_data)


@app.route("/tour")
def tour():
    fechas = load_json("tour.json").get("fechas", [])
    return render_template("tour.html", fechas=fechas)


@app.route("/contacto")
def contacto():
    redes = load_json("redes.json") if (DATA_DIR / "redes.json").exists() else {}
    return render_template("contacto.html", redes=redes)


# Mi código sobrante por falta de tiempo.
@app.route("/album/<int:albumid>")
def album_detalle(albumid):
    albums, _ = get_albums_and_songs()
    album = next((a for a in albums if a["albumid"] == albumid), None)
    if not album:
        abort(404)
    return render_template("album_detalle.html", album=album)


@app.route("/api/albums")
def api_albums():
    albums, _ = get_albums_and_songs()
    return jsonify(albums)


if __name__ == "__main__":
    app.run(debug=True)
