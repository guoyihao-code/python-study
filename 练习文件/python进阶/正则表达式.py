import re
#match 从头匹配,只检验头部
s="guo yi hao"
result=re.match("guo",s)
print(result)
# print(result.group())
# print(result.span())
#search 从前往后，找到就停止,找不到返回None
s2=" ni hao guo yi hao"
result2=re.search("guo",s2)
print(result2)
#findall 找到全部
s3=" ni hao guo guo yi guo"
result3=re.findall("guo",s3)
print(result3)