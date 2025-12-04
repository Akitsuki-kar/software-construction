# 输入验证函数
def get_valid_problem_count():
    """获取有效的题目数量"""
    print("请设置题目数量（1-100）")
    while True:
        try:
            count = int(input("请输入题目数量："))

            if count <= 0:
                print("题目数量必须大于0")
            elif count > 100:
                print("题目数量较多，建议不超过100")
            else:
                return count
        except ValueError:
            print("输入无效，请输入一个有效的数字")


def get_valid_quescnt():
    """获取有效的每行题目数"""
    try:
        print("你希望每行输出多少道题目？")
        cnt = int(input("请输入每行题目数（推荐5道，不能低于0道，高于100道）："))
        if cnt > 0 and cnt < 100:
            return cnt
        else:
            return 5

    except ValueError:
        print("输入无效，请输入一个有效的数字")
        return 5


def get_student_id():
    """获取学生ID"""
    student_id = input("请输入你的学号（直接回车使用默认学号）：").strip()
    if not student_id:
        return "default_student"
    return student_id


def get_deadline_input():
    """获取截止时间输入"""
    while True:
        deadline = input("请输入截止时间 (格式: YYYY-MM-DD HH:MM:SS，直接回车跳过): ").strip()
        if not deadline:
            return None
        
        try:
            # 验证日期格式
            from datetime import datetime
            datetime.strptime(deadline, '%Y-%m-%d %H:%M:%S')
            return deadline
        except ValueError:
            print("❌ 日期格式错误，请使用 YYYY-MM-DD HH:MM:SS 格式")