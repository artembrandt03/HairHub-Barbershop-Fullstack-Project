# will be useful later on 
from models.database import db
class DBService:
    def __init__(self, table_name, id_column='id', db=db):
        self.table = table_name
        self.id_col = id_column
        self.db = db

    def get_all(self, condition='TRUE'):
        rows = self.db.select_many(self.table, condition)
        return rows

    def get_one(self, row_id):
        return self.db.select_one(self.table, f"{self.id_col} = {row_id}")

    def insert(self, keys, values):
        return self.db.insert(self.table, keys, values)

    def update(self, updates, condition):
        return self.db.update(self.table, updates, condition)

    def delete(self, row_id):
        return self.db.delete(self.table, f"{self.id_col} = {row_id}")
