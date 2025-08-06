import json
import time
import hashlib
import requests
from functools import reduce
from urllib.parse import urlencode

import os
import re

import logging
logger = logging.getLogger(__name__)

class VideoDownloader:
    def __init__(self, cookie) -> None:
        # WBI 签名所需的密钥，B站会定期更换，此为某一时间点的值
        # 此处硬编码的值可能会失效，更稳妥的做法是每次从 nav 接口动态获取
        self.MIXIN_KEY_ENC_TAB = [
            46, 47, 18, 2, 53, 8, 23, 32, 15, 50, 10, 31, 58, 3, 45, 35, 27, 43, 5, 49,
            33, 9, 42, 19, 29, 28, 14, 39, 12, 38, 41, 13, 37, 48, 7, 16, 24, 55, 40,
            61, 26, 17, 0, 1, 60, 51, 30, 4, 22, 25, 54, 21, 56, 59, 6, 63, 57, 62, 11,
            36, 20, 34, 44, 52
        ]

        self.cookie = cookie
        self.headers = {
            "Accept": "*/*",
            "Accept-Encoding": "gzip, deflate, br, zstd",
            "Accept-Language": "zh-CN,zh;q=0.9",
            "Cookie": "buvid3=04B70333-C78C-338B-1BB8-262A971EB5B024443infoc; b_nut=1734703824; _uuid=7E105C73C-8B4D-FA19-FCFB-FAE1D2853B6C25417infoc; rpdid=|(k|kmkmkmuu0J'u~JR~|J)Jk; enable_web_push=DISABLE; buvid4=C7FC2DF9-04A0-A99B-B29F-1F300DC6700B76317-024071000-ZhLgmqllRQoFO7Joi4Yu3Q%3D%3D; buvid_fp_plain=undefined; LIVE_BUVID=AUTO5517374762065872; hit-dyn-v2=1; enable_feed_channel=ENABLE; PVID=1; theme-tip-show=SHOWED; theme-avatar-tip-show=SHOWED; theme-switch-show=SHOWED; fingerprint=27eacf094bf209ab1fdd88119861baa1; buvid_fp=27eacf094bf209ab1fdd88119861baa1; home_feed_column=5; CURRENT_QUALITY=80; header_theme_version=OPEN; browser_resolution=1800-1038; bp_t_offset_3546874558548287=1089515993337692160; DedeUserID=314065771; DedeUserID__ckMd5=0e195b6356a7e438; share_source_origin=COPY; bsource=share_source_copy_link; bili_ticket=eyJhbGciOiJIUzI1NiIsImtpZCI6InMwMyIsInR5cCI6IkpXVCJ9.eyJleHAiOjE3NTM0NDc3NTcsImlhdCI6MTc1MzE4ODQ5NywicGx0IjotMX0.7h7UDbuwsPF7ySA2zvwpflNGUSjSh8Hnji6X0EAqzYE; bili_ticket_expires=1753447697; SESSDATA=41ec309d%2C1768740558%2Cc443a%2A72CjCLB9bO6sbfHATd6e2IGbmVixL4TX2un8cvx8NYjuZlVy52f7e87gduTq2nRKQUbw8SVk9fQ1M4ZGlBcjVQVVZvZHkxSm42NEhuZldZY1J0bFF0em9tUGlNVWxGeG1YZ2kzRER0LVl5X1J2XzBjM2dsRU1pWGpEd0pCWTViUWNRVWViUE1SdjRRIIEC; bili_jct=add9a8c5c521b1d5524ecd48ffe989ca; sid=8ogwbr4l; bp_t_offset_314065771=1092847762677956608; b_lsid=D791E85B_1983CC8FACE; CURRENT_FNVAL=2000", # 关键Cookie
            # "Cookie": self.cookie,
            "Origin": "https://space.bilibili.com",
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36",
        }

        self.get_space_video_info_base_api = "https://api.bilibili.com/x/space/wbi/arc/search"


        self.info_api = "http://api.bilibili.com/x/web-interface/view"

        self.header = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/108.0.0.0 Safari/537.36',
        }

        SESSDATA = "" 
        API = {
           
            "play_url": "http://api.bilibili.com/x/player/playurl"
        }

    
    def get_space_video_info(self, space_id: str, page: int = 1, page_end: int = 1) -> list:
        """获取空间视频信息"""
        info = []

        for pn in range(page, page_end + 1):
            base_params = {
                'mid': space_id,
                'pn': f"{pn}",
                'ps': '40',
                'tid': '0',
                'order': 'pubdate',
                'keyword': '',
                'platform': 'web',
                'web_location': '333.1387',
                'order_avoided': 'true',
                'special_type': '',
                'index': '0',
                'dm_img_list': '[]',
                'dm_img_str': 'V2ViR0wgMS4wIChPcGVuR0wgRVMgMi4wIENocm9taXVtKQ',
                'dm_cover_img_str': 'QU5HTEUgKEFwcGxlLCBBTkdMRSBNZXRhbCBSZW5kZXJlcjogQXBwbGUgTTQsIFVuc3BlY2lmaWVkIFZlcnNpb24pR29vZ2xlIEluYy4gKEFwcGxlKQ',
                'dm_img_inter': '{"ds":[],"wh":[3491,1732,99],"of":[256,512,256]}'
            }
            # 2. 对参数进行WBI签名，得到最终的请求参数
            signed_params = self.sign_params(base_params)
            headers = self.headers.copy()
            headers["Referer"] = f"https://space.bilibili.com/{space_id}/video"

            response = requests.get(self.get_space_video_info_base_api, params=signed_params, headers=headers)
            if response.status_code != 200:
                logger.error(f"请求失败: space_id:{space_id}, page:{pn}, Status Code: {response.status_code}")
                continue

            response_json = response.json()

            if response_json["code"] == 0:
                logger.info(f"请求成功: space_id:{space_id}, page:{pn}")
                info.extend(response_json["data"]["list"]["vlist"])

        return info

    def get_video_info(self, bvid: str) -> dict:
        """获取视频信息"""
        logger.info(f"获取视频信息: bvid:{bvid}")
        params = {'bvid': bvid}
        try:
            header = self.header.copy()
            header["Referer"] = f"https://www.bilibili.com/video/{bvid}"
            response = requests.get(self.info_api, params=params, headers=header, cookies=self.cookie)
            response.raise_for_status()
            data = response.json()
            if data['code'] == 0:
                cid = data['data']['cid']
                title = data['data']['title']
                # 清理标题中的非法字符，使其能作为文件名
                clean_title = re.sub(r'[\\/:*?"<>|]', '_', title)
                logger.info(f"[进程 {os.getpid()}]    - 视频标题: {title}")
                logger.info(f"[进程 {os.getpid()}]    - 视频CID: {cid}")
                return cid, clean_title
            else:
                print(f"[进程 {os.getpid()}]    - [错误] 获取视频信息失败: {data['message']}")
                return None, None
        except requests.RequestException as e:
            print(f"[进程 {os.getpid()}]    - [错误] 网络请求失败: {e}")
            return None, None

    def get_download_urls(self, bvid: str, cid: int) -> tuple:
        """获取视频下载URL"""
        params = {
            'bvid': bvid,
            'cid': cid,
            'qn': 112,
            'type': '',
            'otype': 'json',
            'fourk': 1,
            'fnver': 0,
            'fnval': 16,
        }

    async def async_download(self, url: str) -> None:
        pass

    def download(self, bvid: str) -> None:
        cid, title = self.get_video_info(bvid)
        if not cid:
            return
        
        video_url, audio_url = self.get_download_urls(bvid, cid)
        if not (video_url and audio_url):
            return


    def sign_params(self,params: dict):
        """为请求参数进行 WBI 签名"""
        img_key, sub_key = self.get_wbi_keys()
        mixin_key = self.get_mixin_key(img_key + sub_key)
        
        # 添加 wts 时间戳
        curr_time = round(time.time())
        params['wts'] = curr_time
        
        # 按照 key 重排参数
        params = dict(sorted(params.items()))
        
        # 过滤 value 中的 "!'()*" 字符
        for k, v in params.items():
            v = str(v)
            v = ''.join(filter(lambda char: char not in "!'()*", v))
            params[k] = v
            
        # 序列化并计算 w_rid
        query = urlencode(params)
        w_rid = hashlib.md5((query + mixin_key).encode()).hexdigest()
        params['w_rid'] = w_rid
        
        return params

    def get_mixin_key(self, orig: str):
        """对 imgKey 和 subKey 进行字符顺序打乱"""
        return reduce(lambda s, i: s + orig[i], self.MIXIN_KEY_ENC_TAB, '')[:32]

    def get_wbi_keys(self):
        """动态获取最新的 img_key 和 sub_key"""
        try:
            resp = requests.get('https://api.bilibili.com/x/web-interface/nav', headers={
                'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36'
            })
            resp.raise_for_status()
            json_content = resp.json()
            img_url = json_content['data']['wbi_img']['img_url']
            sub_url = json_content['data']['wbi_img']['sub_url']
            img_key = img_url.rsplit('/', 1)[1].split('.')[0]
            sub_key = sub_url.rsplit('/', 1)[1].split('.')[0]
            return img_key, sub_key
        except Exception as e:
            print(f"获取WBI密钥失败: {e}, 将使用硬编码的密钥。")
            # 如果获取失败，返回一组备用密钥
            return "7cd084941338484aae1ad9425b84077c", "4932caff0ff746eab6f01bf08b70ac45"