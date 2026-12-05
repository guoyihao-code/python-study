#单例模式
# class Tool:
#     pass
# s1=Tool()
# s2=Tool()
# print(id(s1))
# print(id(s2))两个不同的地址
from tools import str_tool
s1=str_tool
s2=str_tool
print(id(s1))
print(id(s2))#两个地址完全一样
#工厂模式
class Person:
    pass
class Student(Person):
    pass
class Teacher(Person):
    pass
class Worker(Person):
    pass
class FactoryPerson:
    def get_person(self,p_type):
        if p_type=='w':
            return Worker()
        elif p_type=='s':
            return Student()
        else:
            return Teacher()
pf=FactoryPerson()
worker=pf.get_person('w')

