from PyQt5.QtCore import QObject, QTimer, pyqtSignal, pyqtSlot
from PyQt5.QtSerialPort import QSerialPort
import time

class AC_power_functs(QObject):
    ACpower_step_signal = pyqtSignal(int)
    def __init__(self):
        super().__init__()
        self.AC = None
        self.AC_start_flag = False
        self.step = 0
        self.setAC_scpi  = None
        self.setfre_scpi = None

        self.ACconfig = {}  # 字典
        self.ACconfig['com'] = 'COM6'
        self.ACconfig['com_BaudRate'] = 115200
        self.ACconfig['com_Data'] = 8
        self.ACconfig['com_Parity'] =0
        self.ACconfig['com_Stop'] = 1

    @pyqtSlot(int)
    def ACpower_select(self,data):
        if data == 1:
            self.ACpower_init()
        elif data == 2:
            self.step = 27
    """
    self.send_scpi('OUTPut:COUPling AC')   #输出方式
    self.send_scpi('OUTPut:MODE FIXED')    #输出类型
    self.send_scpi('CURRent:LIMit 10')      #电流限值10A
    self.send_scpi('FREQuency 50')          #频率 50hz
    self.send_scpi('FREQuency:LIMit 60')    #频率限制值
    self.send_scpi('VOLTage:AC 220')        #电压值
    self.send_scpi('FUNCtion:SHAPe SINE')  # 波形类型
    self.send_scpi('CONFigure:INHibit ENABLE')  # 远程控制
    self.send_scpi('INSTrument:PHASe SINGLE')   # 单相
    self.send_scpi('INSTrument:OPTion Source')  # 电源工作模式
    self.send_scpi('OUTPut ON') #打开输出
    """

    def scpi_init(self,step:int):
        if self.step == step:  # 设备型号
            self.send_scpi('*IDN?')
            self.AC.flush()
            self.step = step + 1

        elif self.step == step + 1:
            print(self.read_response())
            self.step = step + 2

        ######################################################################################
        ### 远程控制
        elif self.step == step + 2:
            self.send_scpi('CONFigure:INHibit ENABLE')
            self.AC.flush()
            self.step = step + 3

        elif self.step == step + 3:
            self.send_scpi('CONFigure:INHibit?')
            self.AC.flush()
            self.step = step + 4

        elif self.step ==  step + 4:
            if self.read_response()=='ENABLE':
                self.step = step + 5
        ######################################################################################
        ### 电源工作模式
        elif self.step == step + 5:
            self.send_scpi('INSTrument:OPTion Source')
            self.AC.flush()
            self.step = step + 6

        elif self.step == step + 6:
            self.send_scpi('INSTrument:OPTion?')
            self.AC.flush()
            self.step = step + 7

        elif self.step == step + 7:
            if self.read_response() == 'Source':
                self.step = step + 8

        ######################################################################################
        ### 输出方式
        elif self.step == step + 8:
            self.send_scpi('OUTPut:COUPling AC')
            self.AC.flush()
            self.step = step + 9

        elif self.step == step + 9:
            self.send_scpi('OUTPut:COUPling?')
            self.AC.flush()
            self.step = step + 10

        elif self.step == step + 10:
            if self.read_response() == 'AC':
                self.step = step + 11
        ######################################################################################
        ### 输出类型
        elif self.step == step + 11:
            self.send_scpi('OUTPut:MODE FIXED')
            self.AC.flush()
            self.step = step + 12

        elif self.step == step + 12:
            self.send_scpi('OUTPut:MODE?')
            self.AC.flush()
            self.step = step + 13

        elif self.step == step + 13:
            if self.read_response() == 'FIXED':
                self.step = step + 14
        ######################################################################################
        ### # 单相
        elif self.step == step + 14:
            self.send_scpi('INSTrument:PHASe SINGLE')
            self.AC.flush()
            self.step = step + 15

        elif self.step == step + 15:
            self.send_scpi('INSTrument:PHASe?')
            self.AC.flush()
            self.step = step + 16

        elif self.step == step + 16:
            if self.read_response() == 'SINGLE':
                self.step = step + 17
        ######################################################################################
        ### # 波形类型
        elif self.step == step + 17:
            self.send_scpi('FUNCtion:SHAPe SINE')
            self.AC.flush()
            self.step = step + 18

        elif self.step == step + 18:
            self.send_scpi('FUNCtion:SHAPe?')
            self.AC.flush()
            self.step = step + 19

        elif self.step == step + 19:
            if self.read_response() == 'SINE':
                self.step = step + 20
        ######################################################################################
        ### # 频率限制值
        elif self.step == step + 20:
            self.send_scpi('FREQuency:LIMit 60')
            self.AC.flush()
            self.step = step + 21

        elif self.step == step + 21:
            self.send_scpi('FREQuency:LIMit?')
            self.AC.flush()
            self.step = step + 22

        elif self.step == step + 22:
            if self.read_response() == '60':
                self.step = step + 23
        ######################################################################################
        ### # 电流限值10A
        elif self.step == step + 23:
            self.send_scpi('CURRent:LIMit 10')
            self.AC.flush()
            self.step = step + 24

        elif self.step == step + 24:
            self.send_scpi('CURRent:LIMit?')
            self.AC.flush()
            self.step = step + 25

        elif self.step == step + 25:
            if self.read_response() == '10':
                self.step = step + 26

                self.AC_start_flag = True
                self.ACpower_step_signal.emit(1)


    def scpi_stop(self,step:int):
        if self.step == step :
            self.send_scpi('OUTPut OFF')
            self.AC.flush()
            self.step = step + 1

        elif self.step == step + 1:
            self.send_scpi('OUTPut?')
            self.AC.flush()
            self.step = step + 2

        elif self.step == step + 2:
            if self.read_response() == 'OFF':
                self.step = step + 3


    def scpi_setAC(self,step:int,value:int,fre:int):
        ######################################################################################
        ### # 电压设定值
        if self.step == step :
            self.setAC_scpi = 'VOLTage:AC ' + str(value)
            self.setfre_scpi = 'FREQuency ' + str(fre)
            self.send_scpi(self.setAC_scpi)
            self.AC.flush()
            self.step = step + 1

        elif self.step == step + 1:
            self.send_scpi('VOLTage:AC?')
            self.AC.flush()
            self.step = step + 2

        elif self.step == step + 2:
            if self.read_response() == str(value):
                self.step = step + 3
        ######################################################################################
        ### # 频率设定值
        elif self.step == step + 3:
            self.send_scpi(self.setfre_scpi)
            self.AC.flush()
            self.step = step + 4

        elif self.step == step + 4:
            self.send_scpi('FREQuency?')
            self.AC.flush()
            self.step = step + 5

        elif self.step == step + 5:
            if self.read_response() == str(fre):
                self.step = step + 6

    def ACpower_scpi(self):
        try:
            self.scpi_init(0)
            self.scpi_setAC(27,260,50)

            self.scpi_stop(37)
            self.scpi_setAC(40, 100, 50)

        except Exception as e:
            print(e)

    def send_scpi(self,command:str):
        full_cmd = command.strip() + '\n'#去除空格加\n
        self.AC.write(full_cmd.encode("ascii"))#将字符串转换位ascii字节发送

    def read_response(self) -> str:#返回类型注解
        # 读取所有缓冲区数据，直到超时
        if self.AC.waitForReadyRead(1000):
            response_bytes = self.AC.readAll()
            # 解码为字符串，去除换行符、空格
            response =  bytes(response_bytes).decode("ascii").strip()
            return response

    def ACpower_init(self):
        self.AC = QSerialPort()  # 串口实例化
        self.AC.setPortName(self.ACconfig['com'])
        self.AC.setBaudRate(self.ACconfig['com_BaudRate'])
        self.AC.setStopBits(self.ACconfig['com_Stop'])
        self.AC.setDataBits(self.ACconfig['com_Data'])
        self.AC.setParity(self.ACconfig['com_Parity'])
        self.AC.open(QSerialPort.ReadWrite)
        if self.AC.isOpen():  # 打开
            self.step = 0
            self.modbusscan = QTimer()  # 在串口线程建立定时器
            self.modbusscan.start(200)
            self.modbusscan.timeout.connect(self.modbusscan_control)
        else:
            print('AC打开失败')