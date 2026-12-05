import random
cnt=1
random.seed()
answer=random.randint(1,100)
while True:
    ask=int(input("请输入数字"))
    if ask==answer:
        print(f"恭喜你猜对了,你一共猜了{cnt}次")
        break
    else:
        cnt+=1
        if ask>answer:
            print("太大了")
        elif ask<answer:
            print("太小了")

