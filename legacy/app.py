import pandas as pd
from flask import Flask, request, render_template_string
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

df = pd.read_csv("movies.csv")
similarity = cosine_similarity(TfidfVectorizer().fit_transform(df["description"]))

app = Flask(__name__)
PAGE = """
<meta charset="utf-8">
<style>body{font-family:Arial;max-width:420px;margin:40px auto}input,button{width:100%;padding:8px;margin:6px 0}
button{background:#2563eb;color:#fff;border:0}.r{background:#e0f2fe;padding:12px;margin-top:10px}</style>
<h2>Movie Recommender</h2><form method="post"><label>Enter a movie name</label><input name="title" type="text" step="any" required><button>Submit</button></form>
{% if result %}<div class="r">{{ result }}</div>{% endif %}
"""

@app.route("/", methods=["GET", "POST"])
def home():
    result = None
    if request.method == "POST":
        name = request.form["title"].strip().lower()
        match = df[df["title"].str.lower() == name]
        if match.empty:
            result = "Movie not found. Try: " + ", ".join(df["title"][:5])
        else:
            scores = similarity[match.index[0]].argsort()[::-1][1:4]
            result = "You may also like: " + ", ".join(df["title"][scores])
    return render_template_string(PAGE, result=result)

if __name__ == "__main__":
    app.run(debug=True)
