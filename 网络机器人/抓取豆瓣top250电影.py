import requests
from bs4 import BeautifulSoup
import csv
headers={
    "User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/156.0.0.0 Safari/537.36 Edg/156.0.0.0"
}
movie_list=[]
for start_num in range(0,250,25):
    r=requests.get(f"https://movie.douban.com/top250?start={start_num}",headers=headers)
    soup=BeautifulSoup(r.text,"html.parser")
    items=soup.find_all("div",attrs={"class":"item"})
    for item in items:
        movie_title=item.find("span",attrs={"class":"title"})
        title=movie_title.string


        p=item.find("div",attrs={"class":"bd"}).find("p")
        text=p.text
        director=text.split("主演: ")[0].replace("导演: ","").strip()

        movie_list.append({"电影名":title,"导演":director})

with open("csv_date/豆瓣top250.csv","w",encoding="utf-8",newline="") as csvfile:
    writer=csv.DictWriter(csvfile,fieldnames=["电影名","导演"])
    writer.writeheader()
    writer.writerows(movie_list)
    print("写入成功")






