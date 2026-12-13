from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for

from utils.stock_utils import StockDataError, get_stock_quote, get_daily_graph_data

load_dotenv(Path(__file__).resolve().with_name(".env"), override=False, interpolate=False)

app = Flask(__name__)


@app.errorhandler(StockDataError)
def stock_data_error(error):
    return render_template("index.html", error=str(error)), error.status


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        symbol = request.form.get("symbol", "").strip().upper()
        if not symbol:
            return render_template("index.html", error="Please enter a stock symbol."), 400
        return redirect(url_for("result", symbol=symbol))

    return render_template("index.html")


@app.route("/result/<symbol>")
def result(symbol):
    data = get_stock_quote(symbol.upper())
    if data is None:
        return render_template("index.html", error="No quote found for that symbol."), 404
    return render_template("index.html", data=data)


@app.route("/graph/<symbol>")
def graph(symbol):
    graph_data = get_daily_graph_data(symbol.upper())
    if graph_data is None:
        return render_template("index.html", error="Graph data not available for that symbol."), 404
    return render_template("graph.html", symbol=symbol.upper(), graph_data=graph_data)


if __name__ == "__main__":
    app.run(load_dotenv=False)
