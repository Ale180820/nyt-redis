from redis import Redis

r = Redis(host="localhost", port=6379, decode_responses=True)

def safe_execute(command: str):
    try:
        print(r.execute_command(command))
    except Exception as e:
        print(f"Skipping or failed: {e}")

try:
    r.execute_command("FT.DROPINDEX idx_comments")
except Exception:
    pass

cmd = """
FT.CREATE idx_comments ON HASH PREFIX 1 comment: SCHEMA
commentBody TEXT
userDisplayName TEXT
sectionName TAG
newDesk TAG
status TAG
commentType TAG
recommendationBucket TAG
editorsSelection NUMERIC SORTABLE
recommendations NUMERIC SORTABLE
replyCount NUMERIC SORTABLE
articleWordCount NUMERIC SORTABLE
createDate TEXT
articleID TEXT
userID NUMERIC SORTABLE
commentLength NUMERIC SORTABLE
interactionScore NUMERIC SORTABLE
"""

print(r.execute_command(cmd))