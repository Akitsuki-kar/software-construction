import random
from models.exercise import ArithmeticExercise


# 题目生成函数
def generate_addition_problems(num_problems):
    """生成指定数量的不重复加法题目"""
    exercise = ArithmeticExercise()
    
    attempts = 0
    max_attempts = num_problems * 10  # 防止无限循环
    
    while exercise.get_problems_count() < num_problems and attempts < max_attempts:
        a = random.randint(0, 100)
        b = random.randint(0, 100 - a)
        
        # 检查是否重复（此处简化处理）
        problem_str = f"{a} + {b} = {a + b}"
        if problem_str not in [str(p) for p in exercise.problems]:
            from models.binary_operation import AdditionOperation
            operation = AdditionOperation(a, b)
            exercise.add_problem(operation)
        
        attempts += 1
    
    # 如果无法生成足够的不重复题目，给出警告
    if exercise.get_problems_count() < num_problems:
        print(f"⚠️  警告: 只生成了 {exercise.get_problems_count()} 个不重复的加法题目，期望 {num_problems} 个")
    
    return exercise.to_string_list()


def generate_subtraction_problems(num_problems):
    """生成指定数量的不重复减法题目"""
    exercise = ArithmeticExercise()
    
    attempts = 0
    max_attempts = num_problems * 10  # 防止无限循环
    
    while exercise.get_problems_count() < num_problems and attempts < max_attempts:
        a = random.randint(0, 100)
        b = random.randint(0, a)
        
        # 检查是否重复（此处简化处理）
        problem_str = f"{a} - {b} = {a - b}"
        if problem_str not in [str(p) for p in exercise.problems]:
            from models.binary_operation import SubtractionOperation
            operation = SubtractionOperation(a, b)
            exercise.add_problem(operation)
        
        attempts += 1
    
    # 如果无法生成足够的不重复题目，给出警告
    if exercise.get_problems_count() < num_problems:
        print(f"⚠️  警告: 只生成了 {exercise.get_problems_count()} 个不重复的减法题目，期望 {num_problems} 个")
    
    return exercise.to_string_list()


def generate_mixed_problems(num_problems=50):
    """生成不重复的混合加减法题目"""
    exercise = ArithmeticExercise()
    exercise.generate_mixed_problems(num_problems)
    return exercise.to_string_list()
