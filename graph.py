class Graph:
    """图数据结构类，支持邻接矩阵和邻接链表表示"""
    
    def __init__(self, adjacency_matrix=None):
        """初始化图
        
        Args:
            adjacency_matrix: 邻接矩阵，如果为None则创建空图
        """
        if adjacency_matrix is None:
            self.adjacency_matrix = []
            self.vertex_count = 0
        else:
            self.adjacency_matrix = adjacency_matrix
            self.vertex_count = len(adjacency_matrix)
        
        # 最近一次遍历的信息（用于可视化显示栈/队列操作）
        self._last_traversal_ops = []  # 形如: {structure, action, value, step}
        self._last_traversal_type = ""  # DFS_R / DFS_I / BFS
        self._last_traversal_path = []
    
    def add_vertex(self):
        """添加一个顶点"""
        self.vertex_count += 1
        # 为邻接矩阵添加新行和新列
        for row in self.adjacency_matrix:
            row.append(0)
        self.adjacency_matrix.append([0] * self.vertex_count)
    
    def remove_vertex(self, vertex):
        """删除指定顶点
        
        Args:
            vertex: 要删除的顶点索引
        """
        if 0 <= vertex < self.vertex_count:
            # 删除邻接矩阵中的行和列
            del self.adjacency_matrix[vertex]
            for row in self.adjacency_matrix:
                del row[vertex]
            self.vertex_count -= 1
    
    def add_edge(self, from_vertex, to_vertex, weight=1):
        """添加边
        
        Args:
            from_vertex: 起始顶点
            to_vertex: 目标顶点
            weight: 边的权重
        """
        if (0 <= from_vertex < self.vertex_count and 
            0 <= to_vertex < self.vertex_count):
            self.adjacency_matrix[from_vertex][to_vertex] = weight
    
    def remove_edge(self, from_vertex, to_vertex):
        """删除边
        
        Args:
            from_vertex: 起始顶点
            to_vertex: 目标顶点
        """
        if (0 <= from_vertex < self.vertex_count and 
            0 <= to_vertex < self.vertex_count):
            self.adjacency_matrix[from_vertex][to_vertex] = 0
    
    def get_neighbors(self, vertex):
        """获取指定顶点的邻居
        
        Args:
            vertex: 顶点索引
            
        Returns:
            邻居顶点列表
        """
        if 0 <= vertex < self.vertex_count:
            neighbors = []
            for i, weight in enumerate(self.adjacency_matrix[vertex]):
                if weight > 0:
                    neighbors.append(i)
            return neighbors
        return []
    
    def get_adjacency_list(self):
        """获取邻接链表表示
        
        Returns:
            邻接链表字典
        """
        adjacency_list = {}
        for i in range(self.vertex_count):
            adjacency_list[i] = self.get_neighbors(i)
        return adjacency_list
    

    
    def is_connected(self):
        """检查图是否连通
        
        Returns:
            如果图连通返回True，否则返回False
        """
        if self.vertex_count == 0:
            return True
        
        # 从顶点0开始进行DFS，检查是否能访问所有顶点
        visited = set()
        self._dfs_connected(0, visited)
        return len(visited) == self.vertex_count
    
    def _dfs_connected(self, vertex, visited):
        """用于检查连通性的辅助DFS方法"""
        visited.add(vertex)
        for neighbor in self.get_neighbors(vertex):
            if neighbor not in visited:
                self._dfs_connected(neighbor, visited)
    
    def get_degree(self, vertex):
        """获取顶点的度数
        
        Args:
            vertex: 顶点索引
            
        Returns:
            顶点的度数
        """
        if 0 <= vertex < self.vertex_count:
            # 出度
            out_degree = sum(1 for weight in self.adjacency_matrix[vertex] if weight > 0)
            # 入度
            in_degree = sum(1 for row in self.adjacency_matrix if row[vertex] > 0)
            return out_degree + in_degree
        return 0
    
    def clear(self):
        """清空图"""
        self.adjacency_matrix = []
        self.vertex_count = 0
        self._last_traversal_ops = []
        self._last_traversal_type = ""
        self._last_traversal_path = []
    
    def set_adjacency_matrix(self, matrix):
        """设置邻接矩阵
        
        Args:
            matrix: 新的邻接矩阵
        """
        if matrix and len(matrix) == len(matrix[0]):
            self.adjacency_matrix = matrix
            self.vertex_count = len(matrix)
        else:
            raise ValueError("邻接矩阵必须是方阵")

    # ========================
    # 遍历算法 + 操作记录
    # ========================
    def _reset_traversal_logs(self):
        self._last_traversal_ops = []
        self._last_traversal_path = []

    def get_last_traversal_ops(self):
        """获取最近一次遍历的操作日志（栈/队列）"""
        return list(self._last_traversal_ops)

    def get_last_traversal_type(self):
        """获取最近一次遍历类型: DFS_R / DFS_I / BFS"""
        return self._last_traversal_type

    def get_last_traversal_path(self):
        """获取最近一次遍历路径"""
        return list(self._last_traversal_path)

    def dfs_recursive(self, start_vertex):
        """递归深度优先遍历，并记录递归调用栈的入/出情况
        
        Args:
            start_vertex: 起始顶点
        Returns:
            遍历顺序列表
        """
        if not (0 <= start_vertex < self.vertex_count):
            return []
        
        self._reset_traversal_logs()
        self._last_traversal_type = "DFS_R"
        visited = [False] * self.vertex_count
        order = []
        step = 0  # 已访问的顶点数（用于与动画步数对齐）
        already_pushed = set()

        def log(action, value):
            # 递归栈使用统一的 'stack' 与 push/pop
            self._last_traversal_ops.append({
                'structure': 'stack',
                'action': action,
                'value': value,
                'step': step  # 在当前已访问数量对应的步
            })

        def dfs(v):
            nonlocal step
            # 入栈（递归进入）
            if v not in already_pushed:
                already_pushed.add(v)
                log('push', v)
            visited[v] = True
            order.append(v)
            step += 1  # 访问一个顶点，动画步数+1
            # 邻居按编号排序，保证确定性
            for nei in sorted(self.get_neighbors(v)):
                if not visited[nei]:
                    dfs(nei)
            # 出栈（递归返回）
            log('pop', v)

        dfs(start_vertex)

        self._last_traversal_path = order
        return order

    def dfs_iterative(self, start_vertex):
        """非递归深度优先遍历，使用显式栈并记录入栈/出栈
        
        Args:
            start_vertex: 起始顶点
        Returns:
            遍历顺序列表
        """
        if not (0 <= start_vertex < self.vertex_count):
            return []
        
        self._reset_traversal_logs()
        self._last_traversal_type = "DFS_I"
        visited = [False] * self.vertex_count
        order = []
        step = 0
        stack = []
        already_pushed = set()

        def log(action, value):
            self._last_traversal_ops.append({
                'structure': 'stack',
                'action': action,
                'value': value,
                'step': step
            })

        # 起点入栈（不重复）
        if start_vertex not in already_pushed:
            stack.append(start_vertex)
            already_pushed.add(start_vertex)
            log('push', start_vertex)

        while stack:
            v = stack.pop()
            log('pop', v)
            if visited[v]:
                continue
            visited[v] = True
            order.append(v)
            step += 1
            # 为了保持与递归DFS近似的访问顺序，这里将邻居逆序入栈
            neighbors = sorted(self.get_neighbors(v), reverse=True)
            for nei in neighbors:
                if not visited[nei] and nei not in already_pushed:
                    stack.append(nei)
                    already_pushed.add(nei)
                    log('push', nei)

        self._last_traversal_path = order
        return order

    def bfs(self, start_vertex):
        """广度优先遍历，使用队列并记录入队/出队
        
        Args:
            start_vertex: 起始顶点
        Returns:
            遍历顺序列表
        """
        if not (0 <= start_vertex < self.vertex_count):
            return []
        
        from collections import deque
        self._reset_traversal_logs()
        self._last_traversal_type = "BFS"
        visited = [False] * self.vertex_count
        order = []
        step = 0
        queue = deque()

        def log(action, value):
            # 队列使用 enqueue/dequeue
            self._last_traversal_ops.append({
                'structure': 'queue',
                'action': action,
                'value': value,
                'step': step
            })

        queue.append(start_vertex)
        log('enqueue', start_vertex)

        while queue:
            v = queue.popleft()
            log('dequeue', v)
            if visited[v]:
                continue
            visited[v] = True
            order.append(v)
            step += 1
            for nei in sorted(self.get_neighbors(v)):
                if not visited[nei]:
                    queue.append(nei)
                    log('enqueue', nei)

        self._last_traversal_path = order
        return order
