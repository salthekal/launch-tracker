import duckdb
con = duckdb.connect("launch.duckdb"); con.execute("create schema if not exists raw")
for t in ("country_months", "us_weeks", "us_rivals"):
    con.execute(f"create or replace table raw.{t} as select * from read_csv('data/{t}.csv', header=true, all_varchar=true)")
    print(t, con.execute(f"select count(*) from raw.{t}").fetchall()[0][0])
