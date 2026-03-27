import socket
import time

from PyQt5.QtCore import QObject

class IP_functons(QObject):
    def __init__(self):
        super().__init__()

        # 替换成你从WiFi详情看到的IP地址
        self.DEVICE_IP = "192.168.1.45"
        # 替换成设备通信端口（常见502/80/3000，查手册或默认）
        self.DEVICE_PORT = 5025

    def ip_init(self):
        # 创建TCP客户端
        #socket = 网络电话
        #AF_INET = 用 IP 地址通话
        #SOCK_STREAM = TCP 稳定通话
        # 3s超时
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(3)
            try:
                s.connect((self.DEVICE_IP, self.DEVICE_PORT)) #连接
                print(f"成功连接到 {self.DEVICE_IP}:{self.DEVICE_PORT}")

                # 在这里发送指令（替换为设备协议定义的字节）
                #command = b"*IDN?\n"   #要加\n结束语句

                command = b"MEASure:OPEN PKPK,CH1\n"
                s.send(command)
                time.sleep(1)
                command = b"MEASure:OPEN ACRMS,CH1\n"
                s.send(command)
                time.sleep(1)

                command = b"MEASure:STATistic:VIEW? PKPK,CH1\n" #测量峰峰值 PKPK AC的有效值ACRMS 纹波
                #command = b"MENU:CHANnel CH2,1\n"  #控制菜单无返回
                s.send(command)

                # 接收返回
                response = s.recv(1024)  #最多结束1024字符
                print("返回数据:", response.decode().strip()) #decode解码为字符串（str），strip（）去除首位空白符

            except Exception as e:
                print("连接或通信失败:", e)

if __name__ == "__main__":
    ip_device = IP_functons()