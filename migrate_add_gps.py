import sqlite3

db_path = "/home/suple/Desktop/suple360v2/deteccoes/detections.db"

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

cursor.execute("ALTER TABLE detections ADD COLUMN latitude REAL")
cursor.execute("ALTER TABLE detections ADD COLUMN longitude REAL")

conn.commit()
conn.close()

print("Colunas latitude e longitude adicionadas com sucesso!")
