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
        "LOAD", "2", "@sectionName", "@recommendations",
        "GROUPBY", "1", "@sectionName",
        "REDUCE", "SUM", "1", "@recommendations", "AS", "total_recommendations",
        "SORTBY", "2", "@total_recommendations", "DESC",
        "LIMIT", "0", "100"
    )

    print("Respuesta cruda:")
    print(res)

    rows = []

    if res and len(res) > 1:
        for item in res[1:]:
            if isinstance(item, list):
                row = {}
                for i in range(0, len(item), 2):
                    if i + 1 < len(item):
                        row[item[i]] = item[i + 1]
                rows.append(row)

    df = pd.DataFrame(rows)

    if not df.empty:
        df["total_recommendations"] = pd.to_numeric(df["total_recommendations"], errors="coerce")
        df = df.drop_duplicates(subset=["sectionName", "total_recommendations"])
        df = df.sort_values(by="total_recommendations", ascending=False).reset_index(drop=True)

    print("\nResult:")
    print(df)

except Exception as e:
    print("Error:", e)