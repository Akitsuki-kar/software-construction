import random
import json
import os


# 题目管理器类 - 新增：用于管理题目生成和去重
class ProblemManager:
    def __init__(self):
        self.generated_problems = (
            set()
        )  # 使用集合存储已生成的题目，利用集合特性自动去重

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


# 创建全局题目管理器实例
problem_manager = ProblemManager()


# 生成不重复的加法题目
def generate_addition_problems(num_problems):
    """生成指定数量的不重复加法题目"""
    problems = []
    attempts = 0
    max_attempts = num_problems * 10  # 防止无限循环

    while len(problems) < num_problems and attempts < max_attempts:
        a = random.randint(0, 100)
        b = random.randint(0, 100 - a)
        ans = a + b
        problem = f"{a} + {b} = {ans}"

        # 检查是否重复
        if not problem_manager.is_duplicate(problem):
            problem_manager.add_problem(problem)
            problems.append(problem)

        attempts += 1

    # 如果无法生成足够的不重复题目，给出警告
    if len(problems) < num_problems:
        print(
            f"⚠️  警告: 只生成了 {len(problems)} 个不重复的加法题目，期望 {num_problems} 个"
        )

    return problems


# 生成不重复的减法题目
def generate_subtraction_problems(num_problems):
    """生成指定数量的不重复减法题目"""
    problems = []
    attempts = 0
    max_attempts = num_problems * 10  # 防止无限循环

    while len(problems) < num_problems and attempts < max_attempts:
        a = random.randint(0, 100)
        b = random.randint(0, a)
        ans = a - b
        problem = f"{a} - {b} = {ans}"

        # 检查是否重复
        if not problem_manager.is_duplicate(problem):
            problem_manager.add_problem(problem)
            problems.append(problem)

        attempts += 1

    # 如果无法生成足够的不重复题目，给出警告
    if len(problems) < num_problems:
        print(
            f"⚠️  警告: 只生成了 {len(problems)} 个不重复的减法题目，期望 {num_problems} 个"
        )

    return problems


# 生成不重复的混合题目
def generate_mixed_problems(num_problems=50):
    """生成不重复的混合加减法题目"""
    # 清空历史记录，确保每次生成都是独立的
    problem_manager.clear_history()

    problems = []
    half = num_problems // 2
    addition_count = half
    subtraction_count = num_problems - half

    # 生成加法题目
    addition_problems = generate_addition_problems(addition_count)
    problems.extend(addition_problems)

    # 生成减法题目
    subtraction_problems = generate_subtraction_problems(subtraction_count)
    problems.extend(subtraction_problems)

    # 如果总数不足，尝试用另一种题型补充
    if len(problems) < num_problems:
        remaining = num_problems - len(problems)
        print(f"🔄 尝试补充 {remaining} 个题目...")

        # 随机选择用加法还是减法补充
        if random.choice([True, False]):
            additional = generate_addition_problems(remaining)
        else:
            additional = generate_subtraction_problems(remaining)

        problems.extend(additional)

    random.shuffle(problems)

    # 最终检查
    final_count = len(problems)
    unique_count = problem_manager.get_unique_problem_count()

    if final_count != unique_count:
        print(f"⚠️  警告: 检测到 {final_count - unique_count} 个重复题目，已自动过滤")
        # 重新去重以确保完全唯一
        unique_problems = list(set(problems))
        problems = unique_problems[:num_problems]  # 确保不超过请求数量
        random.shuffle(problems)

    print(f"📊 成功生成 {len(problems)} 个不重复的题目")
    return problems


# 获取每行题目数
def get_valid_quescnt():
    try:
        print("你希望每行输出多少道题目？")
        cnt = int(input("请输入每行题目数（推荐5道，不能低于0道，高于100道）："))
        if cnt > 0 and cnt < 100:
            return cnt
        else:
            return 5

    except ValueError:
        print("输入无效，请输入一个有效的数字")


# 直接输出模式
def direct_output(problems, test_mode=False):
    """直接输出所有题目"""
    cnt = get_valid_quescnt()
    print("\n生成的题目如下：")
    print("=" * 60)

    # 记录输出内容用于测试模式校验
    output_lines = []

    for i in range(0, len(problems), cnt):
        line = problems[i : i + cnt]
        line_text = "\t\t".join(line)
        print(line_text)
        output_lines.append(line_text)

    print("=" * 60)

    # 测试模式下的校验
    if test_mode:
        validate_direct_output(problems, output_lines, cnt)


# 获取有效的尝试次数
def get_valid_attempts():
    """获取有效的尝试次数，确保不为零"""
    print("你希望每个题目有几次答题机会？")
    while True:
        try:
            attempts = int(input("请输入尝试次数（推荐3次）："))
            if attempts <= 0:
                print("尝试次数不能为零或负数")
            elif attempts > 10:
                print("尝试次数过多，建议不超过10次")
            else:
                return attempts
        except ValueError:
            print("输入无效，请输入一个有效的数字")


# 交互答题模式
def interactive_quiz(problems, error_problems, test_mode=False):
    """交互式答题模式"""
    error_times = get_valid_attempts()
    print("=" * 50)
    print(f"每个题目将有 {error_times} 次答题机会")
    print("开始答题吧！")
    print("=" * 50)

    # 测试模式：记录校验数据
    test_data = {
        "problems": problems.copy(),
        "user_answers": [],
        "correct_answers": [],
        "judgment_results": [],
    }

    while True:
        for i, problem in enumerate(problems, 1):
            problem_text = problem[0 : problem.find("=") + 1]
            correct_answer = int(problem[problem.find("=") + 2 : len(problem)])
            print(f"\n第 {i}/{len(problems)} 题：{problem_text}")

            answered_correctly = False
            user_final_answer = None

            for attempt in range(error_times):
                try:
                    user_answer = int(input("你的答案："))
                    user_final_answer = user_answer

                    if user_answer == correct_answer:
                        print("✅ 回答正确！")
                        answered_correctly = True
                        # 测试模式：记录数据
                        if test_mode:
                            test_data["user_answers"].append(user_answer)
                            test_data["correct_answers"].append(correct_answer)
                            test_data["judgment_results"].append(True)
                        break
                    else:
                        remaining_attempts = error_times - attempt - 1
                        if remaining_attempts > 0:
                            print(f"❌ 回答错误，你还有{remaining_attempts}次机会")
                        else:
                            print(f"❌ 回答错误，正确答案是：{correct_answer}")
                            # 测试模式：记录数据（最后一次错误回答）
                            if test_mode and user_final_answer is not None:
                                test_data["user_answers"].append(user_final_answer)
                                test_data["correct_answers"].append(correct_answer)
                                test_data["judgment_results"].append(False)
                except ValueError:
                    remaining_attempts = error_times - attempt - 1
                    user_final_answer = "非数字输入"
                    if remaining_attempts > 0:
                        print(f"⚠️  请输入数字！你还有{remaining_attempts}次机会")
                    else:
                        print(f"⚠️  请输入数字！正确答案是：{correct_answer}")
                        # 测试模式：记录数据（非数字输入）
                        if test_mode:
                            test_data["user_answers"].append(user_final_answer)
                            test_data["correct_answers"].append(correct_answer)
                            test_data["judgment_results"].append(False)

            # 只要做错一次就记录到错题集
            if not answered_correctly:
                if problem not in error_problems:
                    error_problems.append(problem)
                print("📝 此题已加入错题集")

            print("-" * 30)

        # 测试模式：进行校验
        if test_mode:
            validate_interactive_session(test_data)

        # 处理错题集
        if error_problems:
            print(f"\n📊 答题完成！你有 {len(error_problems)} 道错题需要复习")
            print("你希望重新挑战错题吗？")
            while True:
                option = input("请输入选择（yes/no）：").lower().strip()
                if option in ["yes", "y", "是"]:
                    problems = error_problems.copy()
                    error_problems.clear()
                    # 重置测试数据用于新一轮
                    if test_mode:
                        test_data = {
                            "problems": problems.copy(),
                            "user_answers": [],
                            "correct_answers": [],
                            "judgment_results": [],
                        }
                    print("\n🔄 开始重做错题...")
                    print("=" * 50)
                    break
                elif option in ["no", "n", "否"]:
                    print("\n📝 错题已保存，下次可以继续练习")
                    return
                else:
                    print("请输入 yes 或 no")
        else:
            print("\n🎉 恭喜你！所有题目都答对了！太棒了！")
            break


# 校验直接输出模式的输出格式
def validate_direct_output(problems, output_lines, expected_per_line):
    """校验直接输出模式的输出格式"""
    print("\n" + "=" * 60)
    print("🔍 测试模式 - 直接输出格式校验报告")
    print("=" * 60)

    # 校验1: 题目数学规律
    print("📋 题目数学规律校验:")
    problem_valid_count = 0
    for i, problem in enumerate(problems, 1):
        is_valid, message = validate_single_problem(problem)
        if is_valid:
            problem_valid_count += 1
            print(f"  ✅ 题目 {i}: 通过")
        else:
            print(f"  ❌ 题目 {i}: 失败 - {message}")

    print(f"\n📊 数学规律结果: {problem_valid_count}/{len(problems)} 个题目通过")

    # 校验2: 每行题目数量
    print(f"\n📋 每行题目数量校验 (期望: {expected_per_line} 题/行):")
    line_count_valid = True

    # 计算理论上的行数
    expected_line_count = (len(problems) + expected_per_line - 1) // expected_per_line

    if len(output_lines) != expected_line_count:
        print(
            f"  ❌ 行数不匹配: 实际 {len(output_lines)} 行, 期望 {expected_line_count} 行"
        )
        line_count_valid = False
    else:
        print(
            f"  ✅ 行数匹配: 实际 {len(output_lines)} 行, 期望 {expected_line_count} 行"
        )

    # 检查每行的题目数量
    for i, line in enumerate(output_lines, 1):
        # 通过制表符分割来估算题目数量（每个题目间有2个制表符）
        problems_in_line = line.count("\t\t") + 1

        # 最后一行可能少于期望数量
        if i == len(output_lines):  # 最后一行
            expected_in_last_line = len(problems) % expected_per_line
            if expected_in_last_line == 0:  # 正好整除时，最后一行是满的
                expected_in_last_line = expected_per_line

            if problems_in_line == expected_in_last_line:
                print(f"  ✅ 第 {i} 行: {problems_in_line} 题 (符合最后一行期望)")
            else:
                print(
                    f"  ❌ 第 {i} 行: {problems_in_line} 题 (期望 {expected_in_last_line} 题)"
                )
                line_count_valid = False
        else:  # 非最后一行
            if problems_in_line == expected_per_line:
                print(f"  ✅ 第 {i} 行: {problems_in_line} 题 (符合期望)")
            else:
                print(
                    f"  ❌ 第 {i} 行: {problems_in_line} 题 (期望 {expected_per_line} 题)"
                )
                line_count_valid = False

    # 校验3: 输出内容完整性
    print(f"\n📋 输出内容完整性校验:")
    output_problems_count = sum(line.count("\t\t") + 1 for line in output_lines)
    if output_problems_count == len(problems):
        print(f"  ✅ 输出题目数量匹配: {output_problems_count}/{len(problems)}")
    else:
        print(
            f"  ❌ 输出题目数量不匹配: 输出 {output_problems_count} 题, 原始 {len(problems)} 题"
        )
        line_count_valid = False

    # 校验4: 题目重复性检查 - 新增
    print(f"\n📋 题目重复性校验:")
    unique_problems = set(problems)
    duplicate_count = len(problems) - len(unique_problems)
    if duplicate_count == 0:
        print(f"  ✅ 所有题目都是唯一的")
    else:
        print(f"  ❌ 发现 {duplicate_count} 个重复题目")
        line_count_valid = False

    # 总结
    print(f"\n📊 格式校验总结:")
    if (
        problem_valid_count == len(problems)
        and line_count_valid
        and duplicate_count == 0
    ):
        print("🎉 所有校验均通过！")
    else:
        if problem_valid_count < len(problems):
            print(f"⚠️  有 {len(problems) - problem_valid_count} 个题目数学规律需要检查")
        if not line_count_valid:
            print("⚠️  输出格式需要调整")
        if duplicate_count > 0:
            print(f"⚠️  有 {duplicate_count} 个重复题目需要处理")

    print("=" * 60)


# 校验单个题目的数学规律
def validate_single_problem(problem):
    """校验单个题目是否符合数学规律"""
    try:
        if " + " in problem:
            # 加法题目校验
            parts = problem.split(" = ")
            if len(parts) != 2:
                return False, "格式错误：缺少等号或等号过多"

            left_part = parts[0]
            right_answer = int(parts[1])

            operands = left_part.split(" + ")
            if len(operands) != 2:
                return False, "格式错误：操作数数量不正确"

            a = int(operands[0])
            b = int(operands[1])

            # 检查加法结果是否正确
            if a + b != right_answer:
                return (
                    False,
                    f"计算结果错误：{a} + {b} = {a + b}，但题目显示为 {right_answer}",
                )

            # 检查加法操作数是否在合理范围内
            if a < 0 or a > 100:
                return False, f"操作数a超出范围：{a}"
            if b < 0 or b > 100:
                return False, f"操作数b超出范围：{b}"
            if a + b > 100:
                return False, f"和超出100：{a} + {b} = {a + b}"

        elif " - " in problem:
            # 减法题目校验
            parts = problem.split(" = ")
            if len(parts) != 2:
                return False, "格式错误：缺少等号或等号过多"

            left_part = parts[0]
            right_answer = int(parts[1])

            operands = left_part.split(" - ")
            if len(operands) != 2:
                return False, "格式错误：操作数数量不正确"

            a = int(operands[0])
            b = int(operands[1])

            # 检查减法结果是否正确
            if a - b != right_answer:
                return (
                    False,
                    f"计算结果错误：{a} - {b} = {a - b}，但题目显示为 {right_answer}",
                )

            # 检查减法操作数是否在合理范围内
            if a < 0 or a > 100:
                return False, f"被减数超出范围：{a}"
            if b < 0 or b > a:
                return False, f"减数超出范围：{b}（应小于等于{a}）"

        else:
            return False, "未知的运算符"

        return True, "通过"

    except Exception as e:
        return False, f"解析错误：你输入的似乎不是一个正常的算式！\n(错误提示){str(e)}"


# 校验交互会话的答案比对
def validate_interactive_session(test_data):
    """校验交互会话中的答案比对是否正确"""
    print("\n" + "=" * 60)
    print("🔍 测试模式 - 交互会话校验报告")
    print("=" * 60)

    problems = test_data["problems"]
    user_answers = test_data["user_answers"]
    correct_answers = test_data["correct_answers"]
    judgment_results = test_data["judgment_results"]

    print(f"📊 题目数量: {len(problems)}")
    print(f"📊 答案记录: {len(user_answers)} 个用户答案")

    # 校验题目本身的数学规律
    print("\n📋 题目数学规律校验:")
    problem_valid_count = 0
    for i, problem in enumerate(problems, 1):
        is_valid, message = validate_single_problem(problem)
        if is_valid:
            problem_valid_count += 1
            print(f"  ✅ 题目 {i}: 通过")
        else:
            print(f"  ❌ 题目 {i}: 失败 - {message}")

    # 校验答案比对逻辑
    print(f"\n📋 答案比对逻辑校验:")
    if len(user_answers) == len(correct_answers) == len(judgment_results):
        correct_judgment_count = 0

        for i in range(len(user_answers)):
            user_answer = user_answers[i]
            correct_answer = correct_answers[i]
            judgment = judgment_results[i]

            # 判断程序是否正确判断了用户答案
            if user_answer == correct_answer:
                should_be_correct = True
            else:
                should_be_correct = False

            if judgment == should_be_correct:
                correct_judgment_count += 1
                print(
                    f"  ✅ 题目 {i + 1}: 判断正确 (用户: {user_answer}, 正确答案: {correct_answer})"
                )
            else:
                print(
                    f"  ❌ 题目 {i + 1}: 判断错误 (用户: {user_answer}, 正确答案: {correct_answer}, 程序判断: {judgment})"
                )

        print(
            f"\n📊 比对结果: {correct_judgment_count}/{len(user_answers)} 个答案判断正确"
        )

    else:
        print("  ❌ 数据不匹配：用户答案、正确答案和判断结果数量不一致")

    # 校验题目重复性 - 新增
    print(f"\n📋 题目重复性校验:")
    unique_problems = set(problems)
    duplicate_count = len(problems) - len(unique_problems)
    if duplicate_count == 0:
        print(f"  ✅ 所有题目都是唯一的")
    else:
        print(f"  ❌ 发现 {duplicate_count} 个重复题目")

    print("=" * 60)


# 获取有效的题目数量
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


# 文件操作函数
def save_problems_to_file(problems, filename="test.json"):
    """将题目保存到JSON文件"""
    try:
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(problems, f, ensure_ascii=False, indent=2)
        print(f"✅ 题目已成功保存到 {filename}")
    except Exception as e:
        print(f"❌ 保存题目失败: {e}")


def load_problems_from_file(filename="test.json"):
    """从JSON文件加载题目"""
    try:
        if not os.path.exists(filename):
            print(f"⚠️  文件 {filename} 不存在")
            return None

        with open(filename, "r", encoding="utf-8") as f:
            problems = json.load(f)
        print(f"✅ 从 {filename} 成功加载 {len(problems)} 道题目")
        return problems
    except Exception as e:
        print(f"❌ 加载题目失败: {e}")
        return None


# 验证手动输入的题目
def validate_manual_problems(problems):
    """验证手动输入的题目，返回有效题目和无效题目"""
    valid_problems = []
    invalid_problems = []

    for problem in problems:
        is_valid, message = validate_single_problem(problem)
        if is_valid:
            valid_problems.append(problem)
        else:
            invalid_problems.append((problem, message))

    return valid_problems, invalid_problems


# 老师模式
def teacher_mode():
    """老师模式：出题功能"""
    print("\n" + "=" * 50)
    print("👨‍🏫 老师模式 - 题目管理")
    print("=" * 50)

    all_problems = []

    while True:
        print("\n请选择出题方式：")
        print("1. 手动输入题目")
        print("2. 自动生成题目")
        print("3. 完成出题并保存")

        try:
            choice = int(input("请输入选项代号（1-3）："))

            if choice == 1:
                # 手动输入题目
                print("\n📝 手动输入题目模式")
                print("请输入题目，格式如：12 + 34 = 46 或 56 - 23 = 33")
                print("输入 'done' 结束输入")

                manual_problems = []
                while True:
                    problem = input("请输入题目: ").strip()
                    if problem.lower() == "done":
                        break
                    if problem:
                        manual_problems.append(problem)

                # 验证手动输入的题目
                if manual_problems:
                    valid_problems, invalid_problems = validate_manual_problems(
                        manual_problems
                    )

                    # 显示验证结果
                    if valid_problems:
                        print(f"\n✅ 有效题目 ({len(valid_problems)} 道):")
                        for i, problem in enumerate(valid_problems, 1):
                            print(f"  {i}. {problem}")

                        # 添加到总题目列表
                        all_problems.extend(valid_problems)
                        # 去重
                        all_problems = list(set(all_problems))

                    if invalid_problems:
                        print(f"\n❌ 无效题目 ({len(invalid_problems)} 道):")
                        for i, (problem, reason) in enumerate(invalid_problems, 1):
                            print(f"  {i}. {problem} - 原因: {reason}")

                    print(f"\n📊 当前总题目数: {len(all_problems)}")

            elif choice == 2:
                # 自动生成题目
                print("\n🤖 自动生成题目模式")
                count = get_valid_problem_count()
                auto_problems = generate_mixed_problems(count)

                # 添加到总题目列表
                all_problems.extend(auto_problems)
                # 去重
                all_problems = list(set(all_problems))

                print(f"✅ 已生成 {len(auto_problems)} 道题目")
                print(f"📊 当前总题目数: {len(all_problems)}")

            elif choice == 3:
                # 完成出题并保存
                if not all_problems:
                    print("❌ 还没有添加任何题目，请先添加题目")
                    continue

                print(f"\n📊 最终题目集 ({len(all_problems)} 道):")
                for i, problem in enumerate(all_problems, 1):
                    print(f"  {i}. {problem}")

                print("\n是否保存题目到 test.json？")
                save_choice = input("请输入选择（yes/no）：").lower().strip()
                if save_choice in ["yes", "y", "是"]:
                    save_problems_to_file(all_problems)
                    print("✅ 题目保存完成，退出老师模式")
                    break
                else:
                    print("❌ 题目未保存，退出老师模式")
                    break
            else:
                print("❌ 无效选择，请输入1-3")

        except ValueError:
            print("❌ 输入无效，请输入数字1-3")
        except Exception as e:
            print(f"❌ 发生错误: {e}")


# 学生模式
def student_mode():
    """学生模式：答题功能"""
    print("\n" + "=" * 50)
    print("👨‍🎓 学生模式 - 答题练习")
    print("=" * 50)

    # 尝试从文件加载题目
    problems = load_problems_from_file()

    # 如果文件不存在或加载失败，自动生成题目
    if not problems:
        print("📝 自动生成题目...")
        count = get_valid_problem_count()
        problems = generate_mixed_problems(count)

    error_problems = []

    # 进入交互答题模式
    interactive_quiz(problems, error_problems)


# 获取运行模式选择
def get_run_mode():
    """获取运行模式选择"""
    print("欢迎使用随机算术生成器！")
    print("请选择运行模式：")
    print("1. 老师模式（出题）")
    print("2. 学生模式（答题）")
    print("3. 测试模式（增加输出校验）")

    while True:
        try:
            choice = int(input("请输入选项代号（1-3）："))
            if choice in [1, 2, 3]:
                return choice
            else:
                print("请输入1-3来选择运行模式")
        except ValueError:
            print("输入无效，请输入1-3来选择运行模式")


# 主程序
def main():
    """主控制流程"""
    try:
        # 获取运行模式
        mode = get_run_mode()
        print("=" * 50)

        if mode == 1:
            # 老师模式
            teacher_mode()
        elif mode == 2:
            # 学生模式
            student_mode()
        elif mode == 3:
            # 测试模式（兼容原有功能）
            print("🔍 测试模式")
            count = get_valid_problem_count()
            problems = generate_mixed_problems(count)

            print("\n请选择输出方式：")
            print("1. 直接输出所有题目")
            print("2. 交互式答题模式")

            choice = int(input("请输入选项代号（1或2）："))
            if choice == 1:
                direct_output(problems, test_mode=True)
            elif choice == 2:
                error_problems = []
                interactive_quiz(problems, error_problems, test_mode=True)

        print("\n程序已退出，感谢您的使用！")

    except Exception as e:
        print(f"\n❌ 程序发生错误：{e}")
        print("程序将按默认配置运行：学生模式")
        student_mode()


if __name__ == "__main__":
    main()
