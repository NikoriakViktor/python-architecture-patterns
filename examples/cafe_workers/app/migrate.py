from app import reports

with reports.connect() as db:
    db.execute(reports.SCHEMA)
    if db.execute("SELECT count(*) FROM sales").fetchone()[0] == 0:
        db.execute("""INSERT INTO sales VALUES
            ('2026-12-01', 'лате', 155), ('2026-12-01', 'какао', 150), ('2026-12-02', 'круасан', 80)""")
print("схема готова")
