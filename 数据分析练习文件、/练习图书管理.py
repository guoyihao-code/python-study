from abc import ABC,abstractmethod
import json
class Book:
    def __init__(self, book_id,title, author,available):
        self.book_id = book_id
        self.title = title
        self.author = author
        self.__available = available

    def borrow_book(self):
        if self.__available>0:
            print(f"{self.title}剩余{self.__available}本")
            self.__available-=1
            return True
        else:
            return False

    def return_book(self):
        self.__available += 1

    def get_available_num(self):
        return self.__available

#抽象类：只能被继承，不能被实例化的类->因为有方法没写，规定子类必须实现方法
#python中的抽象类需要继承abc模块中提供的ABC类---->Abstract Base Class

class Member(ABC):
    def __init__(self,member_id,name,password):
        self.id = member_id
        self.name = name
        self.__password = password
        self.__borrowed_books=[]#里面存放的是Book类

    def borrow_book(self,book:Book):
        if len(self.__borrowed_books)>self.get_max_book():
            print("已达到最大借阅数量，借阅失败")
            return False
        elif book in self.__borrowed_books:
            print("你已借阅此书")
            return False
        elif book.borrow_book():
            self.__borrowed_books.append(book)
            print(f"{self.name}你已借阅{book.title}")
            return True
        else:
            print("借阅失败，图书借完了")
            return False


    def return_book(self,book:Book):
        if book in self.__borrowed_books:
            book.return_book()
            self.__borrowed_books.remove(book)
            print(f"{self.name}你已归还{book.title}")
        else:
            print("归还失败，你没借阅这本书")

    def get_password(self):
        return self.__password

    def get_borrowed_books(self):
        return self.__borrowed_books


    @abstractmethod#必须在子类实现
    def get_max_book(self)->int:
        pass


class NormalMember(Member):
    def get_max_book(self)->int:
        return 3

class VIPMember(Member):
    def __init__(self,member_id,name,password,vip_level):
        super().__init__(member_id,name,password)
        self.vip_level = vip_level

    def get_max_book(self)->int:
        return 6+self.vip_level



class LibrarySystem:
    def __init__(self):
        self.books={}
        self.members={}
        self.current_member:Member|None=None
        self.load_books_data()#存放的是Book类的数据
        self.load_members_data()#存放的是member的子类数据

    def load_books_data(self):
        with open(r"C:\Users\21062\PycharmProjects\PythonProject1\data\book.json","r",encoding="utf-8") as f:
            books_list=json.load(f)#列表，中是字典
            for book in books_list:#拿到一个个字典
                self.books[book["id"]]=Book(book["id"],book["title"],book["author"],book["available"])
            print("加载书籍数据成功")


    def load_members_data(self):
        with open(r"C:\Users\21062\PycharmProjects\PythonProject1\data\member.json","r",encoding="utf-8") as f:
            members_list=json.load(f)
            for member in members_list:
                if member["id"].startswith("M"):
                    self.members[member["id"]] = NormalMember(member["id"],member["name"],member["password"])
                elif member["id"].startswith("V"):
                    self.members[member["id"]]=VIPMember(member["id"],member["name"],member["password"],member["vip_level"])
            print("成员加载成功")


    def login(self):
        print("""""""""""""登录""""""""""""""")
        while True:
            member_id=input("请输入会员卡号,输入q退出")
            password=input("请输入会员密码")
            if member_id=="q":
                print("欢迎下次光临")
                break
            else:
                if member_id not in self.members:#字典的key
                    print("登录失败，会员不存在")
                    continue
                member=self.members[member_id]#member子类
                if member.get_password()==password:
                    print(f"登录成功,欢迎你{member.name}")
                    self.current_member=member
                    return True
                else:
                    print("密码错误")
                    continue




    def borrow_book(self):
        for book in self.books.values():
            print(f"id:{book.book_id} title:{book.title} author:{book.author} available:{book.get_available_num()}")
        book_id=input("请输入编号")
        if book_id not in self.books:
            print("借阅失败,图书不存在")
            return
        self.current_member.borrow_book(self.books[book_id])



    def return_book(self):
        borrowed_books=self.current_member.get_borrowed_books()
        for book in borrowed_books:
            print(f"id:{book.book_id} title:{book.title} author:{book.author}")

        book_id=input("请输入还书编号")
        if book_id not in self.books:
            print("还书失败，没有此编号")
            return
        self.current_member.return_book(self.books[book_id])

    def view_borrowed_book(self):
        borrowed_books=self.current_member.get_borrowed_book()
        if len(borrowed_books)>0:
            print("已借阅列表")
            for book in borrowed_books:
                print(f"id:{book.book_id} title:{book.title} author:{book.author}")
        else:
            print("你没有借阅任何图书")

    def run(self):
        if self.login():
            while True:
                print("\n1,借阅图书")
                print("2,归还图书")
                print("3,查看借阅图书")
                print("4，退出系统")
                choice=input("请选择你要执行的操作")
                match choice:
                    case "1":
                        self.borrow_book()
                    case "2":
                        self.return_book()
                    case "3":
                        self.view_borrowed_book()
                    case "4":
                        print("已退出")
                        break
                    case _:
                        print("选择无效，请从新选择")










if __name__ == '__main__':
    test=LibrarySystem()
    test.run()