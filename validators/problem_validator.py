# 题目验证函数
def validate_single_problem(problem):
    """验证单个题目格式是否正确"""
    try:
        # 检查是否包含等号
        if " = " not in problem:
            return False, "非数学表达式：缺少等号"
            
        # 检查是否包含有效的运算符
        if " + " in problem:
            operator = " + "
            operation_type = "加法"
        elif " - " in problem:
            operator = " - "
            operation_type = "减法"
        else:
            return False, "非数学表达式：缺少有效的运算符（+或-）"
            
        # 分割等号两边的部分
        parts = problem.split(" = ")
        if len(parts) != 2:
            return False, "非数学表达式：等号数量不正确（必须只有一个等号）"

        left_part = parts[0].strip()
        right_part = parts[1].strip()
        
        # 检查右侧是否为数字
        try:
            right_answer = int(right_part)
        except ValueError:
            return False, "非数学表达式：等号右侧必须是数字"

        # 分割左侧的操作数
        operands = left_part.split(operator)
        if len(operands) != 2:
            return False, "非数学表达式：操作数数量不正确（必须是两个数字）"

        # 检查操作数是否为数字
        try:
            a = int(operands[0].strip())
            b = int(operands[1].strip())
        except ValueError:
            return False, "非数学表达式：操作数必须是数字"

        # 检查数学运算规律
        if operator == " + ":
            # 加法验证
            if a < 0 or a > 100:
                return False, "不符合数学运算规律：操作数超出范围（0-100）"
            if b < 0 or b > 100:
                return False, "不符合数学运算规律：操作数超出范围（0-100）"
            if a + b > 100:
                return False, "不符合数学运算规律：加法结果超出100"
            if a + b != right_answer:
                return False, f"不符合数学运算规律：加法结果错误（正确结果应为{a + b}）"
        else:  # 减法验证
            if a < 0 or a > 100:
                return False, "不符合数学运算规律：被减数超出范围（0-100）"
            if b < 0 or b > 100:
                return False, "不符合数学运算规律：减数超出范围（0-100）"
            if b > a:
                return False, "不符合数学运算规律：减数不能大于被减数"
            if a - b != right_answer:
                return False, f"不符合数学运算规律：减法结果错误（正确结果应为{a - b}）"

        return True, "通过"

    except Exception as e:
        return False, f"非数学表达式：无法解析的表达式格式"



def validate_problems(problems):
    """验证题目列表，返回有效题目和无效题目"""
    valid_problems = []
    invalid_problems = []

    for problem in problems:
        is_valid, message = validate_single_problem(problem)
        if is_valid:
            valid_problems.append(problem)
        else:
            invalid_problems.append((problem, message))

    return valid_problems, invalid_problems