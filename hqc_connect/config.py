import os
# ================= 基础配置区 =================
USERNAME = os.getenv("USERNAME")  # 学号/账号
PASSWORD = os.getenv("PASSWORD")  # 密码
AC_ID = "4"  # AC ID
IP = "10.10.156.112"  # 你的内网 IP (建议写死，或者通过代码自动获取)
BASE_URL = "http://173.255.202.15"

# 检测间隔 (秒)
CHECK_INTERVAL = 30
TIMEOUT = 5  # 请求超时时间 (秒)
