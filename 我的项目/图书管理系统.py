import json
import os
from abc import ABC, abstractmethod


# 书籍类
class Book:
    def __init__(self, book_id, title, author, available):
        self.book_id = book_id
        self.title = title
        self.author = author
        self.__available_num = available

    def borrow_book(self):
        """借出一本：有库存就减 1 并返回 True，否则返回 False"""
        if self.__available_num > 0:
            self.__available_num -= 1
            return True
        return False

    def return_book(self):
        self.__available_num += 1

    def get_available_num(self):
        return self.__available_num

    def to_dict(self):
        return {
            "id": self.book_id,
            "title": self.title,
            "author": self.author,
            "available": self.__available_num,
        }


# 成员父类
class Member(ABC):
    def __init__(self, member_id, name, password):
        self.member = member_id
        self.name = name
        self.__password = password
        self.__borrowed_books = []

    def borrow_book(self, book: Book):
        if len(self.__borrowed_books) >= self.get_max_books():
            print("借阅失败，你的借阅数量达到最大值")
            return False

        if book.borrow_book():
            self.__borrowed_books.append(book)
            print(f"借阅成功：《{book.title}》")
            return True
        else:
            print("图书已被借完")
            return False

    def return_book(self, book: Book):
        if book in self.__borrowed_books:
            book.return_book()
            self.__borrowed_books.remove(book)
            print(f"还书成功：《{book.title}》")
            return True
        else:
            print(f"你没有借阅《{book.title}》")
            return False

    def restore_borrow(self, book: Book):
        """从文件恢复借阅记录时用，只登记不扣库存"""
        self.__borrowed_books.append(book)

    def check_password(self, password):
        return self.__password == password

    def get_password(self):
        return self.__password

    def get_borrowed(self):
        return self.__borrowed_books

    @abstractmethod
    def get_max_books(self) -> int:
        pass

    @abstractmethod
    def get_level_name(self) -> str:
        pass


# 普通成员
class NormalMember(Member):
    def get_max_books(self) -> int:
        return 3

    def get_level_name(self) -> str:
        return "普通会员"


# VIP成员
class VipMember(Member):
    def __init__(self, member_id, name, password, vip_level):
        super().__init__(member_id, name, password)
        self.vip_level = vip_level

    def get_max_books(self) -> int:
        return 6 + self.vip_level

    def get_level_name(self) -> str:
        return f"VIP会员（{self.vip_level}级）"


class LibrarySystem:
    def __init__(self):
        self.books = {}
        self.members = {}
        self.current_member = None
        self.book_file = self.get_data_path("book.json")
        self.member_file = self.get_data_path("member.json")
        self.load_books_data()
        self.load_members_data()

    # ---------------- 文件路径 ----------------
    @staticmethod
    def get_data_path(filename):
        """依次在 当前目录/data、程序目录/data、程序目录 里找数据文件"""
        here = os.path.dirname(os.path.abspath(__file__))
        for folder in (os.path.join(here, "data"),
                       os.path.join(here, "..", "data"),
                       here):
            path = os.path.abspath(os.path.join(folder, filename))
            if os.path.exists(path):
                return path
        return os.path.abspath(os.path.join(here, "..", "data", filename))

    # ---------------- 读写数据 ----------------
    def load_books_data(self):
        try:
            with open(self.book_file, "r", encoding="utf-8") as f:
                data = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            print(f"没有读到图书数据：{self.book_file}")
            return

        self.books = {}
        for item in data:
            book = Book(item["id"], item["title"],
                        item["author"], item["available"])
            self.books[book.book_id] = book
        print(f"已加载 {len(self.books)} 本图书")

    def load_members_data(self):
        try:
            with open(self.member_file, "r", encoding="utf-8") as f:
                data = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            print(f"没有读到会员数据：{self.member_file}")
            return

        self.members = {}
        for item in data:
            level = item.get("vip_level")
            if level is None:
                member = NormalMember(item["id"], item["name"], item["password"])
            else:
                member = VipMember(item["id"], item["name"],
                                   item["password"], level)
            # 恢复之前借的书
            for book_id in item.get("borrowed", []):
                if book_id in self.books:
                    member.restore_borrow(self.books[book_id])
            self.members[member.member] = member
        print(f"已加载 {len(self.members)} 位会员")

    def save_books_data(self):
        with open(self.book_file, "w", encoding="utf-8") as f:
            json.dump([book.to_dict() for book in self.books.values()],
                      f, ensure_ascii=False, indent=2)

    def save_members_data(self):
        data = []
        for member in self.members.values():
            item = {
                "id": member.member,
                "name": member.name,
                "password": member.get_password(),
            }
            if isinstance(member, VipMember):
                item["vip_level"] = member.vip_level
            # 借阅记录也要存，不然重启后书少了却没人认领
            item["borrowed"] = [book.book_id for book in member.get_borrowed()]
            data.append(item)
        with open(self.member_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    # ---------------- 登录与菜单 ----------------
    def login(self):
        while True:
            member_id = input("请输入卡号（输入 q 退出系统）：").strip()
            if member_id.lower() == "q":
                return False
            member = self.members.get(member_id)
            if member is None:
                print("卡号不存在，请重新输入")
                continue
            password = input("请输入密码：").strip()
            if not member.check_password(password):
                print("密码错误，请重新输入")
                continue
            self.current_member = member
            print(f"登录成功，欢迎你，{member.name}（{member.get_level_name()}）")
            return True

    def show_menu(self):
        member = self.current_member
        print("\n" + "=" * 40)
        print(f"当前用户：{member.name}（{member.member}）"
              f"  已借 {len(member.get_borrowed())}/{member.get_max_books()} 本")
        print("1. 查看所有图书")
        print("2. 借书")
        print("3. 还书")
        print("4. 查看我的借阅")
        print("5. 退出登录")
        print("0. 退出系统")

    def run(self):
        try:
            while True:
                if not self.login():
                    print("再见！")
                    break
                while self.current_member is not None:
                    self.show_menu()
                    choice = input("请选择操作：").strip()
                    if choice == "1":
                        self.show_books()
                    elif choice == "2":
                        self.borrow_book()
                    elif choice == "3":
                        self.return_book()
                    elif choice == "4":
                        self.show_my_books()
                    elif choice == "5":
                        print(f"已退出登录，{self.current_member.name}")
                        self.current_member = None
                    elif choice == "0":
                        print("再见！")
                        return
                    else:
                        print("输入有误，请重新选择")
        except (EOFError, KeyboardInterrupt):
            print("\n已退出系统")

    # ---------------- 功能 ----------------
    def show_books(self):
        if not self.books:
            print("书库还是空的")
            return
        print(f"\n{'编号':<8}{'书名':<24}{'作者':<18}可借")
        print("-" * 64)
        for book in self.books.values():
            print(f"{book.book_id:<8}{book.title:<24}"
                  f"{book.author:<18}{book.get_available_num()}")

    def borrow_book(self):
        member = self.current_member
        book_id = input("请输入要借的图书编号：").strip()
        book = self.books.get(book_id)
        if book is None:
            print("没有这本书，请核对编号")
            return
        if book in member.get_borrowed():
            print("你已经借过这本书了，还了才能再借")
            return
        if member.borrow_book(book):
            self.save_books_data()
            self.save_members_data()

    def return_book(self):
        book_id = input("请输入要还的图书编号：").strip()
        book = self.books.get(book_id)
        if book is None:
            print("没有这本书，请核对编号")
            return
        if self.current_member.return_book(book):
            self.save_books_data()
            self.save_members_data()

    def show_my_books(self):
        member = self.current_member
        borrowed = member.get_borrowed()
        if not borrowed:
            print("你还没有借书")
            return
        print(f"\n你一共借了 {len(borrowed)} 本书"
              f"（上限 {member.get_max_books()} 本）：")
        for i, book in enumerate(borrowed, 1):
            print(f"{i}. {book.book_id}  {book.title}  {book.author}")


if __name__ == "__main__":
    system = LibrarySystem()
    system.run()
