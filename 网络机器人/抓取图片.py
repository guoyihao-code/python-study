import requests

headers={
    "User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/156.0.0.0 Safari/537.36 Edg/156.0.0.0"
}

url="https://pic.3gbizhi.com/uploads/20261209/2fe38c9d48da1b6d1dbd47a893c0df1a.webp"
response=requests.get(url,headers=headers)
with open("图片/壁纸图片.webp", "wb") as f:
    f.write(response.content)