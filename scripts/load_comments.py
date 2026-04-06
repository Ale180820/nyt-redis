import pandas as pd
from redis import Redis
from datetime import datetime

r = Redis(host="localhost", port=6379, decode_responses=True)

COMMENTS_CSV = "data/CommentsApril2018.csv"

def clean_str(value):
    if pd.isna(value):
        return ""
    return str(value).strip()

def clean_int(value, default=0):
    try:
        if pd.isna(value):
            return default
        return int(float(value))
    except Exception:
        return default

def ts_to_readable(ts):
    try:
        return datetime.utcfromtimestamp(ts).strftime('%Y-%m-%d %H:%M:%S')
    except:
        return ""

def parse_date_to_ts(value):
    try:
        if pd.isna(value) or value == "":
            return 0
        return int(float(value)) 
    except Exception:
        return 0

def recommendation_bucket(n):
    if n <= 5:
        return "0-5"
    elif n <= 20:
        return "6-20"
    elif n <= 100:
        return "21-100"
    return "100+"

df = pd.read_csv(COMMENTS_CSV)

pipe = r.pipeline(transaction=False)
batch_size = 1000

for i, row in df.iterrows():
    comment_id = clean_int(row.get("commentID"), default=-1)
    if comment_id == -1:
        continue

    article_id = clean_str(row.get("articleID"))
    user_id = clean_int(row.get("userID"), default=0)
    editors_selection = clean_int(row.get("editorsSelection"), default=0)
    recommendations = clean_int(row.get("recommendations"), default=0)
    reply_count = clean_int(row.get("replyCount"), default=0)
    article_word_count = clean_int(row.get("articleWordCount"), default=0)

    comment_body = clean_str(row.get("commentBody"))
    create_date = clean_str(row.get("createDate"))
    create_date_ts = parse_date_to_ts(create_date)

    section_name = clean_str(row.get("sectionName"))
    new_desk = clean_str(row.get("newDesk"))
    status = clean_str(row.get("status"))
    comment_type = clean_str(row.get("commentType"))
    user_display_name = clean_str(row.get("userDisplayName"))

    comment_length = len(comment_body)
    interaction_score = recommendations + reply_count
    bucket = recommendation_bucket(recommendations)

    key = f"comment:{comment_id}"

    create_date_ts = parse_date_to_ts(row.get("createDate"))

    doc = {
        "commentID": comment_id,
        "articleID": article_id,
        "userID": user_id,
        "userDisplayName": user_display_name,
        "commentType": comment_type,
        "editorsSelection": editors_selection,
        "recommendations": recommendations,
        "replyCount": reply_count,
        "articleWordCount": article_word_count,
        "createDate": ts_to_readable(create_date_ts),
        "sectionName": section_name,
        "newDesk": new_desk,
        "status": status,
        "commentLength": comment_length,
        "interactionScore": interaction_score,
        "recommendationBucket": bucket,
        "commentBody": comment_body,
    }

    pipe.hset(key, mapping=doc)

    # Índices exactos
    if section_name:
        pipe.sadd(f"idx:comment:section:{section_name}", comment_id)

    if status:
        pipe.sadd(f"idx:comment:status:{status}", comment_id)

    pipe.sadd(f"idx:comment:editorsSelection:{editors_selection}", comment_id)

    if comment_type:
        pipe.sadd(f"idx:comment:type:{comment_type}", comment_id)

    # Índices de rango
    pipe.zadd("idx:comment:recommendations", {comment_id: recommendations})
    pipe.zadd("idx:comment:replyCount", {comment_id: reply_count})
    pipe.zadd("idx:comment:createDateTs", {comment_id: create_date_ts})
    pipe.zadd("idx:comment:interactionScore", {comment_id: interaction_score})

    if (i + 1) % batch_size == 0:
        pipe.execute()
        print(f"Loaded {i+1} comments")

pipe.execute()
print("Comments loaded successfully")