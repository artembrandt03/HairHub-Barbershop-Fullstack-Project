import os
import psycopg2
from config import Config 
from app.extensions import cache
import pdb

MINUTE = 60
HOUR = 60*MINUTE
DAY = 24*HOUR

class Database:
    def __init__(self, autocommit=True):
        self.__connection = self.__connect()
        self.__connection.autocommit = autocommit

    def __connect(self):
    
        return psycopg2.connect(
            host = Config.DATABASE_HOST,
            user = Config.DATABASE_USER,
            dbname = Config.DATABASE_NAME,
            port = Config.DATABASE_PORT,
            password = Config.DATABASE_PASSWORD)
        # -----------------------------------
    def __reconnect(self):
        try:
            self.close()
        except psycopg2.Error as f:
            pass
        self.__connection = self.__connect()
     # ----------------------------------
    def db_conn(self):
        return self.__connection
     # ----------------------------------
    def close(self):
        '''Closes the connection'''
        if self.__connection is not None:
            self.__connection.close()
            self.__connection = None
     # ----------------------------------
    def get_cursor(self):
            for i in range(3):
                try:
                    return self.__connection.cursor()
                except Exception as e:
                    # Might need to reconnect
                    self.__reconnect()

     # -----------------------------------
    def __run_file(self, file_path):
        statement_parts = []
        with self.__connection.cursor() as cursor:
            # pdb.set_trace()
            with open(file_path, 'r') as f:
                for line in f:
                    if line[:2]=='--': continue
                    statement_parts.append(line)
                    if line.strip('\n').strip('\n\r').strip().endswith(';'):
                        statement = "".join( statement_parts).strip().rstrip(';')
                        if statement:
                            try:
                                # pdb.set_trace()
                                cursor.execute(statement)
                            except Exception as e:
                                print(e)
                        statement_parts = []
     # ----------------------------------
    def run_sql_script(self, sql_filename):
        if os.path.exists(sql_filename):
            self.__connect()
            self.__run_file(sql_filename)
            self.close()
        else:
            print('Invalid Path')
    # ===========================================================================
  
    # Generic select (many)
    @cache.memoize(timeout = HOUR)
    def select_many(self, table, cond='TRUE'):
        # pdb.set_trace()
        
        # normalze the condition
        cond = cond.strip().lower()

        #   check for cache
        #print(f"📦 [DB ACCESS] SELECT MANY IS CALLED FOR DB")

        sql = f"SELECT * FROM {table} WHERE {cond}"
        with self.__connection.cursor() as cursor:
            try:
                cursor.execute(sql)
                return cursor.fetchall()
            except Exception as error:
                print(f"Select error on {table}: {error}")
                return []

    # Generic select (one)
    @cache.memoize(timeout = HOUR)
    def select_one(self, table, cond):
        # normalze the condition
        cond = cond.strip().lower()

        print(f"📦 [DB ACCESS] SELECT ONE IS CALLED FOR DB")
        sql = f"SELECT * FROM {table} WHERE {cond}"
        with self.__connection.cursor() as cursor:
            try:
                cursor.execute(sql)
                return cursor.fetchone()
            except Exception as error:
                print(f"Select one error on {table}: {error}")
                return None

     # Generic insert
    def insert(self, table, keys, values):

        #sql = f"INSERT INTO {table}({keys}) VALUES({values})"
        placeholders = ','.join(['%s'] * len(values))
        sql = f"INSERT INTO {table}({keys}) VALUES({placeholders})"

        with self.__connection.cursor() as cursor:
            try:
                cursor.execute(sql, values)
                self.__connection.commit()
                #    cache 
                cache.delete_memoized(self.select_many)
                cache.delete_memoized(self.select_one)
                return True
            except Exception as error:
                print(f"Insert error on {table}: {error}")
                print(f"Insert error on {table}: {error}", flush=True)
                self.__connection.rollback()
                return False



    # Generic update
    def update(self, table, updates, cond):
        sql = f"UPDATE {table} SET {updates} WHERE {cond}"
        with self.__connection.cursor() as cursor:
            try:
                cursor.execute(sql)
                self.__connection.commit()
                #       cache
                # pdb.set_trace()
                cache.delete_memoized(self.select_many)
                cache.delete_memoized(self.select_one)
                return True
            except Exception as error:
                print(f"Update error on {table}: {error}")
                self.__connection.rollback()
                return False
            
    # Generic delete
    def delete(self, table, cond):
        sql = f"DELETE FROM {table} WHERE {cond}"
        with self.__connection.cursor() as cursor:
            try:
                cursor.execute(sql)
                self.__connection.commit()
                #       cache
                cache.delete_memoized(self.select_many)
                cache.delete_memoized(self.select_one)
                return True
            except Exception as error:
                print(f"Delete error on {table}: {error}")
                self.__connection.rollback()
                return False
    
    # generic get a singke column value 
    def select_column_value(self, table, column, cond):
        sql = f"SELECT {column} FROM {table} WHERE {cond} LIMIT 1"
        with self.__connection.cursor() as cursor:
            try:
                cursor.execute(sql)
                row = cursor.fetchone()
                return row[0] if row else None
            except Exception as error:
                print(f"Select column error on {table}: {error}")
                return None
            
    # generic insert log
    def insert_log(self, admin_id, action):
        sql = """
            INSERT INTO salon_log (admin_id, action)
            VALUES (%s, %s)
        """
        try:
            with self.__connection.cursor() as cursor:
                cursor.execute(sql, (admin_id, action))
                self.__connection.commit()
                # delete cache 
                cache.delete_memoized(self.select_many)
                cache.delete_memoized(self.select_one)
        except Exception as e:
            print(f"Insert error on salon_log: {e}")
            return None

    def insert_dict(self, table, data: dict):
        if not data:
            print(f"Insert error on {table}: No data provided")
            return False

        keys = ', '.join(data.keys())
        placeholders = ', '.join(['%s'] * len(data))
        values = list(data.values())

        sql = f"INSERT INTO {table} ({keys}) VALUES ({placeholders})"
        with self.__connection.cursor() as cursor:
            try:
                cursor.execute(sql, values)
                self.__connection.commit()
                # delete cache
                cache.delete_memoized(self.select_many)
                cache.delete_memoized(self.select_one)
                return True
            except Exception as error:
                print(f"Insert error on {table}: {error}", flush=True)
                self.__connection.rollback()
                return False
            
    def update_dict(self, table, data: dict, cond: str):
        if not data:
            print(f"Update error on {table}: No update data provided")
            return False

        updates = ', '.join([f"{key} = %s" for key in data.keys()])
        values = list(data.values())

        sql = f"UPDATE {table} SET {updates} WHERE {cond}"
        with self.__connection.cursor() as cursor:
            try:
                cursor.execute(sql, values)
                self.__connection.commit()
                #   delete cache
                cache.delete_memoized(self.select_many)
                cache.delete_memoized(self.select_one)
                return True
            except Exception as error:
                print(f"Update error on {table}: {error}", flush=True)
                self.__connection.rollback()
                return False




# ===========================================================================
#  1.	Create one global variable:
# •	an instance of Database class that you call db.
# pdb.set_trace()
db = Database()

# this db object is imported in the app packages and used (in the three routes) to handle
# user interactions (listing, creating a new item , ...)

# 2.	Call run_sql_script on database.sql  if the script (database.py) is run in isolation.
# this will allow you create the three tables and their sample data
# in your cspostgres databse server.
if __name__ == '__main__':
    # pdb.set_trace()
    db.run_sql_script('./database.sql')