# srun_api.py
import requests
import json
import time
import socket
from config import BASE_URL, AC_ID, USERNAME, PASSWORD, TIMEOUT
from srun_crypto import get_md5_hash, srun_encode_user_info, get_chksum


def get_local_ip():
    """自动获取本机局域网 IPv4"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


def _parse_jsonp(text):
    """提取 JSONP 括号内的真实 JSON 数据"""
    return json.loads(text[text.find('(') + 1: text.rfind(')')])


def check_online(ip):
    """检测当前是否在线"""
    url = f"{BASE_URL}/cgi-bin/rad_user_info"
    params = {"callback": f"jQuery_{int(time.time() * 1000)}", "ip": ip, "_": int(time.time() * 1000)}
    try:
        resp = requests.get(url, params=params, timeout=TIMEOUT)
        data = _parse_jsonp(resp.text)
        return data.get("error") == "ok" or "user_name" in data
    except Exception:
        return False


def _get_token(ip):
    """获取 Token 挑战码"""
    url = f"{BASE_URL}/cgi-bin/get_challenge"
    params = {"callback": f"jQuery_{int(time.time() * 1000)}", "username": USERNAME, "ip": ip,
              "_": int(time.time() * 1000)}
    resp = requests.get(url, params=params, timeout=TIMEOUT)
    data = _parse_jsonp(resp.text)
    if data.get("error") == "ok": return data["challenge"]
    raise Exception(f"获取 Token 失败: {data}")


def login(ip):
    """执行登录操作"""
    try:
        token = _get_token(ip)
        hmd5 = get_md5_hash(PASSWORD, token)
        password_enc = "{MD5}" + hmd5

        info_dict = {"username": USERNAME, "password": PASSWORD, "ip": ip, "acid": AC_ID, "enc_ver": "srun_bx1"}
        info_enc = srun_encode_user_info(info_dict, token)

        n, t = 200, 1
        chksum = get_chksum(token, USERNAME, hmd5, AC_ID, ip, n, t, info_enc)

        login_url = f"{BASE_URL}/cgi-bin/srun_portal"
        params = {
            "callback": f"jQuery_{int(time.time() * 1000)}", "action": "login", "username": USERNAME,
            "password": password_enc, "os": "Windows 10", "name": "Windows", "nas_ip": "",
            "double_stack": "0", "chksum": chksum, "info": info_enc, "ac_id": AC_ID,
            "ip": ip, "n": str(n), "type": str(t), "captchaVal": "", "_": int(time.time() * 1000)
        }

        resp = requests.get(login_url, params=params, timeout=TIMEOUT)
        res_data = _parse_jsonp(resp.text)

        if res_data.get("suc_msg") == "login_ok" or res_data.get("error") == "ok" or res_data.get("res") == "ok":
            return True, "登录成功"
        else:
            return False, res_data.get('error_msg') or res_data.get('suc_msg')

    except Exception as e:
        return False, str(e)