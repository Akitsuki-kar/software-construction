# 题目显示函数
def display_problems(problems, show_answers=False):
    """显示题目列表"""
    from utils.input_utils import get_valid_quescnt
    cnt = get_valid_quescnt()
    print("\n题目列表：")
    print("=" * 60)

    for i in range(0, len(problems), cnt):
        line = problems[i : i + cnt]
        if show_answers:
            # 显示带答案的题目
            line_text = "\t\t".join(line)
        else:
            # 只显示题目，不显示答案
            line_without_answers = [problem.split('=')[0] + '= ?' for problem in line]
            line_text = "\t\t".join(line_without_answers)
        print(line_text)

    print("=" * 60)