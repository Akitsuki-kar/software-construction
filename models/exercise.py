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