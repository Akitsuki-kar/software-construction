import random

def generate_math_problems(num_problems=50):
    problems = []
    operators = ['+', '-']
    for _ in range(num_problems):
        op = random.choice(operators)

        if op == '+':
            a = random.randint(0, 100)
            b = random.randint(0, 100 - a)
            ans = a + b
        else:
            a = random.randint(0, 100)
            b = random.randint(0, a)
            ans = a - b
        problem = f"{a} {op} {b} = {ans}"
        problems.append(problem)
    return problems

error_problems = []
try:
    print("欢迎使用随机算术生成器\n请设置题目数")
    max_problems = int(input("请输入："))
    print("---------------------")
    problems = generate_math_problems(max_problems)
    print("请选择你期望的输出方式,以下是可供选择的选项以及对应代号，输入代号即可选择\n代号\t\t选项\n1\t\t直接输出\n2\t\t以题目的形式互动\n")
    choice = int(input("请输入选项代号："))
    print("---------------------")
    
    if choice == 1:
        for i in range(0, len(problems), 5):
            line = problems[i:i+5]  # 修复：改为每行5个题目
            print("\t\t".join(line))
    
    elif choice == 2:
        print("你希望单个题目能够有几次机会进行试错？")
        error_times = int(input("请输入（推荐3次）："))
        print("---------------------")
        
        while True:
            for problem in problems:
                problem_text = problem[0:problem.find('=')+1]
                correct_answer = int(problem[problem.find('=')+2:len(problem)])
                print(f"请回答：{problem_text}")
                
                answered_correctly = False
                for attempt in range(error_times):
                    try:
                        user_answer = int(input("你的答案："))
                        if user_answer == correct_answer:
                            print("回答正确！")
                            answered_correctly = True
                            break
                        else:
                            remaining_attempts = error_times - attempt - 1
                            if remaining_attempts > 0:
                                print(f"回答错误，你还有{remaining_attempts}次机会")
                            else:
                                print(f"回答错误，正确答案是：{correct_answer}")
                    except ValueError:
                        remaining_attempts = error_times - attempt - 1
                        if remaining_attempts > 0:
                            print(f"非法输入，你还有{remaining_attempts}次机会")
                        else:
                            print(f"非法输入，正确答案是：{correct_answer}")
                
                # 只有在回答错误时才添加到错题本
                if not answered_correctly:
                    error_problems.append(problem)
                
                print("---------------------")
            
            if error_problems:
                print(f"你有 {len(error_problems)} 道错题")
                print("你希望重新挑战错题吗？")
                option = input("你的选择（yes/no）：").lower()
                if option == "yes":
                    problems = error_problems.copy()
                    error_problems.clear()
                    print("开始重做错题...")
                    print("---------------------")
                    continue
                else:
                    break
            else:
                print("恭喜你！所有题目都答对了！")
                break
    
    else:
        print("非法输入")

except ValueError:
    print("产生了非法输入，程序将按默认配置进行\n题目数:50\n输出方法:直接输出")
    problems = generate_math_problems(50)
    for i in range(0, len(problems), 5):
        line = problems[i:i+5]  # 修复：改为每行5个题目
        print("\t\t".join(line))
except Exception as e:
    print(f"程序发生错误：{e}")