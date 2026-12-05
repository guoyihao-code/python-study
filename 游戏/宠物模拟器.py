import time
class Pet:
    def __init__(self,name):
        self.name=name
        self.hungry=50
        self.happy=50
    def feed(self):
        self.hungry+=20
        print(f"{self.name}当前饥饿值{self.hungry}")
    def play(self):
        self.happy+=20
        print(f"{self.name}的开心值为{self.happy}")
    def status(self):
        print("1喂食,2玩耍,0退出")
        print(f"{self.name}的当前饥饿值为{self.hungry},开心值为{self.happy}")
pet=input("请输入你的宠物名字")
your_pet=Pet(pet)
while True:
    your_pet.status()
    ask=int(input("请输入数字"))
    if ask==1:
        your_pet.feed()
    elif ask==2:
        your_pet.play()
    elif ask==0:
        print("已结束")
        break

