# srun_crypto.py
import base64
import hashlib
import json

# 深澜魔改 Base64 的编码表
ALPHA = "LVoJPiCN2R8G90yg+hmFHuacZ1OWMnrsSTXkYpUq/3dlbfKwv6xztjI7DeBE45QA"

def _s(a, b):
    """深澜魔改 Base64 的辅助函数"""
    v = []
    for i in range(0, len(a), 4):
        v.append(
            ord(a[i]) |
            (ord(a[i+1]) << 8 if i+1 < len(a) else 0) |
            (ord(a[i+2]) << 16 if i+2 < len(a) else 0) |
            (ord(a[i+3]) << 24 if i+3 < len(a) else 0)
        )
    if b: v.append(len(a))
    return v

def _l(a, b):
    """深澜魔改 Base64 的辅助函数"""
    d = len(a)
    c = (d - 1) << 2
    if b:
        m = a[d - 1]
        if m < c - 3 or m > c: return None
        c = m
    for i in range(d):
        a[i] = chr(a[i] & 0xff) + chr((a[i] >> 8) & 0xff) + chr((a[i] >> 16) & 0xff) + chr((a[i] >> 24) & 0xff)
    return ''.join(a)[:c] if b else ''.join(a)

def srun_xencode(msg, key):
    """深澜的 XXTEA 魔改加密算法"""
    if msg == "": return ""
    v = _s(msg, True)
    k = _s(key, False)
    if len(k) < 4: k += [0] * (4 - len(k))
    n = len(v) - 1
    z = v[n]
    y = v[0]
    c = 0x86014019 | 0x183639A0
    q = int(6 + 52 // (n + 1))
    d = 0
    while q > 0:
        q -= 1
        d = (d + c) & 0xFFFFFFFF
        e = (d >> 2) & 3
        for p in range(n):
            y = v[p + 1]
            m = (z >> 5) ^ (y << 2)
            m += (y >> 3) ^ (z << 4) ^ (d ^ y)
            m += k[(p & 3) ^ e] ^ z
            z = (v[p] + m) & 0xFFFFFFFF
            v[p] = z
        y = v[0]
        m = (z >> 5) ^ (y << 2)
        m += (y >> 3) ^ (z << 4) ^ (d ^ y)
        m += k[(n & 3) ^ e] ^ z
        z = (v[n] + m) & 0xFFFFFFFF
        v[n] = z
    return _l(v, False)

def srun_base64_encode(s):
    """深澜魔改 Base64 编码"""
    std_b64 = base64.b64encode(s.encode('latin1')).decode('utf-8')
    trans = str.maketrans("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/", ALPHA)
    return std_b64.translate(trans)

def srun_encode_user_info(info_dict, token):
    """生成 {SRBX1} 加密串"""
    info_json = json.dumps(info_dict, separators=(',', ':'))
    return "{SRBX1}" + srun_base64_encode(srun_xencode(info_json, token))

def get_md5_hash(password, token):
    """计算带 Token 的 MD5 密码"""
    return hashlib.md5((password + token).encode()).hexdigest()

def get_chksum(token, username, hmd5, ac_id, ip, n, t, info_enc):
    """计算请求签名的 SHA1"""
    check_str = token + username + token + hmd5 + token + ac_id + token + ip + token + str(n) + token + str(t) + token + info_enc
    return hashlib.sha1(check_str.encode()).hexdigest()