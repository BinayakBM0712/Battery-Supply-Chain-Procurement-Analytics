import os
import sqlite3

BASE_DIR = r"c:\Users\binay\OneDrive\Desktop\Data Analytics Projects\Battery Supply Chain & Procurement Analytics"
DB_PATH = os.path.join(BASE_DIR, "data", "sql", "battery_procurement.db")
QUERIES_PATH = os.path.join(BASE_DIR, "sql", "queries.sql")

print(f"Connecting to database at: {DB_PATH}")
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

print(f"Reading queries from: {QUERIES_PATH}")
with open(QUERIES_PATH, 'r') as f:
    sql_content = f.read()

# Split the file by semicolons to extract individual SQL commands
# We'll clean up comment lines and empty strings.
statements = []
current_statement = []
lines = sql_content.split('\n')

for line in lines:
    stripped_line = line.strip()
    if not stripped_line:
        continue
    # Check for comments
    if stripped_line.startswith('--'):
        continue
    
    current_statement.append(line)
    if stripped_line.endswith(';'):
        statements.append("\n".join(current_statement))
        current_statement = []

print(f"Parsed {len(statements)} statements to execute.")

for idx, stmt in enumerate(statements, 1):
    try:
        # Get first line of query or a description from the query itself
        lines_in_stmt = [l.strip() for l in stmt.split('\n') if l.strip()]
        first_line = lines_in_stmt[0] if lines_in_stmt else "SQL Command"
        
        print(f"\n--- Running Query {idx}: {first_line[:70]} ---")
        cursor.execute(stmt)
        
        # If it's a SELECT or WITH (CTE), fetch some results
        if stmt.strip().upper().startswith('SELECT') or stmt.strip().upper().startswith('WITH'):
            results = cursor.fetchmany(3)
            col_names = [description[0] for description in cursor.description]
            print(f"Columns: {col_names}")
            if not results:
                print("Result: [Empty Set]")
            for r in results:
                print(r)
            
            # Print total row count for this query
            remaining = len(cursor.fetchall())
            print(f"Total rows returned: {len(results) + remaining}")
        else:
            conn.commit()
            print("Command executed successfully (Commit).")
            
    except Exception as e:
        print(f"ERROR executing query {idx}: {e}")
        print(f"Problematic statement:\n{stmt}")
        
conn.close()
print("\nSQL Verification finished!")
