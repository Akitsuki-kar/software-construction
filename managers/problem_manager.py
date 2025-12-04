import random


# 题目管理器类 - 用于管理题目生成和去重
class ProblemManager:
    def __init__(self):
        self.generated_problems = set()  # 使用集合存储已生成的题目，利用集合特性自动去重

    def is_duplicate(self, problem):
        """检查题目是否重复"""
        return problem in self.generated_problems

    def add_problem(self, problem):
        """添加题目到已生成集合"""
        self.generated_problems.add(problem)

    def clear_history(self):
        """清空历史记录，用于开始新的任务"""
        self.generated_problems.clear()

    def get_unique_problem_count(self):
        """获取当前唯一题目数量"""
        return len(self.generated_problems)