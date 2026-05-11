import mysql.connector

mydb = mysql.connector.connect(
  host="localhost",
  user="root",
  password="admin@123",
  database="myDb"
)

if mydb.is_connected():
    print("Connected successfully")

mycursor = mydb.cursor()

#mycursor.execute("CREATE TABLE customers (name VARCHAR(255), address VARCHAR(255))")
#mycursor.execute("ALTER TABLE customers ADD COLUMN id INT AUTO_INCREMENT PRIMARY KEY")
mycursor.execute("SELECT * FROM customers")
myresult = mycursor.fetchall()

# sql = "INSERT INTO customers (name, address) VALUES (%s, %s)"
# val = ("John", "Highway 21")
# mycursor.execute(sql, val)
# mydb.commit()
# print(mycursor.rowcount, "record inserted.")

# mycursor.execute("SHOW TABLES")

for x in myresult:
  print(x)


# mycursor.execute("CREATE DATABASE IF NOT EXISTS myDb")