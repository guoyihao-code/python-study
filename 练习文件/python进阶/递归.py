import os
print(os.listdir("D:/"))#显示d盘文件的全部文件夹
print(os.path.isdir("D:/"))#判断路径是否为文件夹
print(os.path.exists("D:/"))#判断路径是否存在
def find(path):
    file_list=[]
    if os.path.exists(path):
        for f in os.listdir():
            new_path=path+"/"+f
            if os.new_path.isdir(new_path):
                file_list+=find(new_path)
            else:
                file_list.append(new_path)
    else:
        print("文件不存在")
        return []
    return file_list