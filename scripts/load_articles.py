import math
import pandas as pd
from redis import Redis

r = Redis(host="localhost", port=6379, decode_responses=True)

ARTICLES_CSV = "data/ArticlesApril2018.csv"

def clean_value(value):
    if pd.isna(value):
        return ""
    return str(value)

df = pd.read_csv(ARTICLES_CSV)

pipe = r.pipeline(transaction=False)
batch_size = 1000

for i, row in df.iterrows():
    article_id = clean_value(row.get("articleID"))
    if not article_id:
        continue

    key = f"article:{article_id}"

    doc = {
        "articleID": article_id,
        "headline": clean_value(row.get("headline")),
        "snippet": clean_value(row.get("snippet")),
        "sectionName": clean_value(row.get("sectionName")),
        "newDesk": clean_value(row.get("newDesk")),
        "pubDate": clean_value(row.get("pubDate")),
        "wordCount": clean_value(row.get("articleWordCount")),
    }

    pipe.hset(key, mapping=doc)

    if (i + 1) % batch_size == 0:
        pipe.execute()
        print(f"Loaded {i+1} articles")

pipe.execute()
print("Articles loaded successfully")