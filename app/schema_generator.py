import os
import mysql.connector
from groq import Groq
from datetime import datetime

SYSTEM_PROMPT_FILE = "workspace/input/system_prompt.txt"
USER_PROMPT_FILE = "workspace/input/user_prompt.txt"
OUTPUT_FILE = "workspace/output/schema.sql"
LOG_FILE = "workspace/logs/log.txt"

MYSQL_HOST = os.getenv("MYSQL_HOST", "ai_mysql")
MYSQL_USER = os.getenv("MYSQL_USER", "root")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "root")
MYSQL_DB = os.getenv("MYSQL_DB", "ai_schema")

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

def log(msg):
    with open(LOG_FILE, "a") as f:
        f.write(f"{datetime.now()} - {msg}\n")

def read_prompt(file_path):
    with open(file_path, "r") as f:
        return f.read().strip()

def generate_schema(system_prompt, user_prompt):
    client = Groq(api_key=GROQ_API_KEY)

    #system_prompt = read_prompt(SYSTEM_PROMPT_FILE)
    #user_prompt = read_prompt(USER_PROMPT_FILE)

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.2
    )

    return response.choices[0].message.content

def save_schema(sql):
    with open(OUTPUT_FILE, "w") as f:
        f.write(sql)

def execute_schema(sql):
    conn = mysql.connector.connect(
        host=MYSQL_HOST,
        user=MYSQL_USER,
        password=MYSQL_PASSWORD
    )

    cursor = conn.cursor()
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS {MYSQL_DB}")
    cursor.execute(f"USE {MYSQL_DB}")

    for statement in sql.split(";"):
        stmt = statement.strip()
        if stmt:
            cursor.execute(stmt)

    conn.commit()
    conn.close()

def clean_sql(sql_text):
    sql_text = sql_text.replace("```sql", "")
    sql_text = sql_text.replace("```", "")
    return sql_text.strip()

def main():
    try:
        log("Starting schema generation")

        system_prompt = read_prompt(SYSTEM_PROMPT_FILE)
        user_prompt = read_prompt(USER_PROMPT_FILE)

        log("System and user prompts loaded")

        schema_sql = generate_schema(system_prompt, user_prompt)
        schema_sql = clean_sql(schema_sql)
        log("Schema generated via Groq")

        save_schema(schema_sql)
        log("Schema saved to file")

        execute_schema(schema_sql)
        log("Schema executed in MySQL")

        print("Schema generation completed")

    except Exception as e:
        log(f"ERROR: {str(e)}")
        print("Error:", e)


if __name__ == "__main__":
    main()