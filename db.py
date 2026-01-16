import os,sqlite3
class database:
    def __init__(self) :
        if not os.path.isdir("database"):
            os.makedirs("database")
            
        with sqlite3.connect("database/data.db") as connection:
            cursor = connection.cursor()    
            cursor.execute("CREATE TABLE IF NOT EXISTS vip (id TEXT)")
            cursor.execute("CREATE TABLE IF NOT EXISTS accounts (ses TEXT,number TEXT,id TEXT,name TEXT)")
            
            # التحقق من وجود عمود الاسم
            cursor.execute("PRAGMA table_info(accounts)")
            columns = [column[1] for column in cursor.fetchall()]
            if "name" not in columns:
                cursor.execute("ALTER TABLE accounts ADD COLUMN name TEXT")
            
            connection.commit()

    def AddAcount(self,ses,numbers,id,name=None):
        with sqlite3.connect("database/data.db") as connection:
            cursor = connection.cursor()
            # التحقق من وجود الحساب مسبقاً بناءً على رقم الهاتف أو الجلسة
            cursor.execute("SELECT * FROM accounts WHERE number = ? OR ses = ?", (numbers, ses))
            if cursor.fetchone():
                return False
            cursor.execute("INSERT INTO accounts VALUES (?,?,?,?)", (ses, numbers, id, name))
            connection.commit()
            return True
    def accounts(self, user_id=None):
        list = []
        with sqlite3.connect("database/data.db") as connection:
            cursor = connection.cursor()
            if user_id:
                cursor.execute("SELECT * FROM accounts WHERE id = ?", (str(user_id),))
            else:
                cursor.execute("SELECT * FROM accounts")    
            entry = cursor.fetchall()
            for i in entry:
                list.append(i[0])
            return list
    def del_account(self, phone):
        with sqlite3.connect("database/data.db") as connection:
            cursor = connection.cursor()
            cursor.execute("DELETE FROM accounts WHERE number = ?", (phone,))
            connection.commit()
            return True
    def AddVip(self):
        pass