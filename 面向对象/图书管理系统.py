import json


class Book:
    def __init__(self,book_id,title,author,number):
        self.book_id = book_id
        self.title = title
        self.author = author
        self.number = number

    def book_borrow(self):
        if self.number>0:
            print(f"图书剩余{self.number}")
            self.number -= 1
            return True
        else:
            print("图书没有了")
            return False

    def book_return(self):
        self.number+=1

    def __repr__(self):
        return f"{self.title},{self.book_id}"




class Member:
    def __init__(self,member_id,name,password):
        self.member_id = member_id
        self.name = name
        self.password = password
        self.borrowed_books=[]

    def borrow_book(self,book:Book):
        if len(self.borrowed_books)>=self.get_max():
            print("借阅失败，已达到最大借阅数量")
        else:
            if book.book_borrow():
                self.borrowed_books.append(book)
                print(f"借阅成功，当前所借图书列表{self.borrowed_books}")
            else:
                print("借阅失败")


    def return_book(self,book:Book):
        if book in self.borrowed_books:
            self.borrowed_books.remove(book)
            book.book_return()
            print(f"归还成功，当前所借图书列表{self.borrowed_books}")
        else:
            print("你还未借阅此书，不用归还")

    def get_max(self):
        pass



class NormalMember(Member):
    def get_max(self)->int:
        return 3

class VipMember(Member):
    def __init__(self,member_id,name,password,vip_level):
        super().__init__(member_id,name,password)
        self.vip_level = vip_level
    def get_max(self)->int:
        return 6+self.vip_level

class LibrarySystem:
    def __init__(self):
        self.local_books={}
        self.local_members={}
        self.current_member:Member|None=None
        self.login_local_books()
        self.login_local_members()


    def login_local_books(self):
        with open("数据/books.json","r",encoding="utf-8") as f:
            books = json.load(f)
            for book in books:
                self.local_books[book["编号"]]=Book(book["编号"],book["标题"],book["作者"],book["数量"])
            print("书籍数据加载成功")

    def login_local_members(self):
        with open("数据/members.json","r",encoding="utf-8") as f:
            members = json.load(f)
            for member in members:
                if member["卡号"].startswith("N"):
                    self.local_members[member["卡号"]]=NormalMember(member["卡号"],member["姓名"],member["密码"])
                else:
                    self.local_members[member["卡号"]]=VipMember(member["卡号"],member["姓名"],member["密码"],member["会员等级"])
            print("成员数据加载成功")


    def borrow(self):
        print("当前图书列表")
        print(self.local_books)
        answer=input("请输入你要借书的id")
        if answer in self.local_books:
            self.current_member.borrow_book(self.local_books[answer])
        else:
            print("没有此id")


    def return_(self):
        print("当前所借图书列表")
        print(self.current_member.borrowed_books)
        answer=input("请输入你要还书的id")

        if answer in self.local_books:
            self.current_member.return_book(self.local_books[answer])
        else:
            print("图书编号不存在")




    def login(self):
        print("------------登录------------")
        while True:
            id=input("请输入成员卡号")
            if id in self.local_members:
                while True:
                    password = input("请输入密码,退出输入q")
                    member = self.local_members[id]
                    if password=="q":
                        break
                    elif password == member.password:
                        self.current_member=member
                        print(f"{self.current_member.name}你好")
                        return True
                    else:
                        print("密码错误,请重新输入")
                break
            else:
                print("没有此卡号，请重新输入")

    def run(self):
        if self.login():
            while True:
                print("1,借书")
                print("2,还书")
                print("3,退出")
                answer=input("请输入你的操作")
                if answer=="1":
                    self.borrow()
                if answer=="2":
                    self.return_()
                if answer=="3":
                    print("已退出,欢迎下次光临")
                    break












if __name__ == "__main__":
    test= LibrarySystem()
    test.run()


