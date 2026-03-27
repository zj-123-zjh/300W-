pyuic5 -o ui_serial_config.py  ui_designer/serial_config.ui

pyuic5 -o ui_maininterface.py  ui_designer/untitled.ui

pip install matplotlib -i https://pypi.tuna.tsinghua.edu.cn/simple

pip install numpy -i https://pypi.tuna.tsinghua.edu.cn/simple

pip install pyinstaller

pyinstaller -w -F --name 300w单板测试 py_project/maininterface.py #重新命名

pyinstaller  -F --name 300w单板测试 py_project/maininterface.py #带控制台

# 源路径：py_project/formal_hex
# 源路径：py_project/test_hex

pyinstaller -w -F `
--name 300w控制板测试 `
--add-data "py_project/formal_hex;formal_hex" `
--add-data "py_project/test_hex;test_hex" `
--add-binary "py_project/jlink_lib/JLinkARM.dll;." `
py_project/maininterface.py

