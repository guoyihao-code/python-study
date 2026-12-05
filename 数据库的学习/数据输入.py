from pyspark import SparkConf,SparkContext
conf=SparkConf().setMaster("local[*]").setAppName("test_spark_app")
#基于sparkconf创建sparkcontext对象
sc=SparkContext(conf=conf)

#数据输入
#rdd 就像数据容器一样是一个数据集，有很多方法


#1将python数据容器变为rdd
# rdd1=sc.parallelize([1,2,3,4,5,6])
# rdd2=sc.parallelize((1,2,3,4))
# rdd3=sc.parallelize("abcdefg")
# rdd4=sc.parallelize({1,2,3,4,5,6})
# rdd5=sc.parallelize({"key1":"value1","key2":"value2"})
# print(rdd1.collect())#看rdd的内容需要collect
# print(rdd2.collect())
# print(rdd3.collect())
# print(rdd4.collect())
# print(rdd5.collect())
#2读取文件转换为rdd
rdd=sc.textFile(r"C:\Users\21062\Desktop\test.txt")
print(rdd.collect())

