from PyQt5.QtWidgets import (QMainWindow, QTabWidget, QVBoxLayout, QWidget,
                             QMenuBar, QMenu, QAction, QMessageBox, QStatusBar)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont, QIcon

from input_page import InputPage
from traversal_page import TraversalPage
from visualization_page import VisualizationPage

class MainWindow(QMainWindow):
    """主窗口类"""
    
    def __init__(self):
        super().__init__()
        self.graph = None
        self.init_ui()
        self.connect_signals()
        self.setWindowTitle("图遍历算法可视化系统")
        self.setGeometry(100, 100, 1400, 900)
    
    def init_ui(self):
        """初始化用户界面"""
        # 创建中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 创建主布局
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)
        
        # 创建标签页控件
        self.tab_widget = QTabWidget()
        main_layout.addWidget(self.tab_widget)
        
        # 创建各个页面
        self.input_page = InputPage()
        self.traversal_page = TraversalPage()
        self.visualization_page = VisualizationPage()
        
        # 添加页面到标签页
        self.tab_widget.addTab(self.input_page, "📊 图输入")
        self.tab_widget.addTab(self.traversal_page, "🔄 图遍历")
        self.tab_widget.addTab(self.visualization_page, "🎨 图可视化")
        
        # 创建菜单栏
        self.create_menu_bar()
        
        # 创建状态栏
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("就绪")
    
    def create_menu_bar(self):
        """创建菜单栏"""
        menubar = self.menuBar()
        
        # 文件菜单
        file_menu = menubar.addMenu("文件(&F)")
        
        # 新建图
        new_action = QAction("新建图(&N)", self)
        new_action.setShortcut("Ctrl+N")
        new_action.triggered.connect(self.new_graph)
        file_menu.addAction(new_action)
        
        # 清空图
        clear_action = QAction("清空图(&C)", self)
        clear_action.setShortcut("Ctrl+L")
        clear_action.triggered.connect(self.clear_graph)
        file_menu.addAction(clear_action)
        
        file_menu.addSeparator()
        
        # 退出
        exit_action = QAction("退出(&X)", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # 算法菜单
        algorithm_menu = menubar.addMenu("算法(&A)")
        
        # 执行DFS
        dfs_action = QAction("执行DFS(&D)", self)
        dfs_action.setShortcut("F5")
        dfs_action.triggered.connect(self.execute_dfs)
        algorithm_menu.addAction(dfs_action)
        
        # 执行BFS
        bfs_action = QAction("执行BFS(&B)", self)
        bfs_action.setShortcut("F6")
        bfs_action.triggered.connect(self.execute_bfs)
        algorithm_menu.addAction(bfs_action)
        
        # 帮助菜单
        help_menu = menubar.addMenu("帮助(&H)")
        
        # 关于
        about_action = QAction("关于(&A)", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
        
        # 使用说明
        help_action = QAction("使用说明(&H)", self)
        help_action.triggered.connect(self.show_help)
        help_menu.addAction(help_action)
    
    def connect_signals(self):
        """连接信号和槽"""
        # 图输入页面的图改变信号
        self.input_page.graph_changed.connect(self.on_graph_changed)
        
        # 图遍历页面的遍历结果信号
        self.traversal_page.traversal_result.connect(self.on_traversal_result)
        
        # 标签页切换信号
        self.tab_widget.currentChanged.connect(self.on_tab_changed)
    
    def on_graph_changed(self, graph):
        """图改变时的处理
        
        Args:
            graph: 新的图对象
        """
        self.graph = graph
        
        # 更新各个页面
        self.traversal_page.set_graph(graph)
        self.visualization_page.set_graph(graph)
        
        # 更新状态栏
        if graph and graph.vertex_count > 0:
            edge_count = sum(sum(row) for row in graph.adjacency_matrix)
            self.status_bar.showMessage(f"图已更新: {graph.vertex_count} 个顶点, {edge_count} 条边")
        else:
            self.status_bar.showMessage("图已清空")
    
    def on_traversal_result(self, result, algorithm_name):
        """遍历结果处理
        
        Args:
            result: 遍历结果列表
            algorithm_name: 算法名称
        """
        if result:
            # 更新可视化页面
            self.visualization_page.set_traversal_path(result)
            self.visualization_page.set_current_algorithm(algorithm_name)
            
            # 切换到可视化页面
            self.tab_widget.setCurrentIndex(2)
            
            # 更新状态栏
            self.status_bar.showMessage(f"遍历完成: {len(result)} 个顶点({algorithm_name})")
        else:
            self.status_bar.showMessage("遍历失败或无结果")
    
    def on_tab_changed(self, index):
        """标签页切换时的处理
        
        Args:
            index: 新的标签页索引
        """
        tab_names = ["图输入", "图遍历", "图可视化"]
        if 0 <= index < len(tab_names):
            self.status_bar.showMessage(f"当前页面: {tab_names[index]}")
    
    def new_graph(self):
        """新建图"""
        # 切换到图输入页面
        self.tab_widget.setCurrentIndex(0)
        
        # 清空当前图
        self.clear_graph()
        
        self.status_bar.showMessage("已切换到图输入页面")
    
    def clear_graph(self):
        """清空图"""
        self.graph = None
        
        # 清空各个页面
        self.traversal_page.set_graph(None)
        self.visualization_page.set_graph(None)
        
        self.status_bar.showMessage("图已清空")
    
    def execute_dfs(self):
        """执行DFS"""
        if not self.graph or self.graph.vertex_count == 0:
            QMessageBox.warning(self, "警告", "请先输入图数据")
            return
        
        # 切换到遍历页面
        self.tab_widget.setCurrentIndex(1)
        
        # 设置算法为DFS
        self.traversal_page.algorithm_combo.setCurrentText("递归深度优先遍历 (DFS)")
        
        # 执行遍历
        self.traversal_page.execute_traversal()
        
        self.status_bar.showMessage("正在执行DFS...")
    
    def execute_bfs(self):
        """执行BFS"""
        if not self.graph or self.graph.vertex_count == 0:
            QMessageBox.warning(self, "警告", "请先输入图数据")
            return
        
        # 切换到遍历页面
        self.tab_widget.setCurrentIndex(1)
        
        # 设置算法为BFS
        self.traversal_page.algorithm_combo.setCurrentText("广度优先遍历 (BFS)")
        
        # 执行遍历
        self.traversal_page.execute_traversal()
        
        self.status_bar.showMessage("正在执行BFS...")
    
    def show_about(self):
        """显示关于对话框"""
        about_text = """
        <h3>图遍历算法可视化系统</h3>
        <p>版本: 1.0</p>
        <p>基于PyQt5开发的图遍历算法可视化系统</p>
        <p>支持DFS、BFS等算法的可视化演示</p>
        <p>作者: 汪君哲</p>
        """
        
        QMessageBox.about(self, "关于", about_text)
    
    def show_help(self):
        """显示使用说明"""
        help_text = """
        <h3>使用说明</h3>
        <p><b>1. 图输入页面:</b></p>
        <ul>
            <li>调整顶点数量（2-20个）</li>
            <li>在邻接矩阵中输入0或1</li>
            <li>使用随机生成功能</li>
        </ul>
        
        <p><b>2. 图遍历页面:</b></p>
        <ul>
            <li>选择起始顶点</li>
            <li>选择遍历算法（DFS/BFS）</li>
            <li>执行遍历并查看结果</li>
            <li>查看邻接链表表示</li>
        </ul>
        
        <p><b>3. 图可视化页面:</b></p>
        <ul>
            <li>查看图结构可视化</li>
            <li>控制遍历动画播放</li>
            <li>查看栈/队列状态</li>
            <li>点击顶点查看详细信息</li>
        </ul>
        
        <p><b>快捷键:</b></p>
        <ul>
            <li>Ctrl+N: 新建图</li>
            <li>Ctrl+L: 清空图</li>
            <li>F5: 执行DFS</li>
            <li>F6: 执行BFS</li>
        </ul>
        """
        
        QMessageBox.information(self, "使用说明", help_text)
    
    def closeEvent(self, event):
        """窗口关闭事件"""
        reply = QMessageBox.question(self, "确认退出", 
                                   "确定要退出程序吗？",
                                   QMessageBox.Yes | QMessageBox.No,
                                   QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            event.accept()
        else:
            event.ignore()
    
    def get_current_graph(self):
        """获取当前图对象
        
        Returns:
            当前图对象
        """
        return self.graph
    
    def get_input_page(self):
        """获取图输入页面
        
        Returns:
            InputPage对象
        """
        return self.input_page
    
    def get_traversal_page(self):
        """获取图遍历页面
        
        Returns:
            TraversalPage对象
        """
        return self.traversal_page
    
    def get_visualization_page(self):
        """获取图可视化页面
        
        Returns:
            VisualizationPage对象
        """
        return self.visualization_page
