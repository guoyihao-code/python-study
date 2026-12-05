from idlelib import autocomplete

from pymysql import Connection
conn=Connection(
    host="localhost",
    port=3306,
    user="root",
    password="123456",

)
# print(conn.get_server_info())
# conn.close()
#获取游标对象
cursor=conn.cursor()
conn.select_db("test")#选择数据库
# cursor.execute("create table test py_mysql(id int);")
# cursor.execute("select *from student")
# # results=cursor.fetchall()#元组
# # for result in results:
# #     print(result)
# 插入数据
cursor.execute("insert into student values(8,'郭毅豪',18,'男')")
conn.commit()
conn.close()



