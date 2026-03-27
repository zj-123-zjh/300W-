# 安装 PyVISA（用于 VISA 通信）
#pip install pyvisa
"""
VISA（Virtual Instrument Software Architecture，虚拟仪器软件架构）是控制各类可编程测试仪器（如 IT6322A 电源、示波器、万用表等）的通用工业标准。
pyvisa 则是这个标准的 Python 封装库，它的核心价值是：
统一控制接口：无论仪器是通过串口（RS232）、USB、GPIB 还是 LAN（以太网）连接电脑，你都能用一套相同的 Python 代码控制（比如 IT6322A 支持 USB/RS232，可选 GPIB/LAN）；
简化底层通信：无需自己编写复杂的串口 / USB 协议解析代码，pyvisa 会帮你处理仪器通信的底层细节；
跨品牌兼容：不仅能控制 ITECH（艾德克斯）的 IT6322A，还能控制 Keysight（是德）、Tektronix（泰克）等品牌的可编程仪器
"""
import time
import sys

#pip install pyvisa pyvisa-py   #底层驱动
#pip install zeroconf #高速以太网控制协议

#安装驱动，然后就是设备通讯选择usb模式
import pyvisa
from PyQt5.QtCore import QObject, pyqtSlot, pyqtSignal

class keysight_functs(QObject):
    step_signal = pyqtSignal(int)
    def __init__(self):
        super().__init__()
        self.keysight_open_flag = False

    @pyqtSlot(int)
    def keysight_select(self,data):
        try:
            if data == 1:
                self.keysight_init()
            elif data == 2:
                self.keysight_meansure()

        except Exception as e:
            print(e)

    def keysight_meansure(self):
        # DC测直流 测量五次 间隔1S 读取   后缀E-04 为 10-4次数
        self.instrument.write(":CONF:VOLT:DC")
        self.instrument.write(":SAMP:COUN 5")
        self.instrument.write(":TRIG:DEL 1")
        idn_info = self.instrument.query(":READ?")
        print(idn_info.strip())

    def keysight_init(self):
        try:
            # 1. 打开VISA资源管理器
            # 强制使用NI VISA后端，指定完整路径
            self.rm = pyvisa.ResourceManager('')
            # 2. 查看可用的仪器设备
            print("可用仪器列表：",  self.rm.list_resources())

            # 2. 筛选出USB设备（前缀为USB0::）
            self.usb_resources = [addr for addr in self.rm.list_resources() if addr.startswith('USB0::')]
            print(self.usb_resources)

            # 目标设备的序列号或部分地址（用于匹配）
            target_serial = "MY57223450"  # 根据你的设备序列号
            target_vid_pid = "0x2A8D::0x1301"     # 型号设备

            # 查找匹配的设备
            selected_addr = None  #匹配同一型号
            for addr in self.usb_resources:
                if target_vid_pid in addr:
                    selected_addr = addr
                    break

            # 3. 连接型号相同的USB设备
            if selected_addr:
                self.instrument = self.rm.open_resource(selected_addr)

                # 4. 配置通信参数（超时时间5秒，避免卡壳）
                self.instrument.timeout = 10000

                # 查询仪器型号，确认连接成功
                idn_info = self.instrument.query("*IDN?")
                print("✅ USB连接成功！仪器信息：", idn_info.strip())
                self.keysight_open_flag = True
                self.step_signal.emit(1)
            else:
                self.step_signal.emit(2)

        except Exception as e:
            print(e)
            self.step_signal.emit(2)

if __name__ == '__main__':
    App = keysight_functs()
