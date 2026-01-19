from functions.preprocesing import preprocesing
from functions.tfidf import tfidf
# from functions.model import model
import json
import pickle

with open('utils/svm_model_trained.pkl', 'rb') as f:
    model = pickle.load(f)

with open('data.json', 'r', encoding='utf-8') as f:
    texts = json.load(f)

preTexts = [preT[-1] for preT in preprocesing(texts)]
X_test = tfidf(preTexts)
prediction = model.predict(X_test)

result = []
for komen, label in zip(texts, prediction):
    result.append([komen, label])

print("Hasil")
print(result)
#asdad