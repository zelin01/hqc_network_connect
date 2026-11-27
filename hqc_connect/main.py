# main.py
import time
import os
from config import CHECK_INTERVAL
from srun_api import get_local_ip, check_online, login


def main():
    os.system("title 校园网自动重连助手")

    print("=======================================")
    print(" 校园网自动重连助手 已启动")
    print(f"  轮询间隔: {CHECK_INTERVAL} 秒")
    print("=======================================")

    while True:
        current_ip = get_local_ip()
        print(f"[{time.strftime('%H:%M:%S')}] 检测中... 当前 IP: {current_ip}")

        try:
            if not check_online(current_ip):
                print(f"[{time.strftime('%H:%M:%S')}] 🚨 检测到掉线，尝试重连...")
                success, msg = login(current_ip)
                if success:
                    print(f"[{time.strftime('%H:%M:%S')}] ✅ {msg}")
                else:
                    print(f"[{time.strftime('%H:%M:%S')}] ❌ 登录失败: {msg}")
            else:
                print(f"[{time.strftime('%H:%M:%S')}] ✅ 网络在线")
        except Exception as e:
            print(f"[{time.strftime('%H:%M:%S')}] ⚠️ 运行异常: {e}")

        time.sleep(CHECK_INTERVAL)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n程序已手动停止。")