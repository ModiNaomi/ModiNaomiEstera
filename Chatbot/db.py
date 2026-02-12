import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv()

class Database:
    def __init__(self):
        self.host = "localhost"
        self.user = "root"
        self.password = os.getenv("DB_PASSWORD")
        self.database = "banca_asistent"
        self.connection = None
        self.cursor = None

    def connect(self):
        """Conectează la baza de date."""
        if self.connection is None:
            try:
                self.connection = mysql.connector.connect(
                    host=self.host,
                    user=self.user,
                    password=self.password,
                    database=self.database
                )
                self.cursor = self.connection.cursor(dictionary=True)
                print("Conexiune la baza de date stabilită.")
            except mysql.connector.Error as err:
                print(f"Eroare la conectarea la baza de date: {err}")

    def execute_query(self, query, params=None):
        """Execută o interogare (SELECT, INSERT, UPDATE, DELETE)."""
        if self.connection is None:
            self.connect()
        try:
            if params:
                self.cursor.execute(query, params)
            else:
                self.cursor.execute(query)
            if query.strip().lower().startswith("select"):
                return self.cursor.fetchall()
            else:
                self.connection.commit()
        except mysql.connector.Error as err:
            print(f"Eroare la executarea interogării: {err}")

    def close(self):
        """Închide conexiunea la baza de date."""
        if self.cursor:
            self.cursor.close()
            self.cursor = None
        if self.connection:
            self.connection.close()
            self.connection = None
        print("Conexiunea la baza de date a fost închisă.")
