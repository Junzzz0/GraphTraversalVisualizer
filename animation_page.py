from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
                             QLabel, QPushButton, QSlider, QSpinBox, 
                             QGroupBox, QTextEdit, QProgressBar)
from PyQt5.QtCore import Qt, pyqtSignal, QTimer
from PyQt5.QtGui import QFont

class AnimationPage(QWidget):
    """动画控制页面"""
    
    # 信号定义
    animation_control = pyqtSignal(str, object)  # 动画控制信号
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.traversal_path = []
        self.current_step = 0
        self.is_playing = False
        self.animation_speed = 1000  # 毫秒
        self.init_ui()
        
        # 动画定时器
        self.animation_timer = QTimer()
        self.animation_timer.timeout.connect(self.next_step)
    
    def init_ui(self):
        """初始化用户界面"""
        layout = QVBoxLayout()
        
        # 标题
        title = QLabel("动画控制页面")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # 播放控制面板
        control_group = QGroupBox("播放控制")
        control_layout = QVBoxLayout()
        
        # 播放按钮行
        play_layout = QHBoxLayout()
        
        self.play_btn = QPushButton("播放")
        self.play_btn.clicked.connect(self.play_animation)
        play_layout.addWidget(self.play_btn)
        
        self.pause_btn = QPushButton("暂停")
        self.pause_btn.clicked.connect(self.pause_animation)
        self.pause_btn.setEnabled(False)
        play_layout.addWidget(self.pause_btn)
        
        self.stop_btn = QPushButton("停止")
        self.stop_btn.clicked.connect(self.stop_animation)
        self.stop_btn.setEnabled(False)
        play_layout.addWidget(self.stop_btn)
        # 移除显示：隐藏停止按钮
        self.stop_btn.setVisible(False)
        
        self.reset_btn = QPushButton("重置")
        self.reset_btn.clicked.connect(self.reset_animation)
        play_layout.addWidget(self.reset_btn)
        # 移除显示：隐藏重置按钮
        self.reset_btn.setVisible(False)
        
        control_layout.addLayout(play_layout)
        
        # 步进控制
        step_layout = QHBoxLayout()
        
        self.prev_step_btn = QPushButton("上一步")
        self.prev_step_btn.clicked.connect(self.previous_step)
        step_layout.addWidget(self.prev_step_btn)
        # 移除显示：隐藏上一步按钮
        self.prev_step_btn.setVisible(False)
        
        self.next_step_btn = QPushButton("下一步")
        self.next_step_btn.clicked.connect(self.next_step)
        step_layout.addWidget(self.next_step_btn)
        # 移除显示：隐藏下一步按钮
        self.next_step_btn.setVisible(False)
        
        control_layout.addLayout(step_layout)
        
        control_group.setLayout(control_layout)
        layout.addWidget(control_group)
        
        # 速度控制
        speed_group = QGroupBox("速度控制")
        speed_layout = QHBoxLayout()
        
        speed_layout.addWidget(QLabel("动画速度:"))
        
        self.speed_slider = QSlider(Qt.Horizontal)
        self.speed_slider.setRange(100, 3000)
        self.speed_slider.setValue(1000)
        self.speed_slider.setTickPosition(QSlider.TicksBelow)
        self.speed_slider.setTickInterval(500)
        self.speed_slider.valueChanged.connect(self.on_speed_changed)
        speed_layout.addWidget(self.speed_slider)
        
        self.speed_spinbox = QSpinBox()
        self.speed_spinbox.setRange(100, 3000)
        self.speed_spinbox.setValue(1000)
        self.speed_spinbox.setSuffix(" ms")
        self.speed_spinbox.valueChanged.connect(self.on_speed_spinbox_changed)
        speed_layout.addWidget(self.speed_spinbox)
        
        speed_group.setLayout(speed_layout)
        layout.addWidget(speed_group)
        
        # 进度显示
        progress_group = QGroupBox("播放进度")
        progress_layout = QVBoxLayout()
        
        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        progress_layout.addWidget(self.progress_bar)
        
        # 进度信息
        progress_info_layout = QHBoxLayout()
        
        self.step_label = QLabel("步骤: 0/0")
        progress_info_layout.addWidget(self.step_label)
        
        self.time_label = QLabel("时间: 0.0s")
        progress_info_layout.addWidget(self.time_label)
        
        progress_layout.addLayout(progress_info_layout)
        
        progress_group.setLayout(progress_layout)
        layout.addWidget(progress_group)
        
        # 删除动画信息显示部分
        
        self.setLayout(layout)
        
        # 初始化显示
        self.update_display()
    
    def set_traversal_path(self, path):
        """设置遍历路径
        
        Args:
            path: 遍历路径列表
        """
        self.traversal_path = path
        self.current_step = 0
        self.is_playing = False
        
        # 停止当前动画
        self.animation_timer.stop()
        
        # 更新UI状态
        self.update_ui_state()
        self.update_display()
        
        # 发出重置信号
        self.animation_control.emit("reset", path)
    
    def play_animation(self):
        """播放动画"""
        if not self.traversal_path:
            return
        
        self.is_playing = True
        self.animation_timer.start(self.animation_speed)
        self.update_ui_state()
        
        # 发出播放信号
        self.animation_control.emit("play", None)
    
    def pause_animation(self):
        """暂停动画"""
        self.is_playing = False
        self.animation_timer.stop()
        self.update_ui_state()
        
        # 发出暂停信号
        self.animation_control.emit("pause", None)
    
    def stop_animation(self):
        """停止动画"""
        self.is_playing = False
        self.animation_timer.stop()
        self.current_step = 0
        self.update_ui_state()
        
        # 发出停止信号
        self.animation_control.emit("stop", None)
    
    def reset_animation(self):
        """重置动画"""
        self.is_playing = False
        self.animation_timer.stop()
        self.current_step = 0
        self.update_ui_state()
        
        # 发出重置信号
        self.animation_control.emit("reset", self.traversal_path)
    
    def next_step(self):
        """下一步"""
        if self.current_step < len(self.traversal_path):
            self.current_step += 1
            self.update_display()
            
            # 发出步骤信号
            self.animation_control.emit("step", self.current_step - 1)
            
            # 如果到达末尾，停止动画
            if self.current_step >= len(self.traversal_path):
                self.stop_animation()
    
    def previous_step(self):
        """上一步"""
        if self.current_step > 0:
            self.current_step -= 1
            self.update_display()
            
            # 发出步骤信号
            self.animation_control.emit("step", self.current_step)
    
    def on_speed_changed(self, value):
        """速度滑块改变时的处理
        
        Args:
            value: 新的速度值
        """
        self.animation_speed = value
        self.speed_spinbox.setValue(value)
        
        # 如果正在播放，更新定时器间隔
        if self.is_playing:
            self.animation_timer.setInterval(value)
    
    def on_speed_spinbox_changed(self, value):
        """速度输入框改变时的处理
        
        Args:
            value: 新的速度值
        """
        self.animation_speed = value
        self.speed_slider.setValue(value)
        
        # 如果正在播放，更新定时器间隔
        if self.is_playing:
            self.animation_timer.setInterval(value)
    
    def update_ui_state(self):
        """更新UI状态"""
        has_path = bool(self.traversal_path)
        is_at_start = self.current_step == 0
        is_at_end = self.current_step >= len(self.traversal_path)
        
        # 播放按钮状态
        self.play_btn.setEnabled(has_path and not self.is_playing)
        self.pause_btn.setEnabled(self.is_playing)
        self.stop_btn.setEnabled(has_path and (self.is_playing or self.current_step > 0))
        self.reset_btn.setEnabled(has_path and self.current_step > 0)
        
        # 步进按钮状态
        self.prev_step_btn.setEnabled(has_path and not is_at_start)
        self.next_step_btn.setEnabled(has_path and not is_at_end)
        
        # 速度控制状态
        speed_enabled = has_path
        self.speed_slider.setEnabled(speed_enabled)
        self.speed_spinbox.setEnabled(speed_enabled)
    
    def update_display(self):
        """更新显示内容"""
        if not self.traversal_path:
            self.progress_bar.setValue(0)
            self.step_label.setText("步骤: 0/0")
            self.time_label.setText("时间: 0.0s")
            return
        
        # 更新进度条
        total_steps = len(self.traversal_path)
        if total_steps > 0:
            progress = int((self.current_step / total_steps) * 100)
            self.progress_bar.setValue(progress)
        
        # 更新步骤标签
        self.step_label.setText(f"步骤: {self.current_step}/{total_steps}")
        
        # 更新时间标签
        elapsed_time = (self.current_step * self.animation_speed) / 1000.0
        self.time_label.setText(f"时间: {elapsed_time:.1f}s")
    
    def get_current_step(self):
        """获取当前步骤
        
        Returns:
            当前步骤索引
        """
        return self.current_step
    
    def get_traversal_path(self):
        """获取遍历路径
        
        Returns:
            遍历路径列表
        """
        return self.traversal_path
    
    def is_animation_playing(self):
        """检查动画是否正在播放
        
        Returns:
            如果正在播放返回True，否则返回False
        """
        return self.is_playing
