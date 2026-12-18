import mysql .connector
def get_connection():
    return mysql.connector.connect(
        host ="localhost",
        user="root",
        password="@Venky12345",
        database="employee_management"
    )
try:
     connection = get_connection()
     print("mysql connected succesfully!")
     connection.close()
except mysql.conector.Error as error:
    print("connection failed:",error)
