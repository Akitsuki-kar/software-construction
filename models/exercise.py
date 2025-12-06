from models.binary_operation import AdditionOperation, SubtractionOperation


class Exercise:
    """习题类"""
    
    def __init__(self, problems=None):
        self.problems = problems if problems else []
    
    def add_problem(self, operation):
        """添加题目"""
        self.problems.append(operation)
    
    def remove_problem(self, index):
        """删除题目"""
        if 0 <= index < len(self.problems):
            del self.problems[index]
    
    def get_problem(self, index):
        """获取题目"""
        if 0 <= index < len(self.problems):
            return self.problems[index]
        return None
    
    def get_problems_count(self):
        """获取题目数量"""
        return len(self.problems)
    
    def __str__(self):
        return '\n'.join([str(problem) for problem in self.problems])


class ArithmeticExercise(Exercise):
    """算术习题类"""
    
    def __init__(self, problems=None):
        super().__init__(problems)
    
    def generate_mixed_problems(self, count):
        """生成混合运算题目"""
        import random
        
        for _ in range(count):
            op_type = random.choice(['+', '-'])
            if op_type == '+':
                # 生成加法题目
                a = random.randint(0, 100)
                b = random.randint(0, 100 - a)
                operation = AdditionOperation(a, b)
            else:
                # 生成减法题目
                a = random.randint(0, 100)
                b = random.randint(0, a)
                operation = SubtractionOperation(a, b)
            
            self.add_problem(operation)
    
    def to_string_list(self, with_answers=True):
        """将题目转换为字符串列表"""
        result = []
        for problem in self.problems:
            if with_answers:
                result.append(str(problem))
            else:
                symbol = problem.get_symbol()
                result.append(f"{problem.left_operand} {symbol} {problem.right_operand} = ?")
        return result


# 新增：OperationBase类，用于构建算式基（题库）
class OperationBase:
    """算式基类，用于管理题库"""
    
    def __init__(self, filename="operation_base.csv"):
        self.filename = filename
        self.operations = []
        self.load_operations()
    
    def load_operations(self):
        """从CSV文件加载算式基"""
        import os
        import csv
        
        if not os.path.exists(self.filename):
            # 如果文件不存在，创建默认的算式基
            self.create_default_base()
            return
        
        try:
            with open(self.filename, 'r', encoding='utf-8') as file:
                reader = csv.reader(file)
                next(reader)  # 跳过标题行
                
                for row in reader:
                    if len(row) >= 4:
                        op_type, left, right, result = row[0], int(row[1]), int(row[2]), int(row[3])
                        if op_type == "addition":
                            operation = AdditionOperation(left, right)
                        elif op_type == "subtraction":
                            operation = SubtractionOperation(left, right)
                        else:
                            continue
                        
                        # 检查是否重复
                        if not self.is_duplicate(operation):
                            self.operations.append(operation)
        except Exception as e:
            print(f"加载算式基时出错: {e}")
            # 出错时创建默认算式基
            self.create_default_base()
    
    def save_operations(self):
        """保存算式基到CSV文件"""
        import csv
        
        try:
            with open(self.filename, 'w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow(["type", "left_operand", "right_operand", "result"])  # 标题行
                
                for operation in self.operations:
                    if isinstance(operation, AdditionOperation):
                        writer.writerow(["addition", operation.left_operand, operation.right_operand, operation.calculate()])
                    elif isinstance(operation, SubtractionOperation):
                        writer.writerow(["subtraction", operation.left_operand, operation.right_operand, operation.calculate()])
        except Exception as e:
            print(f"保存算式基时出错: {e}")
    
    def create_default_base(self):
        """创建默认的算式基（50道题目）"""
        print("正在创建默认算式基...")
        self.generate_new_operations(50)
        self.save_operations()
        print("默认算式基创建完成")
    
    def generate_new_operations(self, count):
        """生成新的不重复运算并添加到算式基"""
        import random
        
        attempts = 0
        max_attempts = count * 10  # 防止无限循环
        
        while len(self.operations) < count and attempts < max_attempts:
            op_type = random.choice(['+', '-'])
            if op_type == '+':
                a = random.randint(0, 100)
                b = random.randint(0, 100 - a)
                operation = AdditionOperation(a, b)
            else:
                a = random.randint(0, 100)
                b = random.randint(0, a)
                operation = SubtractionOperation(a, b)
            
            # 检查是否重复
            if not self.is_duplicate(operation):
                self.operations.append(operation)
            
            attempts += 1
    
    def is_duplicate(self, operation):
        """检查运算是否重复"""
        operation_str = str(operation)
        return any(operation_str == str(op) for op in self.operations)
    
    def add_operation(self, operation):
        """添加运算到算式基（避免重复）"""
        if not self.is_duplicate(operation):
            self.operations.append(operation)
            self.save_operations()
            return True
        return False
    
    def get_operations(self):
        """获取所有运算"""
        return self.operations
    
    def get_random_operations(self, count):
        """随机获取指定数量的运算"""
        import random
        if count >= len(self.operations):
            return self.operations.copy()
        return random.sample(self.operations, count)
    
    def get_operations_paginated(self, page, per_page=10):
        """分页获取运算"""
        start = (page - 1) * per_page
        end = start + per_page
        total_pages = (len(self.operations) + per_page - 1) // per_page
        return self.operations[start:end], total_pages
