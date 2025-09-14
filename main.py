#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
图遍历算法可视化系统
主程序入口

"""

import sys
import os

# 添加当前目录到Python路径
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

from main_window import MainWindow

def main():
    """主函数"""
    # 创建Qt应用程序
    app = QApplication(sys.argv)
    
    # 设置应用程序信息
    app.setApplicationName("图遍历算法可视化系统")
    app.setApplicationVersion("1.0")
    app.setOrganizationName("数据结构课程设计")
    
    # 设置应用程序字体
    font = QFont("Microsoft YaHei", 9)  # 使用微软雅黑字体
    app.setFont(font)
    
    # 设置应用程序样式
    app.setStyle("Fusion")  # 使用Fusion样式，跨平台兼容性更好
    
    # 创建主窗口
    main_window = MainWindow()
    
    # 显示主窗口
    main_window.show()
    
    # 运行应用程序
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
