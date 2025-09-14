import sys
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QComboBox
from PyQt5.QtCore import Qt, QTimer, pyqtSignal
from PyQt5.QtGui import QPainter, QPen, QBrush, QColor, QFont
import math

class GraphCanvas(QWidget):
    """图可视化画布"""
    
    # 信号定义
    vertex_clicked = pyqtSignal(int)  # 顶点被点击时发出信号
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.graph = None
        self.vertex_positions = []  # 顶点位置
        self.selected_vertex = -1   # 当前选中的顶点
        self.highlighted_vertices = []  # 高亮的顶点
        self.highlighted_edges = []     # 高亮的边
        self.traversal_path = []        # 遍历路径
        self.current_step = 0           # 当前动画步骤
        
        # 动画定时器
        self.animation_timer = QTimer()
        self.animation_timer.timeout.connect(self.next_animation_step)
        self.animation_speed = 1000  # 动画速度（毫秒）
        
        # 设置画布属性
        self.setMinimumSize(900, 700)
        self.setMouseTracking(True)
        
        # 样式设置
        self.vertex_radius = 25
        self.vertex_color = QColor(100, 150, 255)
        self.selected_color = QColor(255, 100, 100)
        self.highlighted_color = QColor(255, 255, 100)
        self.edge_color = QColor(100, 100, 100)
        self.highlighted_edge_color = QColor(255, 100, 100)
        self.text_color = QColor(0, 0, 0)
        
    def set_graph(self, graph):
        """设置要显示的图
        
        Args:
            graph: Graph对象
        """
        self.graph = graph
        self.calculate_vertex_positions()
        self.clear_highlights()
        self.update()
    
    def calculate_vertex_positions(self):
        """计算顶点在画布上的位置"""
        if not self.graph or self.graph.vertex_count == 0:
            self.vertex_positions = []
            return
        
        self.vertex_positions = []
        center_x = self.width() // 2
        center_y = self.height() // 2
        radius = min(self.width(), self.height()) // 2.2
        
        for i in range(self.graph.vertex_count):
            angle = 2 * math.pi * i / self.graph.vertex_count
            x = center_x + radius * math.cos(angle)
            y = center_y + radius * math.sin(angle)
            self.vertex_positions.append((int(x), int(y)))
    
    def clear_highlights(self):
        """清除所有高亮"""
        self.highlighted_vertices = []
        self.highlighted_edges = []
        self.traversal_path = []
        self.current_step = 0
        self.selected_vertex = -1
        self.update()
    
    def highlight_vertex(self, vertex):
        """高亮指定顶点
        
        Args:
            vertex: 顶点索引
        """
        if 0 <= vertex < self.graph.vertex_count:
            self.highlighted_vertices.append(vertex)
            self.update()
    
    def highlight_edge(self, from_vertex, to_vertex):
        """高亮指定边
        
        Args:
            from_vertex: 起始顶点
            to_vertex: 目标顶点
        """
        # if (0 <= from_vertex < self.graph.vertex_count and 
        #     0 <= to_vertex < self.graph.vertex_count):
        #     self.highlighted_edges.append((from_vertex, to_vertex))
        #     self.update()
        pass
    
    def set_traversal_path(self, path):
        """设置遍历路径
        
        Args:
            path: 遍历顺序列表
        """
        self.traversal_path = path
        self.current_step = 0
        self.highlighted_vertices = []
        self.highlighted_edges = []
        self.update()
    
    def start_animation(self):
        """开始遍历动画"""
        if self.traversal_path:
            self.current_step = 0
            self.animation_timer.start(self.animation_speed)
    
    def stop_animation(self):
        """停止遍历动画"""
        self.animation_timer.stop()
    
    def next_animation_step(self):
        """执行下一步动画"""
        if self.current_step < len(self.traversal_path):
            # 高亮当前顶点
            current_vertex = self.traversal_path[self.current_step]
            self.highlight_vertex(current_vertex)
            
            # 如果有前一个顶点，高亮边
            if self.current_step > 0:
                prev_vertex = self.traversal_path[self.current_step - 1]
                self.highlight_edge(prev_vertex, current_vertex)
            
            self.current_step += 1
        else:
            self.stop_animation()
    
    def set_animation_speed(self, speed):
        """设置动画速度
        
        Args:
            speed: 速度（毫秒）
        """
        self.animation_speed = speed
        if self.animation_timer.isActive():
            self.animation_timer.setInterval(speed)
    
    def mousePressEvent(self, event):
        """鼠标点击事件"""
        if event.button() == Qt.LeftButton:
            # 检查是否点击了顶点
            clicked_vertex = self.get_vertex_at_position(event.pos())
            if clicked_vertex != -1:
                self.selected_vertex = clicked_vertex
                self.vertex_clicked.emit(clicked_vertex)
                self.update()
    
    def get_vertex_at_position(self, pos):
        """获取指定位置的顶点索引
        
        Args:
            pos: 位置坐标
            
        Returns:
            顶点索引，如果没有顶点则返回-1
        """
        for i, (x, y) in enumerate(self.vertex_positions):
            distance = math.sqrt((pos.x() - x) ** 2 + (pos.y() - y) ** 2)
            if distance <= self.vertex_radius:
                return i
        return -1
    
    def paintEvent(self, event):
        """绘制事件"""
        if not self.graph or self.graph.vertex_count == 0:
            return
        
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # 绘制边
        self.draw_edges(painter)
        
        # 绘制顶点
        self.draw_vertices(painter)
        
        # 绘制标签
        self.draw_labels(painter)
    
    def draw_edges(self, painter):
        """绘制边"""
        if not self.graph:
            return
        
        # 用于记录已经绘制过的边，避免重复绘制双向边
        drawn_edges = set()
        
        for i in range(self.graph.vertex_count):
            for j in range(self.graph.vertex_count):
                if self.graph.adjacency_matrix[i][j] > 0:
                    # 检查是否已经绘制过这条边（双向边的情况）
                    if (i, j) in drawn_edges or (j, i) in drawn_edges:
                        continue
                    
                    # 检查是否为双向边
                    is_bidirectional = (self.graph.adjacency_matrix[j][i] > 0)
                    
                    # 设置边的颜色
                    pen = QPen(self.edge_color, 2)
                    painter.setPen(pen)
                    
                    # 绘制边
                    start_pos = self.vertex_positions[i]
                    end_pos = self.vertex_positions[j]
                    
                    if is_bidirectional:
                        # 双向边：绘制无箭头的直线
                        painter.drawLine(start_pos[0], start_pos[1], 
                                       end_pos[0], end_pos[1])
                        # 标记这条边已经绘制过
                        drawn_edges.add((i, j))
                        drawn_edges.add((j, i))
                    else:
                        # 单向边：绘制带箭头的边
                        # 计算箭头位置（考虑顶点半径）
                        arrow_start, arrow_end = self.calculate_arrow_positions(start_pos, end_pos)
                        
                        # 绘制边
                        painter.drawLine(arrow_start[0], arrow_start[1], 
                                       arrow_end[0], arrow_end[1])
                        
                        # 绘制箭头
                        self.draw_arrow(painter, arrow_start, arrow_end, pen.color())
                        
                        # 标记这条边已经绘制过
                        drawn_edges.add((i, j))
    
    def calculate_arrow_positions(self, start_pos, end_pos):
        """计算箭头位置"""
        dx = end_pos[0] - start_pos[0]
        dy = end_pos[1] - start_pos[1]
        length = math.sqrt(dx * dx + dy * dy)
        
        if length == 0:
            return start_pos, end_pos
        
        dx /= length
        dy /= length

        arrow_start_x = start_pos[0] + dx * self.vertex_radius
        arrow_start_y = start_pos[1] + dy * self.vertex_radius
        arrow_end_x = end_pos[0] - dx * self.vertex_radius
        arrow_end_y = end_pos[1] - dy * self.vertex_radius

        return ((int(arrow_start_x), int(arrow_start_y)), 
                (int(arrow_end_x), int(arrow_end_y)))
    
    def draw_arrow(self, painter, start_pos, end_pos, color):
        """绘制箭头
        
        Args:
            painter: QPainter对象
            start_pos: 箭头起始位置 (x, y)
            end_pos: 箭头结束位置 (x, y)
            color: 箭头颜色
        """
        # 计算箭头方向
        dx = end_pos[0] - start_pos[0]
        dy = end_pos[1] - start_pos[1]
        length = math.sqrt(dx * dx + dy * dy)
        
        if length == 0:
            return
        
        # 归一化方向向量
        dx /= length
        dy /= length
        
        # 箭头参数
        arrow_length = 15  # 箭头长度
        arrow_angle = math.pi / 6  # 箭头角度（30度）
        
        # 计算箭头的两个端点
        cos_angle = math.cos(arrow_angle)
        sin_angle = math.sin(arrow_angle)
        
        # 箭头左端点
        arrow_left_x = end_pos[0] - arrow_length * (dx * cos_angle + dy * sin_angle)
        arrow_left_y = end_pos[1] - arrow_length * (dy * cos_angle - dx * sin_angle)
        
        # 箭头右端点
        arrow_right_x = end_pos[0] - arrow_length * (dx * cos_angle - dy * sin_angle)
        arrow_right_y = end_pos[1] - arrow_length * (dy * cos_angle + dx * sin_angle)
        
        # 设置箭头颜色
        painter.setPen(QPen(color, 2))
        
        # 绘制箭头
        painter.drawLine(end_pos[0], end_pos[1], int(arrow_left_x), int(arrow_left_y))
        painter.drawLine(end_pos[0], end_pos[1], int(arrow_right_x), int(arrow_right_y))

    def draw_vertices(self, painter):
        """绘制顶点"""
        for i, (x, y) in enumerate(self.vertex_positions):
            # 确定顶点颜色
            if i == self.selected_vertex:
                brush = QBrush(self.selected_color)
            elif i in self.highlighted_vertices:
                brush = QBrush(self.highlighted_color)
            else:
                brush = QBrush(self.vertex_color)
            
            painter.setBrush(brush)
            painter.setPen(QPen(Qt.black, 2))
            
            # 绘制顶点圆形
            painter.drawEllipse(x - self.vertex_radius, 
                               y - self.vertex_radius,
                               self.vertex_radius * 2, 
                               self.vertex_radius * 2)
    
    def draw_labels(self, painter):
        """绘制顶点标签"""
        painter.setPen(self.text_color)
        font = QFont()
        font.setPointSize(12)
        font.setBold(True)
        painter.setFont(font)
        
        for i, (x, y) in enumerate(self.vertex_positions):
            # 绘制顶点编号
            text = str(i)
            text_rect = painter.fontMetrics().boundingRect(text)
            text_x = x - text_rect.width() // 2
            text_y = y + text_rect.height() // 2
            painter.drawText(text_x, text_y, text)
    
    def resizeEvent(self, event):
        """窗口大小改变事件"""
        super().resizeEvent(event)
        self.calculate_vertex_positions()
        self.update()
