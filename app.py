from flask import Flask, render_template,jsonify, request
import json
import pandas as pd

app = Flask(__name__, static_url_path="")

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == "GET":
        return render_template('index.html')
    if request.method == "POST":
        # return jsonify("oke")
        return jsonify(request.form.get('url'))
        return render_template('result.html')

if __name__ == '__main__':
    app.run(debug=True)
