# 题目验证函数
def validate_single_problem(problem):
    """验证单个题目格式是否正确"""
    try:
        if " + " in problem:
            # 加法题目验证
            parts = problem.split(" = ")
            if len(parts) != 2:
                return False, "格式错误：缺少等号或等号过多"

            left_part = parts[0]
            right_answer = parts[1]

            operands = left_part.split(" + ")
            if len(operands) != 2:
                return False, "格式错误：操作数数量不正确"

            a = int(operands[0])
            b = int(operands[1])

            # 检查加法操作数是否在合理范围内
            if a < 0 or a > 100:
                return False, f"操作数a超出范围：{a}"
            if b < 0 or b > 100:
                return False, f"操作数b超出范围：{b}"
            if a + b > 100:
                return False, f"和超出100：{a} + {b} = {a + b}"

            # 检查答案是否正确
            if right_answer and int(right_answer) != a + b:
                return False, f"答案错误：{a} + {b} = {a + b}，但题目答案为 {right_answer}"

        elif " - " in problem:
            # 减法题目验证
            parts = problem.split(" = ")
            if len(parts) != 2:
                return False, "格式错误：缺少等号或等号过多"

            left_part = parts[0]
            right_answer = parts[1]

            operands = left_part.split(" - ")
            if len(operands) != 2:
                return False, "格式错误：操作数数量不正确"

            a = int(operands[0])
            b = int(operands[1])

            # 检查减法操作数是否在合理范围内
            if a < 0 or a > 100:
                return False, f"被减数超出范围：{a}"
            if b < 0 or b > a:
                return False, f"减数超出范围：{b}（应小于等于{a}）"

            # 检查答案是否正确
            if right_answer and int(right_answer) != a - b:
                return False, f"答案错误：{a} - {b} = {a - b}，但题目答案为 {right_answer}"

        else:
            return False, "未知的运算符"

        return True, "通过"

    except Exception as e:
        return False, f"解析错误：{str(e)}"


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