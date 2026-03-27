
from PyQt5.QtCore import QObject, pyqtSignal, QTimer, pyqtSlot

from project.dwfconstants import  *

from ctypes import *
import time
import sys
import subprocess
import os

# ===================== 1. 初始化配置（集中定义） =====================
class ad2_functons(QObject):
    def __init__(self):
        super().__init__()
        self.id_start_flag = False

        # 定义核心常量（替代dwfconstants.py的基础常量）
        self.hdwfNone = c_int(-1)  # 设备句柄无效值
        self.DwfParamOnClose = c_int(4)  # 设备关闭行为参数

        # 加载AD2的C库（仅Windows）
        if sys.platform.startswith("win"):
            self.dwf = cdll.dwf
        else:
            print("仅支持Windows系统！")
            sys.exit(1)

        self.init_ad2_device()
        time.sleep(20)
        self.dwf.FDwfDeviceCloseAll()

    def init_ad2_device(self):
        self.reset_ad2_connection()
        #检测可用设备
        cdevices = c_int()
        self.dwf.FDwfEnum(0, byref(cdevices))
        #无设备就退出
        if cdevices.value == 0:
            try:
                print("❌ 无设备！")

            except Exception as e:
                print(e)
        else:
            #设置设备关闭行为（0=运行，1=停止，2=关机）关闭后继续运行
            self.dwf.FDwfParamSet(self.DwfParamOnClose, c_int(1)) # 0 = run, 1 = stop, 2 = shutdown
            self.hdwf = c_int(0)
            self.dwf.FDwfDeviceOpen(c_int(-1), byref(self.hdwf)) #打开第一个设备

            if self.hdwf.value == self.hdwfNone.value:
                print("❌ 设备打开失败！")
            else :
                print("设备打开成功")
                # 6. 设置手动配置模式（需要显式调用Configure
                self.dwf.FDwfDeviceAutoConfigureSet( self.hdwf, 0)

                self.dwf.FDwfAnalogIOEnableSet( self.hdwf, c_int(1))  # 1=启用AnalogIO，应用所有配置

                channel = c_int(0)

                self.dwf.FDwfAnalogOutNodeEnableSet(self.hdwf, channel, AnalogOutNodeCarrier, c_int(1))  # 通道1
                self.dwf.FDwfAnalogOutNodeFunctionSet(self.hdwf, channel, AnalogOutNodeCarrier, funcDC)  # 正弦波
                self.dwf.FDwfAnalogOutNodeOffsetSet(self.hdwf, channel, AnalogOutNodeCarrier, c_double(0.01))  # 偏置0

                self.dwf.FDwfAnalogOutConfigure(self.hdwf, channel, c_int(1))  # 启动输出

                self.dwf.FDwfDigitalIOOutputEnableSet(self.hdwf, c_int(0x0010))
                self.dwf.FDwfDigitalIOOutputSet(self.hdwf, c_int(0x0010))
                self.dwf.FDwfDigitalIOConfigure(self.hdwf)


    def reset_ad2_connection(self):
        """重置AD2连接"""
        # 使用Windows设备管理器重置USB
        if os.name == 'nt':
            # 查找AD2的硬件ID（需要根据你的设备修改）
            hardware_id = "USB\\VID_0403&PID_6014"

            # 使用devcon工具重置设备
            devcon_path = r"C:\Program Files (x86)\Windows Kits\10\Tools\x64\devcon.exe"
            if os.path.exists(devcon_path):
                subprocess.run([devcon_path, "restart", f"*{hardware_id}*"])
                time.sleep(3)  # 等待设备重新连接


if __name__ == "__main__":
    ad2_device = ad2_functons()
    """
    channel = c_int(0)

    self.dwf.FDwfAnalogOutNodeEnableSet(self.hdwf, channel, AnalogOutNodeCarrier, c_int(1))#通道1
    self.dwf.FDwfAnalogOutNodeFunctionSet(self.hdwf, channel, AnalogOutNodeCarrier, funcSine)#正弦波
    self.dwf.FDwfAnalogOutNodeFrequencySet(self.hdwf, channel, AnalogOutNodeCarrier, c_double(50))#50hz
    self.dwf.FDwfAnalogOutNodeAmplitudeSet(self.hdwf, channel, AnalogOutNodeCarrier, c_double(1.5))
    self.dwf.FDwfAnalogOutNodeOffsetSet(self.hdwf, channel, AnalogOutNodeCarrier, c_double(1.5))#偏置0

    self.dwf.FDwfAnalogOutConfigure(self.hdwf, channel, c_int(1))  # 启动输出


    self.dwf.FDwfDigitalIOOutputEnableSet(self.hdwf, c_int(0x0010))
    self.dwf.FDwfDigitalIOOutputSet(self.hdwf, c_int(0x0010))
    self.dwf.FDwfDigitalIOConfigure(self.hdwf)

# self.ad2_test_step.emit(0)"""