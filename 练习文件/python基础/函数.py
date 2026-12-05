"""
函数的传参方式
1 位置传参   顺序传参
2 关键字传参
3 默认参数
4 不定长参数
5 参数的类型
6 匿名函数
"""
def func1(name ,age ,city):
    print(f"hello my name is{name},I am {age} body and I come from{city}")

#位置传参
func1("xiaoming",18,"sheng zen")

#关键字传参  不要求顺序
func1(name="xiaoming",age=18,city="sheng zen")

#默认参数
def func2(name,age,city="sheng zen"):
    print(f"my name is {name},{age}years,come from{city}")
func2("xiaoming",18)

#不定长参数
def func3(*data):
    data_max=max(data)
    data_min=min(data)
    data_avg=sum(data)/len(data)#用round 保留1位小数
    return data_max ,data_min,round(data_avg,1)
print(func3(1,2,34,54,6,78,9,78))

#匿名函数 lambda 参数列表 ：函数体
add=lambda x,y:x+y
print(add(100,19))


my_list=["c++","c","java","python","go","rust"]
print(my_list)
my_list.sort(key=lambda a:len(a),reverse=True)#默认从小到大，True从大到小
print(my_list)















