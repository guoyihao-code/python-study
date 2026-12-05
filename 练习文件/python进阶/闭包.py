#内部函数使用外部对象

#简单闭包
def outer(logo):
    def inner(msg):
        print(f"{logo}{msg}{logo}")
    return inner
fn1=outer("你好")
fn1("大家好")
#内部函数修改外部函数的值nonlocal
def outer2(num1):
    def inner2(num2):
        nonlocal num1
        num1+=num2
        print(num1)
    return inner2
fn2=outer2(10)
fn2(10)
fn2(10)
fn2(10)

#ATM取钱案例
money=0
def account_create(initial_account=0):
    def atm(num,deposit=True):
        nonlocal initial_account
        if deposit:
            initial_account+=num
            print(f"你存入{num}元,当前你的余额为{initial_account}")
        else:
            initial_account-=num
            print(f"你取出{num}元,你当前余额为{initial_account}")
    return atm
step1=account_create(100)
step1(100,True)







