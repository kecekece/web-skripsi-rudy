from flask import Flask, render_template,jsonify, request
from functions.preprocesing import preprocesing
from functions.tfidf import tfidf
import json
import requests
import pickle
import pandas as pd

app = Flask(__name__, static_url_path="")

# load model
with open('utils/svm_model_trained.pkl', 'rb') as f:
    model = pickle.load(f)


@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == "GET":
        return render_template('index.html')
    if request.method == "POST":
        url = request.form.get('url')
        tweetId = url.split("/")[-1]

        response = requests.get(f'https://api.twitterapi.io/twitter/tweet/replies?tweetId={tweetId}',headers={
            "X-API-Key" : "new1_e17f58f1da234cbda7ca5c84cbd594af",
        })
        tweets = response.json()["tweets"]
        texts = [tweet.get("text", "") for tweet in tweets]
        # with open('data.json', 'r', encoding='utf-8') as f:
        #     texts = json.load(f)

        preTexts = [preT[-1] for preT in preprocesing(texts)]
        X_test = tfidf(preTexts)
        prediction = model.predict(X_test)

        results = []
        for komen, label in zip(texts, prediction):
            results.append([komen, label])

        # return result
        return render_template('result.html', results=results)

if __name__ == '__main__':
    app.run(debug=True)
