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
        "LOAD", "1", "@newDesk",
        "GROUPBY", "1", "@newDesk",
        "REDUCE", "COUNT", "0", "AS", "total",
        "SORTBY", "2", "@total", "DESC",
        "LIMIT", "0", "100"
    )
    
    rows = []

    if res and len(res) > 1:
        for item in res[1:]:
            if isinstance(item, list) and len(item) >= 4:
                row = {}
                for i in range(0, len(item), 2):
                    key = item[i]
                    value = item[i + 1]
                    row[key] = value
                rows.append(row)

    df = pd.DataFrame(rows)

    print("\nResult:")
    print(df)

except Exception as e:
    print("Error:", e)