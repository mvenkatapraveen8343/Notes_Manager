import pymysql

db_config = {
            'host': 'localhost',
            'user': 'root',
            'password': 'Praveen@8343',
            'database': 'notes_manager',
            'cursorclass': pymysql.cursors.DictCursor
            }

def get_db_connection():

    conn = pymysql.connect(**db_config)
    return conn


def db_init():

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''
                   CREATE TABLE IF NOT EXISTS VERIFICATION(
                   User_ID INT PRIMARY KEY AUTO_INCREMENT,
                   Username VARCHAR(30) NOT NULL,
                   Email VARCHAR(50) NOT NULL UNIQUE,
                   Password VARCHAR(100) NOT NULL,
                   OTP VARCHAR(6) NOT NULL
                   );
                   ''')

    cursor.execute('''
                   CREATE TABLE IF NOT EXISTS USERS(
                   User_ID INT PRIMARY KEY AUTO_INCREMENT,
                   Username VARCHAR(30) NOT NULL,
                   Email VARCHAR(50) NOT NULL UNIQUE,
                   Password VARCHAR(100) NOT NULL
                   );
                   ''')

    cursor.execute('''
                   CREATE TABLE IF NOT EXISTS NOTES(
                   Notes_ID INT PRIMARY KEY AUTO_INCREMENT,
                   User_ID INT NOT NULL,
                   Username VARCHAR(30) NOT NULL,
                   Title VARCHAR(50) NOT NULL,
                   Content TEXT NOT NULL                   
                   );
                   ''')
    
    cursor.execute('''
                   CREATE TABLE IF NOT EXISTS FILES(
                   File_ID INT PRIMARY KEY AUTO_INCREMENT,
                   User_ID INT NOT NULL,
                   Filename VARCHAR(30) NOT NULL,
                   Filepath VARCHAR(50) NOT NULL
                   );
                   ''')

    conn.commit()
    cursor.close()
    conn.close()

def db_insert(username, email, password, otp):

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''
                   INSERT INTO VERIFICATION (Username, Email, Password, OTP) VALUES (%s, %s, %s, %s);
                   ''', (username, email, password, otp))

    conn.commit()
    cursor.close()
    conn.close()

def db_verify_otp(email, otp):

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''SELECT OTP FROM VERIFICATION WHERE Email = %s AND OTP = %s;''', (email, otp))

    res = cursor.fetchone()
    conn.commit()
    cursor.close()
    conn.close()

    return bool(res)

def db_insert_users(email):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''
                   INSERT INTO USERS (Username, Email, Password)
                   SELECT Username, Email, Password
                   FROM VERIFICATION
                   WHERE Email = %s;
                   ''', (email,))

    cursor.execute('DELETE FROM VERIFICATION WHERE Email = %s;', (email,))

    conn.commit()
    cursor.close()
    conn.close()

def db_login(username, password):

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''SELECT * FROM USERS WHERE Username = %s AND Password = %s;''', (username, password))

    user = cursor.fetchone()
    cursor.close()
    conn.close()
    return user

def db_check_mail(email):

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('SELECT * FROM USERS WHERE Email = %s;', (email,))

    mail = cursor.fetchone()
    cursor.close()
    conn.close()
    return bool(mail)

def db_update_password(new_password, email):

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''
                   UPDATE USERS
                   SET Password = %s
                   WHERE Email = %s;
                   ''', (new_password, email)
                   )
    
    conn.commit()
    cursor.close()
    conn.close()

def db_insert_notes(user_id, username, title, content):

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''
                   INSERT INTO NOTES
                   (User_ID, Username, Title, Content) VALUES
                   (%s, %s, %s, %s)
                   ''', (user_id, username, title, content)
                   )
    
    conn.commit()
    cursor.close()
    conn.close()

def db_get_notes(user_id):

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''SELECT * FROM NOTES WHERE User_ID = %s;''', (user_id,))
    
    notes = cursor.fetchall()
    cursor.close()
    conn.close()
    return notes

def db_view_note(notes_id):

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''SELECT * FROM NOTES WHERE Notes_ID = %s;''', (notes_id,))
    
    note = cursor.fetchone()
    cursor.close()
    conn.close()
    return note

def db_update_note(title, content, user_id, notes_id):

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''
                   UPDATE NOTES 
                   SET Title = %s, Content = %s
                   WHERE User_ID = %s AND Notes_ID = %s;''', (title, content, user_id, notes_id))
    
    conn.commit()
    cursor.close()
    conn.close()

def db_delete_note(notes_id):

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''DELETE FROM NOTES WHERE Notes_ID = %s;''', (notes_id,))
    
    conn.commit()
    cursor.close()
    conn.close()

def db_insert_files(user_id, filename, filepath):

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''
                   INSERT INTO FILES
                   (User_ID, Filename, Filepath) VALUES
                   (%s, %s, %s)
                   ''', (user_id, filename, filepath)
                   )
    
    conn.commit()
    cursor.close()
    conn.close()

def db_get_files(user_id):

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''SELECT * FROM FILES WHERE User_ID = %s;''', (user_id,))
    
    files = cursor.fetchall()
    cursor.close()
    conn.close()
    return files

def db_get_file(file_id):
    
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('SELECT * FROM FILES WHERE File_ID = %s;', (file_id,))

    file = cursor.fetchone()
    cursor.close()
    conn.close()
    return file

def db_delete_file(file_id):

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''DELETE FROM FILES WHERE File_ID = %s;''', (file_id,))
    
    conn.commit()
    cursor.close()
    conn.close()

def db_search(query, user_id):

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''
                   SELECT * FROM NOTES
                   WHERE (Title LIKE %s OR Content LIKE %s)
                   AND User_ID = %s;''', (f"%{query}%", f"%{query}%", user_id))
    
    notes = cursor.fetchall()
    cursor.close()
    conn.close()
    return notes