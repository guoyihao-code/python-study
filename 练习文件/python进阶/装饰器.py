#在不破环原有的函数下为函数添加新功能,也是闭包
#闭包的基础写法。。。。。糖完了
# def time_sleep():
#     import random
#     import time
#     print("睡眠中.......")
#     time.sleep(random.randint(5,10))
#
# def outer(func):
#     def inner():
#         print("我要睡觉了")
#         func()
#         print("我要起床了")
#     return inner
# step=outer(time_sleep)
# step()
from 练习文件.python进阶.闭包 import outer


#装饰器的快捷写法

def outer(func):
    def inner():
        print("我要睡觉了")
        func()
        print("我要起床了")
    return inner


@outer
def time_sleep():
    import random
    import time
    print("睡眠中.......")
    time.sleep(random.randint(5,10))
time_sleep()








