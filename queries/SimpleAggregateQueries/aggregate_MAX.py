import redis
import pandas as pd

try:
    r = redis.Redis(
        host="localhost",
        port=6379,
        db=0,
        decode_responses=True
    )

    res = r.execute_command(
        "FT.AGGREGATE", "idx_comments", "*",
        "GROUPBY", "0",
        "REDUCE", "MAX", "1", "@interactionScore", "AS", "max_interactionScore"
    )

    print("Respuesta cruda:")
    print(res)

    rows = []

    if res and len(res) > 1:
        for item in res[1:]:
            if isinstance(item, list) and len(item) >= 2:
                row = {}
                for i in range(0, len(item), 2):
                    if i + 1 < len(item):
                        row[item[i]] = item[i + 1]
                rows.append(row)

    df = pd.DataFrame(rows)

    print("\nResult:")
    print(df)

except Exception as e:
    print("Error:", e)