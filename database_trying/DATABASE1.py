import sqlite3
#%%

class DataBase:
    def __init__(self,data_base_name):
        self.data_base_name = data_base_name
        self.connector = None
        self.cursor = None

    def connect(self,query):
        self.connector = sqlite3.connect(self.data_base_name)
        self.cursor = self.connector.cursor()

    def close(self):
        self.connector.close()
        self.cursor.close()

    def execute(self,query):
        self.cursor.execute(query)
        self.connector.commit()

    def fetchall(self):
        return self.cursor.fetchall()

class SQLDataBase(DataBase):
    def __init__(self,data_base_name):
        super().__init__(data_base_name)

    def all(self):
        print(5543)

#%%
sql_helper = SQLDataBase('database_trying')
sql_helper.all()
