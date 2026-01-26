import pandas as pd
from sqlalchemy import create_engine
from time import time
import argparse
import os

def main(params):
    user = params.user
    password = params.password
    host = params.host
    port = params.port
    db = params.db
    table_name = params.table_name
    url = params.url

    engine = create_engine(
        f'postgresql://{user}:{password}@{host}:{port}/{db}'
    )

    # Decide how to read file
    if url.endswith(".parquet"):
        df = pd.read_parquet(url)
        df.to_sql(table_name, engine, if_exists='replace', index=False)
        print(f"Inserted {len(df)} rows from Parquet")

    else:
        df_iter = pd.read_csv(url, iterator=True, chunksize=100000)

        df = next(df_iter)
        df.head(0).to_sql(table_name, engine, if_exists='replace', index=False)
        df.to_sql(table_name, engine, if_exists='append', index=False)

        for df in df_iter:
            t_start = time()
            df.to_sql(table_name, engine, if_exists='append', index=False)
            t_end = time()
            print(f"Inserted {len(df)} rows in {t_end - t_start:.2f}s")

    print("Done.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--user", required=True)
    parser.add_argument("--password", required=True)
    parser.add_argument("--host", required=True)
    parser.add_argument("--port", required=True)
    parser.add_argument("--db", required=True)
    parser.add_argument("--table_name", required=True)
    parser.add_argument("--url", required=True)

    args = parser.parse_args()
    main(args)
