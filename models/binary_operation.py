from abc import ABC, abstractmethod


class BinaryOperation(ABC):
    """二元运算抽象类"""
    
    def __init__(self, left_operand, right_operand):
        self.left_operand = left_operand
        self.right_operand = right_operand
    
    @abstractmethod
    def calculate(self):
        """执行计算的方法，需在子类中实现"""
        pass
    
    @abstractmethod
    def get_symbol(self):
        """获取运算符符号的方法，需在子类中实现"""
        pass
    
    def __str__(self):
        return f"{self.left_operand} {self.get_symbol()} {self.right_operand} = {self.calculate()}"


class AdditionOperation(BinaryOperation):
    """加法运算类"""
    
    def calculate(self):
        return self.left_operand + self.right_operand
    
    def get_symbol(self):
        return "+"


class SubtractionOperation(BinaryOperation):
    """减法运算类"""
    
    def calculate(self):
        return self.left_operand - self.right_operand
    
    def get_symbol(self):
        return "-"