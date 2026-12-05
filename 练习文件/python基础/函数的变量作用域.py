num=100
#函数内部 --局部变量
def circle_area(r):
    pi=3.14
    area=pi*r*r
    global num#改变全局变量
    num=1000
    print("num= ",num)#全局变量都可以访问
    return area
print(circle_area(10))
print(num)
