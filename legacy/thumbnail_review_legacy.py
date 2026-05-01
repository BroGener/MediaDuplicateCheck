
import subprocess
import sys
import os
import re
import json
import time
import shutil
disc = r'e'#视频位置
rawVid = r':\vidprocess\rawVid'
clips = r':\vidprocess\clips'
cutedVid_o = r':\vidprocess\cutedVid'
need_delete_o = r':\vidprocess\need delete'
splendid_clips_o = r':\vidprocess\splendid clips'
duplicate_o = r':\vidprocess\duplicate'
splited_o = r':\vidprocess\splited'
shortvidpath_o = r':\vidprocess\shortvideo'
errorfile_o = r':\vidprocess\errorfile'
need_cut_splendid_o = r':\vidprocess\need cut splendid'
processed_o = r':\vidprocess\processed'
thumbnail_images_o=r':\vidprocess\thumbnail_images'
 
rawpath = disc + rawVid
clipsdir = disc + clips
cutedVid = disc + cutedVid_o
need_delete = disc + need_delete_o
splendid_clips = disc + splendid_clips_o
duplicate = disc + duplicate_o
splited = disc + splited_o
shortvidpath = disc + shortvidpath_o
errorfile = disc + errorfile_o
need_cut_splendid = disc + need_cut_splendid_o
processed = disc + processed_o
thumbnail_images=r'e' + thumbnail_images_o#单独改 截图位置
ext = 'mp4|wma|avi|3gp|mkv|mov|vob|wmv|ts'
oppath = processed

def splitext(filenameext):
    ext = ['mp4', 'wma', 'flv','mpg', 'avi', '3gp', 'mkv',
       'mov', 'vob', 'wmv', 'ts', 'rmvb','rm']
    basename = os.path.basename(filenameext)  # 增加适配性，可以带路径输入
    filext = os.path.splitext(basename)[-1].lower()
    # print('fext',filext)
    vidname = os.path.splitext(basename)[0]
    if filext[1:] in ext:
        return 'video', vidname, filext
    elif filext[1:] in ['jpg','jpeg','gif','png']:
        return 'pic', vidname, filext
    else:
        return 'other', vidname, filext

def delspan(name):
    l = []
    c = 0
    span = ['hhd800.com@', 'ahhd800.com', '[7sht.me]', '[44x.me]', '[22sht.me]', '18bt.net_',
            '[b.r.sn.cn/nBWpry]', '[99u.me]', '[Thz.la]', '[THZu.Cc]', '[ThZu.Cc]', 'HD-']
    # print('delspan,name',name)
    fc = name.upper().find('FC2')
    pondo = name.upper().find('1PONDO')  # 227766.xyz 1pondo-030923_001
    # print(pondo)
    carib = name.upper().find('CARIB')  # 121313-499-carib-high_1,.mp4
    # print(carib)
    # fc处理
    if fc != -1:
        f = re.findall('.*FC2-? ?PPV-? ?(\d{6,7})-? ?(\d?).*', name, re.I)
        # print(f)
        if f != []:
            if f[0][1]:
                print(2)
                n = 'FC2-PPV-'+f[0][0]+'-'+f[0][1]
                print('fc1', n)
                return n
            else:
                n = 'FC2-PPV-'+f[0][0]
                print('fc2', n)
                return n
        else:
            return ''
    # 一本道处理
    elif pondo != -1 or carib != -1:
        print('pondo,name', name)
        ty1 = re.findall('.*?(\d{6}-\d{3})-([carib|1pondo]*).*', name, re.I)
        print('ty1', ty1)
        ty2 = re.findall(
            '.*?([carib|1pondo]*?)-(\d{6}[_|-]\d{3}).*', name, re.I)
        print('ty2', ty2)
        if ty1 != []:
            if ty1[0][1].lower() == 'carib' or ty1[0][1].lower() == '1pondo':
                n = ty1[0][1]+'-'+ty1[0][0]
                print('n ty1', n)
                return n
            else:
                n = ty2[0][0]+'-'+ty2[0][1]
                print('n ty2', n)
                return n
        elif ty2:
            n = ty2[0][0]+'-'+ty2[0][1]
            print('n ty2', n)
            return n
    else:
        for s in span:
            i = name.find(s)
            if i == 0:
                a = name.replace(s, '').upper()
                # print('a',a)
                c = 1
        if c:
            n = re.findall('([A-Z]{3,5}-?\d*).*', a)  # 抽出番号本体
            if n:
                n = n[0]  # 如果有结果返回结果
                # return n
                # print('n', n)
                return n
            else:
                n = a
                check = re.findall('^[a-zA-Z]{2,5}-\d+$', n)  # 看看是不是多字数番号
                if check:
                    return n
                else:
                    return ''
                # return a

        else:
            n = re.findall('.*?([a-zA-Z]{2,5})?-?(\d\d*)?.*', name)  # 应对无横线番号
            if n[0][0] != '':
                n = n[0][0]+'-'+n[0][1]
                n = n.upper()
                # print('findall(.*?([a-zA-Z]{2,5})?-?(\d\d*)?.*,n2', n)
                check = re.findall('^[a-zA-Z]{2,5}-\d+$', n)
                if check:
                    return n
                else:
                    return ''
            else:
                return ''
                # print('n2',n)


def thumbfliter(picname):  # 因为这个正则用的太多，所有单拿出来
    vidname = re.findall(
        '(.*) -  ?\[\d\d;\d\d;\d\d\]  ?\d* of \d*\.jpg', picname)
    if vidname != []:
        return vidname[0]
    else:
        return ''
# 先去掉所有时间戳合并截图名字，提供一个只有视频名的列表，这样直接用视频名查列表，加快运行速度


def existthumbvid():
    thumblist = os.listdir(thumbnail_images)
    existthumblist = [thumbfliter(thumblist[0])]
    inheritlist = []
    i = 1
    for pic in thumblist[1:]:#
        presentpic = thumbfliter(pic)#取出缩略图的视频名字
        #print(presentpic, end='  ', flush=True)
        priorpic = thumbfliter(thumblist[i-1])#取出下一张缩略图的视频名字
        #print(priorpic)
        i=i+1#如果和后面一张不同则记录，相同就跳过
        if presentpic != priorpic and presentpic != '':
            #print('append')
            existthumblist.append(presentpic)
        elif presentpic == '':#自带图片匹配不到
            inheritlist.append(pic)
    return existthumblist, inheritlist

 
def pickup(oppath, filenameext, existthumblist, inheritlist):
    startime = time.time()
    #filetype,filname,ext= splitext(filenameext)
    filename = os.path.splitext(filenameext)[0]
    t = re.findall('(.*)?'+' - '+'(\w{32})', filename)
    if t != []:  # search file md5
        vidname, md5 = t[0]
    else:
        print('重新入库该视频 ',  filenameext)
        shutil.move(oppath + '/' + filenameext, errorfile + '/' + filenameext)
        return
    if vidname in existthumblist:  # 用列表hash检查是否有该视频截图
        thumblist = os.listdir(thumbnail_images)
        picklist_thumb = []
        picklist_inherit = []
        for thumb in thumblist:  # 筛选出视频对应的截图
            if thumbfliter(thumb) == vidname:
                picklist_thumb.append(thumb)
        print(vidname, '视频对应的截图%.2f s' %
              (time.time() - startime), end='  ', flush=True)
        for pic in inheritlist:  # 筛选出视频原生图片
            if pic.find(vidname) == 0:
                picklist_inherit.append(pic)
        #print(len(inheritlist))
        print('原生图片%.2f s' % (time.time() - startime))
        dealpiclist = picklist_thumb+picklist_inherit
        #print(len(dealpiclist))
        # 列表已经筛选过，所以不在匹配名字，因为名字里有（）会导致匹配失败
        thumbnum = re.findall(
            '.* -  ?\[\d\d;\d\d;\d\d\]  ?\d* of (\d*) ?\.jpg', picklist_thumb[0])[0]
        # 检查截图数量
        if int(thumbnum) == len(picklist_thumb):
            status = 'deleted'
            dirpath = oppath[0]+need_delete_o
        elif int(thumbnum) > len(picklist_thumb):
            status = 'need_cut_splendid_clips'
            dirpath = oppath[0]+need_cut_splendid_o
        else:
            print(filenameext,'有错误')
            return 0,0
        for picname in dealpiclist:
            #print(picname)
            shutil.move(thumbnail_images + '/' +
                        picname, dirpath + '/' + picname)
        print('移动%d pics 截图到 %s 用时 %.2f' % (len(dealpiclist), status,
              (time.time() - startime)), end='  ', flush=True)
        if md5 in MD5_file:  # 回写数据库，有时候数据库会丢，补一下数据
            MD5_file[md5]['status'] = status
            MD5_file[md5]['process_time'] = time.strftime('%Y-%m-%d %H;%M')
            duration=MD5_file[md5]['duration']
            filesize=MD5_file[md5]['filesize']
            with open('MD5_file.json', 'w+') as mf:
                json.dump(MD5_file, mf, indent=4)
        else:
            hinban = delspan(filenameext)
            nfilename = filenameext
            thumbdir = oppath + '/thumb'+os.path.exists(filenameext)[-1]
            filesize = os.path.getsize(thumbdir)
            originaldir = oppath + '/' + filenameext
            os.rename(originaldir, thumbdir)
            batinfo = "ffmpeg -i " + '"' + thumbdir + '"'  # 拼接ffmpeg语句
            fileBatDir = '"' + thumbdir + '"'
            result = subprocess.getoutput(batinfo)  # 输出cmd运行结果
            index = result.find('Duration')  # 定位时间在文本位置.
            os.rename(thumbdir, oppath + '/' + filenameext)
            duration = result[index+10:index+21]  # 偏移
            detail = {'filename': filenameext, 'create_time': time.strftime('%Y-%m-%d %H;%M'),
                      'process_time': time.strftime('%Y-%m-%d %H;%M'), 'filesize': filesize,
                      'duration': duration, 'status': status, 'splendid_clips': {},
                      'reason': {}, 'thumbpic': [], 'hinban': hinban}
            print('detail', detail)
            MD5_file.update({md5: detail})
            with open('MD5_file.json', 'w+') as mf:
                json.dump(MD5_file, mf, indent=4)
        secdur=int(duration[0:2])*3600+int(duration[3:5])*60+int(duration[6:8])
        shutil.move(oppath + '/' + filenameext,
                    dirpath + '/' + filenameext)  # 移动视频
        print('移动视频%.2f s' % (time.time() - startime))
        return secdur,filesize
    else:
        return 0,0    
        
      # 取秒
    
def delpic(inheritlist):
    for pic in inheritlist:
        t = re.findall('(.*)?'+' - '+'(\w{32})', pic)
        if t != []:  # search file md5
            vidname, md5 = t[0]
            MD5_file[md5]['process_time']= time.strftime('%Y-%m-%d %H;%M')
            MD5_file[md5]['status']= 'deleted'
            shutil.move(oppath + '/' + pic,
                    need_delete + '/' + pic)


# seek video file
shutil.copy('MD5_file.json', 'dbbackup\MD5_file (' +
            time.strftime('%Y-%m-%d %H;%M')+'-picktodelete).json')
with open('MD5_file.json', 'r+') as mf:
    MD5_file = json.load(mf)
startime = time.time()
sumdur = 0
sumsize = 0
existthumblist, inheritlist = existthumbvid()
print('生成图片列表%.2f s' % (time.time() - startime))
delpic(inheritlist)
for disc in ['e', 'f','g']:  # ['e','f','g','i']
    oppath = disc + processed_o
    '''need_delete = disc + need_delete_o
    errorfile = disc + errorfile_o
    need_cut_splendid_clips = disc + need_cut_splendid'''
    flist = os.listdir(oppath)
    for filenameext in flist:
        startime = time.time()
        secdur,filesize =pickup(oppath, filenameext, existthumblist, inheritlist)
        '''try:
            secdur,filesize =pickup(oppath, filenameext, existthumblist, inheritlist)
        except:
            print('something wrong')
            pass'''
        sumdur=sumdur+secdur
        sumsize=sumsize+filesize
        # move video to corresponding directory
        # move filefloder to check delete

        # print(piclist)
print('删除时长：%dH %dM %dS' % (sumdur//3600, sumdur//60 % 60, sumdur % 60))
print('总大小：%.2f GB' % (sumsize/1073741824))
print('单分钟大小：%.2f MB' % (sumsize/(sumdur+1)*60/1048576))
