import sys

from ui_project.ui_maininterface     import Ui_Form as mainFrom
from project.AC_power                import AC_power_functs
from project.keysight_control        import keysight_functs

from PyQt5.QtCore import pyqtSlot, QThread, QObject, pyqtSignal, QTimer
from PyQt5.QtSerialPort import QSerialPort, QSerialPortInfo

from PyQt5.QtWidgets import QApplication, QWidget, QMessageBox, QFileDialog

class Serial_control(QObject):
    uart_openflag = pyqtSignal(int)
    def __init__(self):
        super().__init__()
        self.serialconfig = {}  # 字典

        self.serialconfig['com']  = 'COM2'
        self.serialconfig['com_BaudRate'] = 9600
        self.serialconfig['com_Data'] = 8
        self.serialconfig['com_Parity'] =0
        self.serialconfig['com_Stop'] = 1

        self.R_start_flag = False

        self.uart = None
        self.ui = 0
        self.step = 0

    def port_isopen(self,data):
        if data ==1:
            self.Uart = QSerialPort()  # 串口实例化
            self.Uart.setPortName(self.serialconfig['com'])
            self.Uart.setBaudRate(self.serialconfig['com_BaudRate'])
            self.Uart.setStopBits(self.serialconfig['com_Stop'])
            self.Uart.setDataBits(self.serialconfig['com_Data'])
            self.Uart.setParity(self.serialconfig['com_Parity'])
            self.Uart.open(QSerialPort.ReadWrite)
            if self.Uart.isOpen():  # 打开
                self.step = 0
                self.modbusscan = QTimer()  # 在串口线程建立定时器
                self.modbusscan.start(200)
                self.modbusscan.timeout.connect(self.modbusscan_control)

            else:
                self.uart_openflag.emit(2)
                print('电子负载打开失败')
        elif data ==2:
            self.step = 3
        elif data ==3:
            self.step = 12
        elif data ==4:
            self.step = 21

    def R_isopen(self,step):
        if self.step == step:
            self.getRegvalue(0x0001)  # 先关闭
            self.step = step + 1

        elif self.step == step + 1:
            if self.read_response() == 1:
                self.step = step + 2
                self.R_start_flag = True
                print('电子负载打开成功')
                self.uart_openflag.emit(1)

    def output_off(self,step):
        if self.step == step:
            self.writeRegvalue(0x010E, 0)  # 先关闭
            self.step = step + 1

        elif self.step == step + 1:
            if self.get_response(0x010E) == 1:
                self.step = step + 2
                print("关闭输出")

    def output_CV(self,value:int,step:int):
        if self.step == step:
            self.writeRegvalue(0x010E, 0)#先关闭
            self.step = step + 1

        elif self.step == step + 1:
            if self.get_response(0x010E) == 1:
                self.step = step + 2

        elif self.step == step + 2:
            self.writeRegvalue(0x0110, 0)#加载模式 为cv
            self.step = step + 3

        elif self.step == step + 3:
            if self.get_response(0x0110) == 1:
                self.step = step + 4

        elif self.step == step + 4:
            self.writeRegvalue(0x0112, value)  #电压值
            self.step = step + 5

        elif self.step == step + 5:
            if self.get_response(0x0112) == 1:
                self.step = step + 6

        elif self.step == step + 6:
            self.writeRegvalue(0x010E, 1) #开启
            self.step = step + 7

        elif self.step == step + 7:
            if self.get_response(0x010E) == 1:
                self.step = step + 8
                print("CV输出完成")

    def output_CC(self, value: int, step: int):
        if self.step == step:
            self.writeRegvalue(0x010E, 0)  # 先关闭
            self.step = step + 1

        elif self.step == step + 1:
            if self.get_response(0x010E) == 1:
                self.step = step + 2

        elif self.step == step + 2:
            self.writeRegvalue(0x0110, 1)  # 加载模式 为CC
            self.step = step + 3

        elif self.step == step + 3:
            if self.get_response(0x0110) == 1:
                self.step = step + 4

        elif self.step == step + 4:
            self.writeRegvalue(0x0116, value)  # 电流值
            self.step = step + 5

        elif self.step == step + 5:
            if self.get_response(0x0116) == 1:
                self.step = step + 6

        elif self.step == step + 6:
            self.writeRegvalue(0x010E, 1)  # 开启
            self.step = step + 7

        elif self.step == step + 7:
            if self.get_response(0x010E) == 1:
                self.step = step + 8
                print("CC输出完成")

    def modbusscan_control(self):
        try:
            self.R_isopen(0)                        #查看设备确定打开

            self.output_CV(20000, 3)     #加载模式 0为cv 1为cc

            self.output_CC(15000, 12)

            self.output_off(21)

        except Exception as e:
            print(e)

    # =============================================================================================================
    # ================电子负载函数
    # =============================================================================================================
    def get_response(self,registeraddress: int) ->int:
        self.readRegtext = [0] * 8
        self.readRegtext = bytes(self.Uart.read(8))
        if len(self.readRegtext)==8 :
            self.CRC_low  = (self.get_rtu_crc(self.readRegtext,6) & 0xFF)
            self.CRC_high = (self.get_rtu_crc(self.readRegtext,6) >> 8)
            if (self.readRegtext[0] == 0x01 and self.readRegtext[1] == 0x06 and
                self.readRegtext[2] == registeraddress>>8 and self.readRegtext[3] == registeraddress & 0xFF and
                self.readRegtext[4] == 0x00 and self.readRegtext[5] == 0x01 and
                self.readRegtext[6] == self.CRC_low and self.readRegtext[7] == self.CRC_high):
                return 1
            else:
                return 0
        else :
            return 0

    def read_response(self):
        self.readRegtext = [0] * 9
        self.readRegtext = bytes(self.Uart.read(9))
        if len(self.readRegtext)==9 :
            #crc校验
            self.CRC_low  = (self.get_rtu_crc(self.readRegtext,7) & 0xFF)
            self.CRC_high = (self.get_rtu_crc(self.readRegtext,7) >> 8)

            if (self.readRegtext[0] == 0x01 and self.readRegtext[1] == 0x03 and
                self.readRegtext[7] == self.CRC_low and self.readRegtext[8] == self.CRC_high):
                return 1
        else :
            return 0

    #读取多个保持寄存器
    def getRegvalue(self, registeraddress: int):#首地址和个数
        self.writeRegtext = [0]*8
        self.writeRegtext[0] = 0x01
        self.writeRegtext[1] = 0x03
        self.writeRegtext[2] = registeraddress >> 8
        self.writeRegtext[3] = registeraddress & 0xFF

        self.writeRegtext[4] = 0x00
        self.writeRegtext[5] = 0x04  #字节数

        self.writeRegtext[6] = (self.get_rtu_crc(self.writeRegtext,6) & 0xFF)
        self.writeRegtext[7] = (self.get_rtu_crc(self.writeRegtext,6) >> 8)

        self.Uart.write(bytes(self.writeRegtext))

    #写入多个保持寄存器
    def writeRegvalue(self,registeraddress: hex, number:int):#首地址和数据
        self.writeRegtext = [0]*13
        self.writeRegtext[0] = 0x01
        self.writeRegtext[1] = 0x06
        self.writeRegtext[2] = registeraddress >> 8
        self.writeRegtext[3] = registeraddress & 0xFF

        self.writeRegtext[4] = 0x00
        self.writeRegtext[5] = 0x01  #寄存器个数

        self.writeRegtext[6] = 0x04  #字节数

        self.writeRegtext[7] = 0x00
        self.writeRegtext[8] = (number >>16)
        self.writeRegtext[9] = (number >>8) & 0XFF
        self.writeRegtext[10] = number & 0XFF

        self.writeRegtext[11] = (self.get_rtu_crc(self.writeRegtext,11) & 0xFF)
        self.writeRegtext[12] = (self.get_rtu_crc(self.writeRegtext,11) >> 8)

        self.Uart.write(bytes(self.writeRegtext))

    def get_rtu_crc(self,data,len):
        crc = 0xFFFF
        for i in range(len):
            crc = (crc ^ data[i])
            for _ in range(8):
                if crc & 1:
                    crc = (crc >> 1) ^ 0xA001
                else:
                    crc >>= 1
        return crc


class Qmywidget(QWidget):
    open_signal = pyqtSignal(int)
    ACpower_start_signal = pyqtSignal(int)
    keysight_start_signal = pyqtSignal(int)
    def __init__(self,parent=None):
        super().__init__(parent)
        self.mainui = mainFrom()
        self.mainui.setupUi(self)

        self.cnt = 0

        # 电子负载线程
        self.Serial_QThread = QThread()
        self.Serial_function = Serial_control()
        self.Serial_function.moveToThread(self.Serial_QThread)
        self.Serial_QThread.start()

        #交流源线程
        self.ACpower_QThread = QThread()
        self.ACpower_control = AC_power_functs()
        self.ACpower_control.moveToThread(self.ACpower_QThread)
        self.ACpower_QThread.start()

        #电压表线程
        self.keysight_QThread = QThread()
        self.keysight_control = keysight_functs()
        self.keysight_control.moveToThread(self.keysight_QThread)
        self.keysight_QThread.start()


        self.getcom_timer = QTimer()
        self.getcom_timer.timeout.connect(self.getcom_control)
        self.getcom_timer.start(200)
        self.Port_old = []

        self.mainui.comboBox.currentTextChanged.connect(self.on_combo_select_finished)
        self.mainui.comboBox_2.currentTextChanged.connect(self.on_combo_select_finished)

        #电子负载控制线程
        self.open_signal.connect(self.Serial_function.port_isopen)
        self.Serial_function.uart_openflag.connect(self.uartui_isopen)

        #AC交流源控制线程
        self.ACpower_start_signal.connect(self.ACpower_control.ACpower_select)
        self.ACpower_control.ACpower_step_signal.connect(self.ACpower_step_control)

        #AC交流源控制线程
        self.keysight_start_signal.connect(self.keysight_control.keysight_select)
        self.keysight_control.step_signal.connect(self.keysight_step_control)

    def keysight_step_control(self,data):
        if data == 1:
            print("电压表连接完成")
        elif data == 2:
            print("电压表连接失败")
    def ACpower_step_control(self,data):
        if data == 1:
            print("AC源连接完成")
            self.open_signal.emit(1)

    def on_combo_select_finished(self):
        if self.sender() == self.mainui.comboBox:
            self.Serial_function.serialconfig['com'] = self.mainui.comboBox.currentText()

        if self.sender() == self.mainui.comboBox_2:
            self.ACpower_control.ACconfig['com'] = self.mainui.comboBox_2.currentText()

    def getcom_control(self):
        self.Port_new = QSerialPortInfo.availablePorts()  # 获取串口信息
        self.Port_number = []  # 串口名数组
        for i in self.Port_new:
            self.Port_number.append(i.portName())

        if self.Port_old != self.Port_number:
            self.Port_old = self.Port_number

            self.mainui.comboBox.blockSignals(True)
            self.mainui.comboBox_2.blockSignals(True)

            self.mainui.comboBox.clear()
            self.mainui.comboBox.addItems(self.Port_number)
            self.mainui.comboBox_2.clear()
            self.mainui.comboBox_2.addItems(self.Port_number)

            self.mainui.comboBox.setCurrentText(str(self.Serial_function.serialconfig['com']))
            self.mainui.comboBox_2.setCurrentText(str(self.ACpower_control.ACconfig['com']))

            self.mainui.comboBox.blockSignals(False)
            self.mainui.comboBox_2.blockSignals(False)

    @pyqtSlot()
    def on_pushButton_clicked(self):
        #self.ACpower_start_signal.emit(1)

    @pyqtSlot()
    def on_pushButton_3_clicked(self):
        #self.ACpower_start_signal.emit(2)

        """
        if self.cnt == 0:
            self.cnt = 1
            self.open_signal.emit(2)
        elif self.cnt == 1:
            self.cnt = 2
            self.open_signal.emit(3)
        elif self.cnt == 2:
            self.cnt = 2
            self.open_signal.emit(4)
    """

    def uartui_isopen(self, data):
        try:
            if data == 1:
                self.mainui.pushButton.setText("断开")
                self.mainui.pushButton.setStyleSheet("background-color: rgb(0, 255, 127);")
                QMessageBox.information(self, "温馨提示", "连接成功")

            elif data == 2:
                QMessageBox.information(self, "温馨提示", "串口打开失败，请检查端口是否被占用")

        except  Exception as e:
            print(e)

if __name__ == '__main__':
    app = QApplication(sys.argv)
    App = Qmywidget()
    App.show()
    sys.exit(app.exec_())