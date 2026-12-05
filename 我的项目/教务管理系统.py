#定义学生类
class Student:
    def __init__(self,name,chinese,math,english):
        self.name=name
        self.chinese=chinese
        self.math=math
        self.english=english
        self.sum=chinese+math+english
    def __str__(self) -> str:
        return f"姓名：{self.name},语文：{self.chinese},数学：{self.math},英语：{self.english}，总分：{self.sum}"
    #修改学生的成绩
    def update_score(self,chinese=None,math=None,english=None):
        if chinese is not None:
            self.chinese=chinese
        if math is not None:
            self.math=math
        if english is not None:
            self.english=english
        self.sum = self.chinese + self.math + self.english

#教务管理系统类
class EduManagement:
    def __init__(self):
        self.student_list=[]#存入的是学生对象
    #添加学生
    def add_student(self):
        name=input("请输入学生的姓名")
        for s in self.student_list:
            if s.name==name:
                print("该学生已存在")
                return
        chinese=int(input("请输入语文成绩"))
        math=int(input("请输入数学成绩"))
        english=int(input("请输入英语成绩"))
        stu=Student(name,chinese,math,english)
        self.student_list.append(stu)
        print("成绩添加成功")
    #修改成绩
    def update_student(self):
        name=input("请输入你要修改成绩的学生姓名")
        for s in self.student_list:
            if s.name==name:
                print(f"此人当前成绩为{s}")
                chinese = int(input("请输入修改后的语文成绩"))
                math = int(input("请输入修改后的数学成绩"))
                english = int(input("请输入修改后的英语成绩"))
                s.update_score(chinese,math,english)
                print("成绩修改成功")
                print(f"修改后的成绩{s}")
                return
        print("未找到学生，修改失败")
    #删除学生成绩
    def delete_student(self):
        name=input("请输入要删除的学生姓名")
        for s in self.student_list:
            if s.name==name:
                self.student_list.remove(s)
                print("删除成功")
                return
            print("没有此人，删除失败")
    #查询学生成绩
    def query_student(self):
        name=input("请输入你要查询的学生")
        for s in self.student_list:
            if s.name==name:
                print(s)
                return
            print("查无此人")
    #展示学生全部成绩
    def list_student(self):
        for s in self.student_list:
            print(s)
    #运行系统
    def run_system(self):
        while True:
            print()
            print("*"*20)
            print("1,添加学生")
            print("2,修改学生")
            print("3,删除学生")
            print("4,查询学生")
            print("5,查询全部学生")
            print("6,退出")
            print("*"*20)
            choice=int(input("请输入你要执行的操作"))
            match choice:
                case 1:
                    self.add_student()
                case 2:
                    self.update_student()
                case 3:
                    self.delete_student()
                case 4:
                    self.query_student()
                case 5:
                    self.list_student()
                case 6:
                    print("拜拜")
                    break
                case _:
                    print("输入错误，请选择1-6之间的菜单功能")












if __name__=="__main__":
    test=EduManagement()
    test.run_system()