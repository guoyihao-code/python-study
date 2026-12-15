import requests
headers={
    "User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/156.0.0.0 Safari/537.36 Edg/156.0.0.0"
    ,"referer":"https://www.bilibili.com/video/BV1iRknz5EHr/?trackid=web_pegasus_0.router-web-pegasus-2479516-f6fct.1797254441271.65&spm_id_from=333.1007.tianma.4-1-11.click"
}
url="https://innv413b.edge.mountaintoys.cn:4483/upgcxcode/08/10/44151931008/44151931008-1-100026.m4s?e=ig8euxZM2rNcNbdlhoNvNC8BqJIzNbfqXBvEqxTEto8BTrNvN0GvT90W5JZMkX_YN0MvXg8gNEV4NC8xNEV4N03eN0B5tZlqNxTEto8BTrNvNeZVuJ10Kj_g2UB02J0mN0B5tZlqNCNEto8BTrNvNC7MTX502C8f2jmMQJ6mqF2fka1mqx6gqj0eN0B599M=&uipk=5&oi=0x240e06300a001004e03ea7fa4921b58f&mid=0&trid=0000d063ea928b1748518c84ba579300046u&os=mcdn&og=hw&nbs=1&platform=pc&gen=playurlv3&deadline=1797261730&upsig=d1dba4f6ee44d2565ec54128ac85c37a&uparams=e,uipk,oi,mid,trid,os,og,nbs,platform,gen,deadline&mcdnid=50065409&sche=rspush&u=0.48&bvc=vod&nettype=0&bw=822720&lrs=100&V=v3.1.5.3&prs=1&buvid=D7C7EE6D-39AB-6B91-B6D6-9FD4D1C6524215806infoc&build=0&dl=0&f=u_0_0&qn_dyeid=1017b7c3e78f7ca70041f3fc6b1fed82&agrr=0&orderid=0,3"
response=requests.get(url,headers=headers)

open("视频/b站视频.mp4", "wb").write(response.content)


url="https://6u5bz77a.edge.mountaintoys.cn:4483/upgcxcode/08/10/44151931008/44151931008-1-30216.m4s?e=ig8euxZM2rNcNbdlhoNvNC8BqJIzNbfqXBvEqxTEto8BTrNvN0GvT90W5JZMkX_YN0MvXg8gNEV4NC8xNEV4N03eN0B5tZlqNxTEto8BTrNvNeZVuJ10Kj_g2UB02J0mN0B5tZlqNCNEto8BTrNvNC7MTX502C8f2jmMQJ6mqF2fka1mqx6gqj0eN0B599M=&uipk=5&oi=0x240e06300a001004e03ea7fa4921b58f&platform=pc&trid=0000d063ea928b1748518c84ba579300046u&gen=playurlv3&og=cos&mid=0&deadline=1797261730&nbs=1&os=mcdn&upsig=21b69147d50fd091524e38120943bd21&uparams=e,uipk,oi,platform,trid,gen,og,mid,deadline,nbs,os&mcdnid=50062857&sche=rspull&u=0.48&bvc=vod&nettype=0&bw=66684&lrs=100&V=v3.1.5.3&prs=2&agrr=0&buvid=D7C7EE6D-39AB-6B91-B6D6-9FD4D1C6524215806infoc&build=0&dl=0&f=u_0_0&qn_dyeid=1017b7c3e78f7ca70041f3fc6b1fed82&orderid=0,3"
response=requests.get(url,headers=headers)

open("视频/b站音频.mp3", "wb").write(response.content)


#合并
from moviepy import VideoFileClip,AudioFileClip
video=VideoFileClip("视频/b站视频.mp4")
audio=AudioFileClip("视频/b站音频.mp3")
final=video.with_audio(audio)
final.write_videofile("b站完整视频.mp4")