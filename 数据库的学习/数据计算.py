#1  map方法
from pyspark import SparkConf, SparkContext
import os
os.environ['PYSPARK_PYTHON']=r"D:\Apps\Python313\pythonw.exe"
conf=SparkConf().setMaster("local[*]").setAppName("test_spark")
sc=SparkContext(conf=conf)
rdd=sc.parallelize([1,2,3,4,5])
#将每一个元素扩大10倍
# def func(data):
#     return data*10
# rdd2=rdd.map(lambda x:x*10).map(lambda x:x+5)#必须有参数，有返回值.
# print(rdd2.collect())

#2 FlatMap方法 解除嵌套
# rdd3=sc.parallelize(["itheima itcast 666","itheima itheima itcast","python itheima" ])
# #将字符取出split
# rdd4=rdd3.flatMap(lambda x:x.split())
# print(rdd4.collect())

#3 reduceByKey算子，针对kv型rdd
# rdd5=sc.parallelize([('男',99),('男',88),('女',99),('女',66)])
# #求男生女生两组的和
# rdd6=rdd5.reduceByKey(lambda a,b:a+b)
# print(rdd6.collect())

#4 filter
rdd7=sc.parallelize([1,2,3,4,5])
rdd8=rdd7.filter(lambda  num:num%2==0)
print(rdd8.collect())



