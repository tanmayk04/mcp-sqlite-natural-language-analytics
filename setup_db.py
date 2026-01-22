import sqlite3
from pathlib import Path

DB_PATH = Path("demo.db")

schema_sql = """
DROP TABLE IF EXISTS Patient;
DROP TABLE IF EXISTS Encounter;

CREATE TABLE Patient (
  PatientID INTEGER PRIMARY KEY,
  PersonNumber TEXT NOT NULL,
  Name TEXT NOT NULL,
  DOB TEXT
);

CREATE TABLE Encounter (
  EncounterID INTEGER PRIMARY KEY,
  PatientID INTEGER NOT NULL,
  OccurDate TEXT NOT NULL,
  EncounterType TEXT,
  EncounterStatus TEXT,
  StaffID TEXT,
  FOREIGN KEY (PatientID) REFERENCES Patient(PatientID)
);

INSERT INTO Patient (PatientID, PersonNumber, Name, DOB) VALUES
(1, 'P0001', 'Ava Patel', '1990-02-10'),
(2, 'P0002', 'Noah Smith', '1985-06-21'),
(3, 'P0003', 'Mia Johnson', '2001-11-05');

INSERT INTO Encounter (EncounterID, PatientID, OccurDate, EncounterType, EncounterStatus, StaffID) VALUES
(101, 1, '2025-01-05', '2', 'O', 'S001'),
(102, 1, '2025-03-12', '2', 'O', 'S002'),
(103, 1, '2025-07-20', '2', 'C', 'S001'),
(201, 2, '2025-02-14', '2', 'O', 'S003'),
(202, 2, '2025-09-01', '1', 'O', 'S003'),
(301, 3, '2025-04-18', '2', 'O', 'S002');
"""

def main():
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.executescript(schema_sql)
        conn.commit()
        print(f"✅ Created SQLite DB at: {DB_PATH.resolve()}")
    finally:
        conn.close()

if __name__ == "__main__":
    main()
