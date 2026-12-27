import requests
headers={
    "User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/156.0.0.0 Safari/537.36 Edg/156.0.0.0"
    ,"Referer":"https://4kwallpapers.com/",
"Accept": "image/avif,image/webp,image/apng,image/*,*/*;q=0.8",
}

response=requests.get("https://4kwallpapers.com/images/walls/thumbs_3t/28766.jpg")
with open("./图片/壁纸图片2.jpeg","wb",)as f:
    f.write(response.content)