import json
import psycopg2
import math

def parse_value(val):
    if isinstance(val, str) and (val.lower() == 'nan' or val.strip() == ''):
        return None
    if isinstance(val, float) and math.isnan(val):
        return None
    return val

conn = psycopg2.connect("dbname=recipes_db user=postgres password=yourpass host=localhost")
cursor = conn.cursor()

with open('recipes.json', 'r') as file:
    data = json.load(file)

for item in data:
    cursor.execute("""
        INSERT INTO recipes (
            title, cuisine, rating, prep_time, cook_time, total_time, description, nutrients, serves
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, (
        item.get('title'),
        item.get('cuisine'),
        parse_value(item.get('rating')),
        parse_value(item.get('prep_time')),
        parse_value(item.get('cook_time')),
        parse_value(item.get('total_time')),
        item.get('description'),
        json.dumps(item.get('nutrients')),
        item.get('serves')
    ))

conn.commit()
cursor.close()
conn.close()
