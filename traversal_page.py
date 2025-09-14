from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
                             QLabel, QPushButton, QSpinBox, QTextEdit, 
                             QComboBox, QGroupBox, QScrollArea, QMessageBox)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont

class TraversalPage(QWidget):
    """图遍历页面"""
    
    # 信号定义
    traversal_result = pyqtSignal(list,str)  # 遍历结果信号
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.graph = None
        self.current_result = []
        self.current_algorithm = ""
        self.init_ui()
    
    def init_ui(self):
        """初始化用户界面"""
        layout = QVBoxLayout()
        
        # 标题
        title = QLabel("图遍历页面")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # 控制面板
        control_group = QGroupBox("遍历控制")
        control_layout = QHBoxLayout()
        
        # 起始顶点选择
        start_layout = QHBoxLayout()
        start_layout.addWidget(QLabel("起始顶点:"))
        self.start_vertex_spinbox = QSpinBox()
        self.start_vertex_spinbox.setRange(0, 19)
        self.start_vertex_spinbox.setValue(0)
        start_layout.addWidget(self.start_vertex_spinbox)
        control_layout.addLayout(start_layout)
        
        # 算法选择
        algorithm_layout = QHBoxLayout()
        algorithm_layout.addWidget(QLabel("遍历算法:"))
        self.algorithm_combo = QComboBox()
        self.algorithm_combo.addItems([
            "递归深度优先遍历 (DFS)",
            "非递归深度优先遍历 (DFS)", 
            "广度优先遍历 (BFS)"
        ])
        algorithm_layout.addWidget(self.algorithm_combo)
        control_layout.addLayout(algorithm_layout)
        
        # 执行按钮
        self.execute_btn = QPushButton("执行遍历")
        self.execute_btn.clicked.connect(self.execute_traversal)
        control_layout.addWidget(self.execute_btn)
        
        control_group.setLayout(control_layout)
        layout.addWidget(control_group)
        
        # 遍历结果显示
        result_group = QGroupBox("遍历结果")
        result_layout = QVBoxLayout()
        
        self.result_text = QTextEdit()
        self.result_text.setMinimumHeight(150)
        self.result_text.setReadOnly(True)
        result_layout.addWidget(self.result_text)
        
        result_group.setLayout(result_layout)
        layout.addWidget(result_group)
        
        # 邻接链表显示
        adjacency_group = QGroupBox("邻接链表表示")
        adjacency_layout = QVBoxLayout()
        
        self.adjacency_text = QTextEdit()
        self.adjacency_text.setMinimumHeight(150)
        self.adjacency_text.setReadOnly(True)
        adjacency_layout.addWidget(self.adjacency_text)
        
        adjacency_group.setLayout(adjacency_layout)
        layout.addWidget(adjacency_group)
        
        # 详细信息显示
        detail_group = QGroupBox("遍历详细信息")
        detail_layout = QVBoxLayout()
        
        self.detail_text = QTextEdit()
        self.detail_text.setMinimumHeight(150)
        self.detail_text.setReadOnly(True)
        detail_layout.addWidget(self.detail_text)
        
        detail_group.setLayout(detail_layout)
        layout.addWidget(detail_group)
        
        self.setLayout(layout)
        
        # 初始化显示
        self.update_display()
    
    def set_graph(self, graph):
        """设置要遍历的图
        
        Args:
            graph: Graph对象
        """
        self.graph = graph
        if graph and graph.vertex_count > 0:
            self.start_vertex_spinbox.setRange(0, graph.vertex_count - 1)
            self.start_vertex_spinbox.setValue(0)
        self.update_display()
    
    def execute_traversal(self):
        """执行遍历算法"""
        if not self.graph or self.graph.vertex_count == 0:
            QMessageBox.warning(self, "警告", "请先输入图数据")
            return
        
        start_vertex = self.start_vertex_spinbox.value()
        algorithm = self.algorithm_combo.currentText()
        
        try:
            # 执行选定的算法
            if "递归深度优先遍历" in algorithm:
                result = self.graph.dfs_recursive(start_vertex)
                algorithm_name = "递归深度优先遍历 (DFS)"
            elif "非递归深度优先遍历" in algorithm:
                result = self.graph.dfs_iterative(start_vertex)
                algorithm_name = "非递归深度优先遍历 (DFS)"
            elif "广度优先遍历" in algorithm:
                result = self.graph.bfs(start_vertex)
                algorithm_name = "广度优先遍历 (BFS)"
            else:
                result = []
                algorithm_name = "未知算法"
            
            self.current_result = result
            self.current_algorithm = algorithm_name
            
            # 显示结果
            self.display_traversal_result(algorithm_name, result, start_vertex)
            
            # 发出遍历结果信号
            self.traversal_result.emit(result,algorithm_name)
            
        except Exception as e:
            QMessageBox.critical(self, "错误", f"遍历执行失败: {str(e)}")

    def get_current_algorithm(self):
        """获取当前算法名称

        returns:
           算法名称字符
        """
        return self.current_algorithm
    
    def display_traversal_result(self, algorithm_name, result, start_vertex):
        """显示遍历结果
        
        Args:
            algorithm_name: 算法名称
            result: 遍历结果
            start_vertex: 起始顶点
        """
        # 更新结果文本
        result_text = f"算法: {algorithm_name}\n"
        result_text += f"起始顶点: {start_vertex}\n"
        result_text += f"遍历顺序: {' -> '.join(map(str, result))}\n"
        result_text += f"访问顶点数: {len(result)}\n"
        
        if result:
            result_text += f"遍历路径: {' → '.join(map(str, result))}"
        
        self.result_text.setText(result_text)
        
        # 更新详细信息
        self.update_detail_info(algorithm_name, result, start_vertex)
        
        # 更新邻接链表显示
        self.update_adjacency_display()
    
    def update_detail_info(self, algorithm_name, result, start_vertex):
        """更新详细信息显示
        
        Args:
            algorithm_name: 算法名称
            result: 遍历结果
            start_vertex: 起始顶点
        """
        if not self.graph:
            return
        
        detail_text = f"算法分析:\n"
        detail_text += f"==========\n\n"
        
        # 算法特点
        if "递归深度优先遍历" in algorithm_name:
            detail_text += "递归DFS特点:\n"
            detail_text += "- 使用递归调用实现\n"
            detail_text += "- 空间复杂度: O(h)，h为树的高度\n"
            detail_text += "- 时间复杂度: O(V + E)\n"
            detail_text += "- 适合深度优先的搜索场景\n\n"
        elif "非递归深度优先遍历" in algorithm_name:
            detail_text += "非递归DFS特点:\n"
            detail_text += "- 使用栈实现\n"
            detail_text += "- 空间复杂度: O(V)\n"
            detail_text += "- 时间复杂度: O(V + E)\n"
            detail_text += "- 避免递归调用栈溢出\n\n"
        elif "广度优先遍历" in algorithm_name:
            detail_text += "BFS特点:\n"
            detail_text += "- 使用队列实现\n"
            detail_text += "- 空间复杂度: O(V)\n"
            detail_text += "- 时间复杂度: O(V + E)\n"
            detail_text += "- 适合寻找最短路径\n\n"
        
        # 遍历过程分析
        detail_text += "遍历过程分析:\n"
        detail_text += "============\n\n"
        
        if result:
            detail_text += f"1. 从顶点 {start_vertex} 开始\n"
            
            for i, vertex in enumerate(result):
                if i == 0:
                    detail_text += f"2. 访问顶点 {vertex} (起始顶点)\n"
                else:
                    prev_vertex = result[i-1]
                    detail_text += f"{i+2}. 从顶点 {prev_vertex} 访问顶点 {vertex}\n"
            
            detail_text += f"\n遍历完成，共访问 {len(result)} 个顶点\n"
            
            # 检查是否访问了所有顶点
            total_vertices = self.graph.vertex_count
            if len(result) == total_vertices:
                detail_text += f"✓ 访问了所有 {total_vertices} 个顶点\n"
            else:
                detail_text += f"⚠ 只访问了 {len(result)}/{total_vertices} 个顶点\n"
                detail_text += "   (图可能不连通)\n"
        else:
            detail_text += "遍历结果为空\n"
        
        self.detail_text.setText(detail_text)
    
    def update_adjacency_display(self):
        """更新邻接链表显示"""
        if not self.graph:
            return
        
        adjacency_list = self.graph.get_adjacency_list()
        
        adjacency_text = "邻接链表表示:\n"
        adjacency_text += "============\n\n"
        
        for vertex, neighbors in adjacency_list.items():
            if neighbors:
                neighbors_str = ", ".join(map(str, neighbors))
                adjacency_text += f"顶点 {vertex}: [{neighbors_str}]\n"
            else:
                adjacency_text += f"顶点 {vertex}: [] (无邻居)\n"
        
        # 添加图的统计信息
        total_edges = sum(len(neighbors) for neighbors in adjacency_list.values())
        adjacency_text += f"\n统计信息:\n"
        adjacency_text += f"总顶点数: {self.graph.vertex_count}\n"
        adjacency_text += f"总边数: {total_edges}\n"
        
        # 计算平均度数
        if self.graph.vertex_count > 0:
            avg_degree = total_edges / self.graph.vertex_count
            adjacency_text += f"平均度数: {avg_degree:.2f}\n"
        
        self.adjacency_text.setText(adjacency_text)
    
    def update_display(self):
        """更新所有显示内容"""
        if self.graph:
            self.update_adjacency_display()
        else:
            self.result_text.setText("请先输入图数据")
            self.adjacency_text.setText("请先输入图数据")
            self.detail_text.setText("请先输入图数据")
    
    def get_traversal_result(self):
        """获取当前遍历结果
        
        Returns:
            遍历结果列表
        """
        return self.current_result
