#所有函数合一版本
import math
import subprocess
import sys
import os
import re
import json
import time
import shutil
from PIL import Image
disc = r'f'
def inidir(path):
    if 
rawVid = disc+r':/vidprocess/rawVid'  # 原始文件夹
clips = disc+r':/vidprocess/clips'  # 截图文件夹（原来是放片段的）
need_delete = disc+r':/vidprocess/need delete'  # 看完删除待确认
splendid_clips = disc+r':/vidprocess/splendid clips'  # 精彩片段
duplicate = disc+r':/vidprocess/duplicate'  # 重复文件
splited = disc+r':/vidprocess/splited'  # 处理完的视频
shortvideo = disc+r':/vidprocess/shortvideo'
errorfile = disc+r':/vidprocess/errorfile'
tempthumb = disc+r':/vidprocess/tempthumb'  # ffmpeg截图输出位置
thumbnail_tr = disc+r':/vidprocess/thumbnail_tr'  # 拼装输出位置
'''2024 october 12 this time reconstruction '''
'''简单描述一下思路，这次重构主要是为了把之前用json-txt存的方式改成数据库，开始以为简单，但是检查一下发现有这样一些问题'''
'''2024年10月13日
改变原有TXT-json先生成再查询的模式，
先准备好光标，然后直接去MySQL里进行查询'''
disc = r"d"
# 因为用到的函数太多,数据做全局处理
# 这些先留着，一点一点替换 2024年10月13日
global conn,MD5_file, hinbandict, clipdur, dutime, widthnum, heightnum, sumsize, sumdur, unitsize, unitdur
with open('MD5_file.json', 'r') as mf:
    MD5_file = json.load(mf)
with open("hinbandict.json", "r") as hb:
    hinbandict = json.load(hb)







conn = mysql.connector.connect(
    host="localhost",
    user="your_username",
    password="your_password",
    database="your_database"
)
cursor = conn.cursor()
# Step 3: Write your SQL query to select a specific value based on the key
sql_query = "SELECT * FROM md5_file WHERE md5 = %s"

# Step 4: Execute the query (use a parameterized query to avoid SQL injection)
md5 = 1  # The key value you want to query
cursor.execute(sql_query, (user_id,))

# Step 5: Fetch the result
result = cursor.fetchone()  # Use fetchone() since we're expecting only one result

# Step 6: Print the result
print(result)

# Step 7: Close the cursor and connection
cursor.close()
conn.close()

print(result)


rawVid = disc + r":/vidprocess/rawVid"  # 原始文件夹
clips = disc + r":/vidprocess/clips"  # 截图文件夹(原来是放片段的)
need_delete = disc + r":/vidprocess/need delete"  # 看完删除待确认
wait_cut = disc + r":/vidprocess/wait cut"
splendid_clips = disc + r":/vidprocess/splendid clips"  # 精彩片段
duplicate = disc + r":/vidprocess/duplicate"  # 重复文件
splited = disc + r":/vidprocess/splited"  # 处理完的视频
shortvideo = disc + r":/vidprocess/shortvideo"
errorfile = disc + r":/vidprocess/errorfile"
tempthumb = disc + r":/vidprocess/tempthumb"  # ffmpeg截图输出位置
thumbnail_tr = disc + r":/vidprocess/thumbnail_tr"  # 拼装输出位置
processed = disc + r":/vidprocess/processed"
# r':/vidprocess/f'
oppath = rawVid
clipdur = 20  # 截取片段长度以秒计
sumsize, sumdur, unitsize, unitdur = (1, 1, 0, 0)
# 函数内多次复用的判断,单列简洁代码

def prestime():
    return time.strftime("%Y-%m-%d %H;%M")



def combine(*a):
    b = []
    for i in a:
        if not isinstance(i, str):
            b.append(str(i))
        else:
            b.append(i)
    return "".join(b)


def checkdir():
    dlist = [
        rawVid, clips, need_delete, wait_cut, splendid_clips, duplicate,
        splited, shortvideo, errorfile, tempthumb, thumbnail_tr, processed
    ]
    for d in dlist:
        "" if os.path.exists(d) else os.makedirs(d)


def timer(function):

    def wrapper(*args, **kwargs):
        startime = time.time()
        fc = function(*args, **kwargs)
        tc = time.time() - startime
        if tc < 2:
            print(function.__name__, " 用时：%f " % tc)
        else:
            print(function.__name__, " 用时：%d 分 %.3f 秒" % (tc // 60, tc % 60))
        return fc

    return wrapper


def timecost(startime, theme=""):
    tc = time.time() - startime
    if tc < 2:
        print(theme, " 用时：%f " % tc)
    else:
        print(theme, " 用时：%d 分 %.3f 秒" % (tc // 60, tc % 60))

class File:
    """属性filepath,dirname-路径,filename_ext-全名+扩展名,ext- 扩展名,
    filename-文件全名,size,type-文件类型,mdata-分辨率时长先运行方法获得属性##
    方法realname-实际名,c_md5-MD5,"""

    def __init__(self, filepath):
        self.filepath = filepath
        self.dirname = os.path.dirname(self.filepath)  # 路径
        self.filename_ext = os.path.basename(self.filepath)  # 全名+扩展名
        self.ext = os.path.splitext(self.filepath)[-1].lower()  # 扩展名
        self.filename = os.path.splitext(os.path.basename(
            self.filepath))[0]  # 文件全名
        t = re.findall("(.*?) *- (\w{32})", self.filename)
        if t == []:  # search file md5
            self.realname = self.filename
            self.md5 = ""
        else:
            self.realname = t[0][0]
            self.md5 = t[0][1]
        vid = [
            'mp4', 'wma', 'flv', 'mpg', 'avi', '3gp', 'mkv', 'mov', 'vob',
            'wmv', 'ts', 'rmvb', 'webm', 'rm'
        ]
        picture = ['jpg', 'jpeg', 'gif', 'png']
        if self.ext[1:] in vid:
            self.type = "video"
        elif self.ext[1:] in picture:
            self.type = "pic"
        else:
            self.type = "other"
        self.size = None
        self.width = None
        self.height = None
        self.duration = None

    def _md5(self):  # 提取或计算MD5
        if self.md5 == '':
            try:
                print("calculating MD5", self.realname, flush=True)
                result = subprocess.run(
                    ["certutil", "-hashfile", self.filepath, "MD5"],
                    stdout=subprocess.PIPE,
                    shell=True,
                )
                self.md5 = result.stdout.splitlines()[1].decode("utf-8")
                return self.md5
            except Exception as md5e:
                print("md5 error", md5e)
                return "error"

    def mdata(self):
        self.size = os.path.getsize(self.filepath)
        if self.type == "video":
            try:
                result = subprocess.getoutput([
                    "ffprobe",
                    "-v",
                    "error",
                    "-select_streams",
                    "v:0",
                    "-show_entries",
                    "stream=width,height,duration",
                    "-of",
                    "default=noprint_wrappers=1:nokey=1",
                    self.filepath,
                ])
                # 输出cmd运行结果-select_streams选择流,v:0是视频的意思,如果不选会有两个还有一个音频时间,
                # 流里有时间有分辨率,就不用原来的duration了,管道输出有\r\n太麻烦,改用这个,因为没用中文输出也无所谓
                width, height, duration = result.splitlines()[:3]
                self.width = int(width)
                self.height = int(height)
                if duration == "N/A":
                    self.duration = 0
                else:
                    self.duration = int(float(duration))
                return self.width, self.height, self.duration
            except Exception as e:
                print("e ", e)
                self.width, self.height, self.duration = (0, 0, 0)
                return self.width, self.height, self.duration
        elif self.type == "pic":
            img = Image.open(self.filepath)
            self.width = img.width
            self.height = img.height
            self.duration = 0
            return self.width, self.height, self.duration, self.size


class Pic(File):
    """picpath,dirname,filename,picname,vidname,position,pic_no,sum_num,pictype['thumb','inherit'],
    realname,pic_md5"""

    def __init__(self, picpath):
        super().__init__(picpath)  # 继承父类初始化
        pic_data = re.findall(
            "(.*?) *-  ?\[(\d\d;\d\d;\d\d)\]  ?(\d*) of (\d*).*?\.jpg",
            self.filename_ext,
        )
        if pic_data != []:
            self.vidname, self.position, pic_no, sum_num = pic_data[0]
            self.pic_no = int(pic_no)
            self.sum_num = int(sum_num)
            self.pictype = "thumb"
        elif re.findall(".*(\[\d\d;\d\d;\d\d\]).*\.jpg",
                        self.filename_ext) == []:
            self.pictype = "inherit"  # 加强筛选,有的早期截图格式不统一可能匹配不到




@timer
def pick_up(processed):  # 可以对子文件夹进行扫描
    """dealdirt, inheritlist 对当前目录进行扫描,拾取截图,根据现有图片,生成以视频路径为键值,截图字典列表为值的字典"""
    dealdirt, vidlist, thumbdirt, inheritlist = ({}, {}, {}, [])
    # vidlist, thumbdirt为中间匹配临时字典,vidlist是为了方便截图名字和带MD5视频名字匹配用的
    # 用完改用值(路径)做键值输出,thumbdir直接写进字典内合并输出,这样就可以直接进行删除
    flist = os.walk(processed)
    for path, folder, objs in flist:  # 对文件进行过滤分拣
        for obj in objs:
            f = os.path.join(path, obj)
            file = File(f)
            if (file.type == "video"):  # 把视频名字进行拆分,主要是为了方便查找,提高效率,如果有重名再说
                vidlist.update({file.realname: file.filepath})
            elif file.ext == ".jpg":
                pic = Pic(f)
                if pic.pictype == 'thumb':  # 加入字典,字典以视频名做key,内涵截图列表&截图总张数一次性返回提高效率
                    if pic.vidname not in thumbdirt:  # 检查是否是首张图片#首张加入应有总张数,后续不再加
                        thumbdirt.update({
                            pic.vidname: {
                                'thumblist': {
                                    pic.pic_no: pic.filepath
                                },
                                'sum_num': pic.sum_num
                            }
                        })
                    else:
                        thumbdirt[pic.vidname]["thumblist"].update(
                            {pic.pic_no: file.filepath})
                elif pic.pictype == "inherit":  # 原生图片存放
                    inheritlist.append(file.filepath)
    for vidname in thumbdirt.keys():  # 检查图片对应的视频,因为图片少视频多
        if vidname in vidlist:
            dealdirt.update({vidlist[vidname]: thumbdirt[vidname]})
    with open(processed + "/dealdirt.json", "w+") as sp:
        json.dump(dealdirt, sp, indent=4)
    return dealdirt, inheritlist


def make_score(dirt: dict):
    """输入截图列表,根据列表生成精彩片段字典列表"""
    thumbdirt_str = dirt["thumblist"]
    thumbdirt = {}
    if len(thumbdirt_str) < 4:
        return {1: "00;00;00 - 00;00;00"}
    for thumbkey in thumbdirt_str.keys():
        newkey = int(thumbkey)
        thumbdirt.update({newkey: thumbdirt_str[thumbkey]})
    keylist = list(thumbdirt.keys())
    minkey = min(keylist)
    maxkey = max(keylist[:-1])

def sql_query(column,value):
    '查询数据库返回结果列表，如果没有返回空列表'
    sql_syntax = f"SELECT * FROM md5_file WHERE {column} = %s"
    cursor.execute(sql_syntax, (value,))
    results = cursor.fetchall()
    #cursor.close()
    #conn.close()
    return results
def sql_update(column,value,md5):
    sql_syntax=f"UPDATE md5_file SET {column} = %s WHERE md5 = %s"
    cursor.execute(sql_syntax, (value,md5))

def move(file, destination="", headreason="", endreason=""):
    '''输入完整文件路径,内置拆分,目标文件夹,原因可选跳过写空,
    带输出路径检测没有则创建'''
    # 增加适配性,可以带路径输入
    if isinstance(file, str):
        file = File(file)
    if file.dirname == destination:
        return
    headreason = "" if headreason == "" else headreason + " - "
    endreason = "" if endreason == "" else " - " + endreason
    if file.md5 == "" or endreason == " - " + file.md5:
        end = ""
    else:
        end = " - " + file.md5
    new_filename = headreason + file.realname + endreason + end + file.ext
    new_path = os.path.join(destination, new_filename)
    "" if os.path.exists(destination) else os.makedirs(destination)
    shutil.move(file.filepath, new_path)


def move_sub(tup):
    file, destination, headreason, endreason = tup
    move(file, destination, headreason, endreason)


def multi_move(lists: list, destination: str, headreason="", endreason=""):
    tuplist = [(file, destination, headreason, endreason) for file in lists]
    if __name__ == "__main__":
        pool = multiprocessing.Pool()
        pool.map(move_sub, tuplist)
        pool.close()
        pool.join()

def delete_op():
    """根据截图回写文件为删除、待裁切"""
    dealdirt, inheritlist = pick_up(processed)
    splendid_dirt = {}
    global sumsize, sumdur
    for vidpath in dealdirt.keys():
        file = File(vidpath)
        sumsize = sumsize + file.filesize  # 大小计数器
        sumdur = sumdur + file.duration  # 时长计数器
        result = sql_query(file.md5)
        sql_update("process_time", prestime(), md5)  #更新数据
        detail = MD5_check(file)[1]  # 此函数确保无论是否在库都能录入
        sum_num = dealdirt[vidpath]["sum_num"]  # 截图应有总数
        thumbdirt = dealdirt[vidpath]["thumblist"]  # 截图地址列表
        real_num = len(thumbdirt)
        if real_num == sum_num:
            sql_update("status", "deleted", md5)  #更新数据
            move(file, need_delete)
            multi_move(list(thumbdirt.values()), need_delete, "", "")
        elif real_num < sum_num:
            print(file.realname, flush=True)
            exdirt = make_score(dealdirt[vidpath])
            sql_update("status", "need_cut_splendid_clips", md5)  #更新数据
            move(file, wait_cut)
            multi_move(list(thumbdirt.values()), wait_cut + "/thumb", "", "")
            splendid_dirt.update(
                {os.path.join(wait_cut, file.filename_ext): exdirt})
            # 因为这个相比截取的省去了一次字典循环,所以不单独写小函数
        else:
            print("somewrong with count,please check", vidpath)
    print("moving inherit pic..")
    for picpath in inheritlist:
        file = File(picpath)
        #detail = MD5_check(file)[1]  # 因为是双循环所以独立更新detail

        detail.update({"status": "deleted", "process_time": prestime()})
        MD5_file.update({file.md5: detail})
        move(file, need_delete)
    try:
        with open(wait_cut + "/splendid clips.json", "r") as dictionary_file:
            dictionary = json.load(dictionary_file)
            dictionary.update(splendid_clips)
    except:  # noqa: E722
        print("write a new dictionary")
    with open(wait_cut + "/splendid clips.json", "w+") as sp:
        json.dump(splendid_dirt, sp, indent=4)
    print("总时长：%dH %dM %dS" % (sumdur // 3600, sumdur // 60 % 60, sumdur % 60))
    print("总大小：%.2f GB,单位大小：%.2f MB/min" % ((sumsize / 1073741824),
                                            (sumsize / sumdur / 17476.26)))
    # return splendid_dirt
