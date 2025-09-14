from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
                             QLabel, QPushButton, QSpinBox, QTableWidget,
                             QTableWidgetItem, QTextEdit, QComboBox, QMessageBox,
                             QGroupBox, QScrollArea)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont
import random

class InputPage(QWidget):
    """图输入页面"""
    
    # 信号定义
    graph_changed = pyqtSignal(object)  # 图改变时发出信号
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.graph = None
        
        # 已移除示例图数据
        
        self.init_ui()
    
    def init_ui(self):
        """初始化用户界面"""
        layout = QVBoxLayout()
        
        # 标题
        title = QLabel("图输入页面")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # 控制面板
        control_group = QGroupBox("控制面板")
        control_layout = QHBoxLayout()
        
        # 顶点数量控制
        vertex_layout = QHBoxLayout()
        vertex_layout.addWidget(QLabel("顶点数量:"))
        self.vertex_spinbox = QSpinBox()
        self.vertex_spinbox.setRange(2, 20)
        self.vertex_spinbox.setValue(5)
        self.vertex_spinbox.valueChanged.connect(self.on_vertex_count_changed)
        vertex_layout.addWidget(self.vertex_spinbox)
        control_layout.addLayout(vertex_layout)
        
        # 按钮
        self.random_btn = QPushButton("随机生成")
        self.random_btn.clicked.connect(self.generate_random_graph)
        control_layout.addWidget(self.random_btn)
        
        self.clear_btn = QPushButton("清空矩阵")
        self.clear_btn.clicked.connect(self.clear_matrix)
        control_layout.addWidget(self.clear_btn)
        
        # 示例图功能已移除
        
        control_group.setLayout(control_layout)
        layout.addWidget(control_group)
        
        # 邻接矩阵输入
        matrix_group = QGroupBox("邻接矩阵")
        matrix_layout = QVBoxLayout()
        
        # 矩阵表格
        self.matrix_table = QTableWidget()
        self.matrix_table.setMinimumHeight(300)
        self.matrix_table.itemChanged.connect(self.on_matrix_changed)
        matrix_layout.addWidget(self.matrix_table)
        
        # 说明文字
        info_label = QLabel("说明: 在表格中输入0表示无连接，输入1表示有连接")
        info_label.setStyleSheet("color: gray; font-size: 10px;")
        matrix_layout.addWidget(info_label)
        
        matrix_group.setLayout(matrix_layout)
        layout.addWidget(matrix_group)
        
        # 图信息显示
        info_group = QGroupBox("图信息")
        info_layout = QVBoxLayout()
        
        self.info_text = QTextEdit()
        self.info_text.setMaximumHeight(100)
        self.info_text.setReadOnly(True)
        info_layout.addWidget(self.info_text)
        
        info_group.setLayout(info_layout)
        layout.addWidget(info_group)
        
        self.setLayout(layout)
        
        # 初始化矩阵
        self.on_vertex_count_changed(5)
    
    def on_vertex_count_changed(self, count):
        """顶点数量改变时的处理
        
        Args:
            count: 新的顶点数量
        """
        self.matrix_table.setRowCount(count)
        self.matrix_table.setColumnCount(count)
        
        # 设置表头
        headers = [str(i) for i in range(count)]
        self.matrix_table.setHorizontalHeaderLabels(headers)
        self.matrix_table.setVerticalHeaderLabels(headers)
        
        # 初始化矩阵为0
        for i in range(count):
            for j in range(count):
                item = QTableWidgetItem("0")
                item.setTextAlignment(Qt.AlignCenter)
                self.matrix_table.setItem(i, j, item)
        
        # 更新图信息
        self.update_graph_info()
    
    def on_matrix_changed(self, item):
        """矩阵内容改变时的处理
        
        Args:
            item: 改变的表格项
        """
        try:
            # 验证输入是否为0或1
            value = int(item.text())
            if value not in [0, 1]:
                item.setText("0")
                QMessageBox.warning(self, "输入错误", "请输入0或1")
                return
            
            # 更新图信息
            self.update_graph_info()
            
        except ValueError:
            item.setText("0")
            QMessageBox.warning(self, "输入错误", "请输入数字")
    
    def generate_random_graph(self):
        """随机生成图"""
        count = self.vertex_spinbox.value()
        
        # 生成随机邻接矩阵
        matrix = []
        for i in range(count):
            row = []
            for j in range(count):
                if i == j:  # 对角线为0（无自环）
                    row.append(0)
                else:
                    row.append(random.choice([0, 1]))
            matrix.append(row)
        
        # 更新表格
        for i in range(count):
            for j in range(count):
                item = QTableWidgetItem(str(matrix[i][j]))
                item.setTextAlignment(Qt.AlignCenter)
                self.matrix_table.setItem(i, j, item)
        
        # 更新图信息
        self.update_graph_info()
    
    def clear_matrix(self):
        """清空矩阵"""
        count = self.vertex_spinbox.value()
        for i in range(count):
            for j in range(count):
                item = QTableWidgetItem("0")
                item.setTextAlignment(Qt.AlignCenter)
                self.matrix_table.setItem(i, j, item)
        
        # 更新图信息
        self.update_graph_info()
    
    # 示例图选择处理已移除
    
    def update_graph_info(self):
        """更新图信息显示"""
        try:
            # 获取当前矩阵
            matrix = self.get_current_matrix()
            if not matrix:
                self.info_text.setText("图信息: 空图")
                return
            
            # 计算图的基本信息
            vertex_count = len(matrix)
            edge_count = sum(sum(row) for row in matrix)
            
            # 计算每个顶点的度数
            degrees = []
            for i in range(vertex_count):
                out_degree = sum(matrix[i])  # 出度
                in_degree = sum(matrix[j][i] for j in range(vertex_count))  # 入度
                degrees.append(out_degree + in_degree)
            
            # 显示信息
            info = f"图信息:\n"
            info += f"顶点数量: {vertex_count}\n"
            info += f"边数量: {edge_count}\n"
            info += f"各顶点度数: {degrees}\n"
            
            # 检查是否为有向图
            is_directed = any(matrix[i][j] != matrix[j][i] for i in range(vertex_count) for j in range(i+1, vertex_count))
            info += f"图类型: {'有向图' if is_directed else '无向图'}"
            
            self.info_text.setText(info)
            
            # 发出图改变信号
            from graph import Graph
            self.graph = Graph(matrix)
            self.graph_changed.emit(self.graph)
            
        except Exception as e:
            self.info_text.setText(f"错误: {str(e)}")
    
    def get_current_matrix(self):
        """获取当前矩阵
        
        Returns:
            邻接矩阵列表
        """
        try:
            rows = self.matrix_table.rowCount()
            cols = self.matrix_table.columnCount()
            
            if rows == 0 or cols == 0:
                return []
            
            matrix = []
            for i in range(rows):
                row = []
                for j in range(cols):
                    item = self.matrix_table.item(i, j)
                    if item:
                        row.append(int(item.text()))
                    else:
                        row.append(0)
                matrix.append(row)
            
            return matrix
            
        except Exception:
            return []
    
    def get_graph(self):
        """获取当前图对象
        
        Returns:
            Graph对象
        """
        return self.graph
