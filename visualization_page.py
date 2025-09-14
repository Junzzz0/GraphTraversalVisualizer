from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QSplitter,
                             QLabel, QGroupBox, QTextEdit, QScrollArea)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont

from graph_canvas import GraphCanvas
from animation_page import AnimationPage

class VisualizationPage(QWidget):
    """图可视化页面"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.graph = None
        self.traversal_path = []
        self.current_algorithm = ""
        # 记录数据状态栏已显示过的入栈/入队顶点（按遍历类型分开）
        self._shown_incoming_stack = set()
        self._shown_incoming_queue = set()
        # 为每一步缓存显示的入栈/入队列表，避免同一步骤因定时刷新变为空
        self._cached_incoming_stack_by_step = {}
        self._cached_incoming_queue_by_step = {}
        self._stack_last_step_processed = -1
        self._queue_last_step_processed = -1
        self.init_ui()
        self.connect_signals()
    
    def init_ui(self):
        """初始化用户界面"""
        layout = QVBoxLayout()
        
        # 标题
        title = QLabel("图可视化页面")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # 创建分割器，左侧是画布，右侧是控制面板
        splitter = QSplitter(Qt.Horizontal)
        
        # 左侧：图可视化画布
        left_widget = QWidget()
        left_layout = QVBoxLayout()
        
        canvas_group = QGroupBox("图结构可视化")
        canvas_layout = QVBoxLayout()
        
        self.graph_canvas = GraphCanvas()
        canvas_layout.addWidget(self.graph_canvas)
        
        # 画布信息显示
        canvas_info_layout = QHBoxLayout()
        
        self.vertex_info_label = QLabel("顶点: 0")
        canvas_info_layout.addWidget(self.vertex_info_label)
        
        self.edge_info_label = QLabel("边: 0")
        canvas_info_layout.addWidget(self.edge_info_label)
        
        self.selected_vertex_label = QLabel("选中: 无")
        canvas_info_layout.addWidget(self.selected_vertex_label)
        
        canvas_layout.addLayout(canvas_info_layout)
        
        canvas_group.setLayout(canvas_layout)
        left_layout.addWidget(canvas_group)
        
        left_widget.setLayout(left_layout)
        splitter.addWidget(left_widget)
        
        # 右侧：动画控制面板
        right_widget = QWidget()
        right_layout = QVBoxLayout()
        
        # 动画控制页面
        self.animation_page = AnimationPage()
        right_layout.addWidget(self.animation_page)
        
        # 栈/队列状态显示（扩大显示区域）
        stack_queue_group = QGroupBox("数据结构状态")
        stack_queue_layout = QVBoxLayout()
        
        self.stack_queue_text = QTextEdit()
        # 删除最大高度限制，让数据结构信息占据更多空间
        # self.stack_queue_text.setMaximumHeight(150)
        self.stack_queue_text.setReadOnly(True)
        stack_queue_layout.addWidget(self.stack_queue_text)
        
        stack_queue_group.setLayout(stack_queue_layout)
        right_layout.addWidget(stack_queue_group)
        
        right_widget.setLayout(right_layout)
        splitter.addWidget(right_widget)
        
        # 设置分割器比例
        splitter.setSizes([600, 400])
        
        layout.addWidget(splitter)
        
        self.setLayout(layout)
        
        # 初始化显示
        self.update_display()
    
    def set_graph(self, graph):
        """设置图对象并更新画布/信息"""
        self.graph = graph
        self.graph_canvas.set_graph(graph)
        self.update_display()
    
    def connect_signals(self):
        """连接信号和槽"""
        # 画布顶点点击信号
        self.graph_canvas.vertex_clicked.connect(self.on_vertex_clicked)
        
        # 动画控制信号
        self.animation_page.animation_control.connect(self.on_animation_control)
    
    def on_vertex_clicked(self, vertex):
        """顶点被点击时的处理
        
        Args:
            vertex: 被点击的顶点索引
        """
        if self.graph and 0 <= vertex < self.graph.vertex_count:
            self.selected_vertex_label.setText(f"选中: 顶点 {vertex}")
            
            # 显示顶点信息
            neighbors = self.graph.get_neighbors(vertex)
            degree = self.graph.get_degree(vertex)
            
            info = f"顶点 {vertex} 信息:\n"
            info += f"邻居: {neighbors}\n"
            info += f"度数: {degree}"
            
            # 可以在这里添加更多顶点信息的显示
        else:
            self.selected_vertex_label.setText("选中: 无")
    
    def on_animation_control(self, command, data):
        """动画控制命令处理
        
        Args:
            command: 控制命令
            data: 相关数据
        """
        if command == "play":
            self.graph_canvas.start_animation()
        elif command == "pause":
            self.graph_canvas.stop_animation()
        elif command == "stop":
            # self.graph_canvas.clear_highlights()
            pass
        elif command == "reset":
            self.graph_canvas.clear_highlights()
            if data:
                self.graph_canvas.set_traversal_path(data)
        elif command == "step":
            # 更新画布显示到指定步骤
            self.update_canvas_to_step(data)
        
        # 实时更新栈/队列状态显示
        self.update_stack_queue_display()
        
        # 如果正在播放动画，设置定时器来实时更新显示
        if command == "play":
            self.start_real_time_update()
        elif command in ["pause", "stop", "reset"]:
            self.stop_real_time_update()
    
    def start_real_time_update(self):
        """开始实时更新栈/队列显示"""
        # 创建一个定时器来实时更新显示
        if not hasattr(self, 'update_timer'):
            from PyQt5.QtCore import QTimer
            self.update_timer = QTimer()
            self.update_timer.timeout.connect(self.update_stack_queue_display)
        
        # 每500毫秒更新一次显示（降低频率，减少刷新）
        self.update_timer.start(500)
    
    def stop_real_time_update(self):
        """停止实时更新栈/队列显示"""
        if hasattr(self, 'update_timer') and self.update_timer.isActive():
            self.update_timer.stop()
    
    def update_canvas_to_step(self, step):
        """更新画布显示到指定步骤
        
        Args:
            step: 步骤索引
        """
        if not self.traversal_path or step < 0:
            return
        
        # 清除之前的高亮
        self.graph_canvas.clear_highlights()
        
        # 高亮到指定步骤的所有顶点和边
        for i in range(min(step + 1, len(self.traversal_path))):
            vertex = self.traversal_path[i]
            self.graph_canvas.highlight_vertex(vertex)
            
            # 高亮边（除了第一步）
            if i > 0:
                prev_vertex = self.traversal_path[i - 1]
                self.graph_canvas.highlight_edge(prev_vertex, vertex)
    
    
    def update_display(self):
        """更新显示内容"""
        if self.graph:
            # 更新图信息
            vertex_count = self.graph.vertex_count
            edge_count = sum(sum(row) for row in self.graph.adjacency_matrix)
            
            self.vertex_info_label.setText(f"顶点: {vertex_count}")
            self.edge_info_label.setText(f"边: {edge_count}")
            
            # 更新栈/队列显示
            self.update_stack_queue_display()
        else:
            self.vertex_info_label.setText("顶点: 0")
            self.edge_info_label.setText("边: 0")
            self.selected_vertex_label.setText("选中: 无")
            self.stack_queue_text.setText("请先输入图数据")
    
    def get_graph_canvas(self):
        """获取图画布对象
        
        Returns:
            GraphCanvas对象
        """
        return self.graph_canvas
    
    def get_animation_page(self):
        """获取动画控制页面对象
        
        Returns:
            AnimationPage对象
        """
        return self.animation_page

    def set_traversal_path(self, path):
        """设置遍历路径并同步到动画和画布"""
        self.traversal_path = path or []
        # 新遍历开始，重置已显示集合
        self._shown_incoming_stack = set()
        self._shown_incoming_queue = set()
        self._cached_incoming_stack_by_step = {}
        self._cached_incoming_queue_by_step = {}
        self._stack_last_step_processed = -1
        self._queue_last_step_processed = -1
        self.animation_page.set_traversal_path(self.traversal_path)
        self.graph_canvas.set_traversal_path(self.traversal_path)
        # 立即刷新一次数据结构显示
        self.update_stack_queue_display()

    def set_current_algorithm(self, name):
        """设置当前算法名称"""
        self.current_algorithm = name or ""
        # 这里可以根据算法调整右侧标题或提示，目前仅存储
        # 切换算法时清空已显示集合，避免跨算法污染
        self._shown_incoming_stack = set()
        self._shown_incoming_queue = set()
        self._cached_incoming_stack_by_step = {}
        self._cached_incoming_queue_by_step = {}
        self._stack_last_step_processed = -1
        self._queue_last_step_processed = -1
        self.update_stack_queue_display()

    def update_stack_queue_display(self):
        """仅显示: 算法名称、当前栈/队列、出栈/出队顶点、入栈/入队顶点"""
        if not self.graph:
            self.stack_queue_text.setText("请先输入图数据")
            return
        
        # 取最近遍历信息
        try:
            ops = getattr(self.graph, 'get_last_traversal_ops', lambda: [])()
            path = getattr(self.graph, 'get_last_traversal_path', lambda: [])()
            ttype = getattr(self.graph, 'get_last_traversal_type', lambda: "")()
        except Exception:
            ops, path, ttype = [], [], ""
        
        # 当前步数与当前处理顶点
        current_step = self.animation_page.get_current_step() if hasattr(self.animation_page, 'get_current_step') else len(path)
        current_vertex = path[current_step - 1] if current_step > 0 and current_step <= len(path) else None
        visited_set = set(path[:current_step])
        
        #（保留 visible_ops 以便需要时扩展）
        visible_ops = [op for op in ops if op.get('step', 0) <= current_step]
        
        # 入栈/入队顶点：当前处理顶点尚未访问的邻居（用于显示，不用于当前栈计算）
        incoming_current = []
        if current_vertex is not None:
            try:
                neighbors = sorted(self.graph.get_neighbors(current_vertex))
            except Exception:
                neighbors = []
            incoming_current = [n for n in neighbors if n not in visited_set]
        
        # 若为DFS，按规则计算当前栈：
        # 当前栈 = 上一步的栈 + 上一步的入栈顶点 − 这一步的出栈顶点
        if ttype.startswith('DFS'):
            def incoming_at_step(step_index):
                # 入栈顶点定义为与“该步的出栈顶点”相连且尚未访问的邻居
                # 这里返回第 step_index 步的入栈顶点列表
                if step_index <= 0 or step_index > len(path):
                    return []
                out_v = path[step_index - 1]
                visited_up_to_step = set(path[:step_index])
                try:
                    nbs = sorted(self.graph.get_neighbors(out_v))
                except Exception:
                    nbs = []
                return [n for n in nbs if n not in visited_up_to_step]
            
            # 自底向上构造到 current_step 的栈
            stack_now = []
            steps_to_build = min(current_step, len(path))
            for s in range(1, steps_to_build + 1):
                prev_stack = stack_now
                prev_incoming = incoming_at_step(s - 1)
                # 不重复入栈
                merged = list(prev_stack)
                for x in prev_incoming:
                    if x not in merged:
                        merged.append(x)
                # 减去这一步的出栈顶点
                popped = path[s - 1]
                if popped in merged:
                    merged.remove(popped)
                stack_now = merged
            
            # 仅在步数变化时计算并记录“本步新入栈顶点”，否则复用缓存，避免同一步骤刷新后变空
            if current_step != self._stack_last_step_processed:
                new_incoming = [n for n in incoming_current if n not in self._shown_incoming_stack]
                self._cached_incoming_stack_by_step[current_step] = list(new_incoming)
                for n in new_incoming:
                    self._shown_incoming_stack.add(n)
                self._stack_last_step_processed = current_step
            else:
                new_incoming = self._cached_incoming_stack_by_step.get(current_step, [])
            
            algo_line = f"算法: {self.current_algorithm or ''}"
            struct_line = f"当前栈: {stack_now}"
            out_line = f"出栈顶点: {current_vertex if current_vertex is not None else '无'}"
            in_line = f"入栈顶点: {new_incoming}"
            self.stack_queue_text.setText("\n".join([algo_line, struct_line, out_line, in_line]))
            return
        
        # BFS 情况：按 DFS 的格式与逻辑输出
        # 仅在步数变化时计算并记录“本步新入队顶点”，否则复用缓存
        if current_step != self._queue_last_step_processed:
            new_incoming_q = [n for n in incoming_current if n not in self._shown_incoming_queue]
            self._cached_incoming_queue_by_step[current_step] = list(new_incoming_q)
            for n in new_incoming_q:
                self._shown_incoming_queue.add(n)
            self._queue_last_step_processed = current_step
        else:
            new_incoming_q = self._cached_incoming_queue_by_step.get(current_step, [])
        
        # 计算当前队列：上一队列 + 上一步入队 − 这一步出队
        def incoming_at_step_q(step_index):
            if step_index <= 0 or step_index > len(path):
                return []
            out_v = path[step_index - 1]
            visited_up_to_step = set(path[:step_index])
            try:
                nbs = sorted(self.graph.get_neighbors(out_v))
            except Exception:
                nbs = []
            return [n for n in nbs if n not in visited_up_to_step]
        
        queue_now = []
        steps_to_build_q = min(current_step, len(path))
        for s in range(1, steps_to_build_q + 1):
            prev_queue = queue_now
            prev_incoming = incoming_at_step_q(s - 1)
            merged_q = list(prev_queue)
            for x in prev_incoming:
                if x not in merged_q:
                    merged_q.append(x)
            popped_q = path[s - 1]
            if popped_q in merged_q:
                merged_q.remove(popped_q)
            queue_now = merged_q
        
        algo_line = f"算法: {self.current_algorithm or ''}"
        struct_line = f"当前队列: {queue_now}"
        out_line = f"出队顶点: {current_vertex if current_vertex is not None else '无'}"
        in_line = f"入队顶点: {new_incoming_q}"
        self.stack_queue_text.setText("\n".join([algo_line, struct_line, out_line, in_line]))
    