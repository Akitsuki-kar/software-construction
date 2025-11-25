import random
import json
import os
from datetime import datetime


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


# 作业管理器类 - 新增：用于管理作业和成绩
class HomeworkManager:
    def __init__(self):
        self.homework_file = "homework.json"
        self.answers_file = "answers.json"
        self.grades_file = "grades.json"

    def save_homework(self, problems, homework_id=None, deadline=None):
        """保存作业题目"""
        if homework_id is None:
            homework_id = f"HW_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        homework = {
            "id": homework_id,
            "problems": problems,
            "created_at": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            "deadline": deadline
        }
        
        # 读取现有作业
        all_homework = self.load_all_homework()
        all_homework[homework_id] = homework
        
        # 保存到文件
        try:
            with open(self.homework_file, 'w', encoding='utf-8') as f:
                json.dump(all_homework, f, ensure_ascii=False, indent=2)
            print(f"✅ 作业已保存，作业ID: {homework_id}")
            return homework_id
        except Exception as e:
            print(f"❌ 保存作业失败: {e}")
            return None

    def load_homework(self, homework_id):
        """加载特定作业"""
        all_homework = self.load_all_homework()
        return all_homework.get(homework_id)

    def load_all_homework(self):
        """加载所有作业"""
        try:
            if os.path.exists(self.homework_file):
                with open(self.homework_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            return {}
        except Exception:
            return {}

    def get_available_homework_list(self):
        """获取可用的作业列表"""
        all_homework = self.load_all_homework()
        homework_list = []
        
        for homework_id, homework_data in all_homework.items():
            homework_list.append({
                'id': homework_id,
                'created_at': homework_data.get('created_at', '未知时间'),
                'deadline': homework_data.get('deadline', '未设置'),
                'problem_count': len(homework_data.get('problems', [])),
                'problems': homework_data.get('problems', [])
            })
        
        return homework_list

    def update_homework_deadline(self, homework_id, deadline):
        """更新作业截止时间"""
        all_homework = self.load_all_homework()
        if homework_id in all_homework:
            all_homework[homework_id]['deadline'] = deadline
            try:
                with open(self.homework_file, 'w', encoding='utf-8') as f:
                    json.dump(all_homework, f, ensure_ascii=False, indent=2)
                print(f"✅ 作业 {homework_id} 的截止时间已更新为: {deadline}")
                return True
            except Exception as e:
                print(f"❌ 更新截止时间失败: {e}")
                return False
        else:
            print(f"❌ 找不到作业: {homework_id}")
            return False

    def update_homework_problems(self, homework_id, problems):
        """更新作业题目"""
        all_homework = self.load_all_homework()
        if homework_id in all_homework:
            # 验证新题目
            valid_problems, invalid_problems = validate_problems(problems)
            if invalid_problems:
                print(f"❌ 有 {len(invalid_problems)} 个无效题目，请修改后重试")
                for problem, reason in invalid_problems:
                    print(f"  - {problem}: {reason}")
                return False
            
            all_homework[homework_id]['problems'] = valid_problems
            all_homework[homework_id]['updated_at'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            try:
                with open(self.homework_file, 'w', encoding='utf-8') as f:
                    json.dump(all_homework, f, ensure_ascii=False, indent=2)
                print(f"✅ 作业 {homework_id} 的题目已更新，共 {len(valid_problems)} 道题")
                return True
            except Exception as e:
                print(f"❌ 更新题目失败: {e}")
                return False
        else:
            print(f"❌ 找不到作业: {homework_id}")
            return False

    def delete_homework(self, homework_id):
        """删除作业"""
        all_homework = self.load_all_homework()
        if homework_id in all_homework:
            # 确认删除
            confirm = input(f"确定要删除作业 {homework_id} 吗？这将同时删除相关答案和成绩！(yes/no): ").lower().strip()
            if confirm in ['yes', 'y', '是']:
                del all_homework[homework_id]
                try:
                    with open(self.homework_file, 'w', encoding='utf-8') as f:
                        json.dump(all_homework, f, ensure_ascii=False, indent=2)
                    
                    # 同时删除相关答案和成绩
                    self.delete_related_answers_and_grades(homework_id)
                    
                    print(f"✅ 作业 {homework_id} 及相关数据已删除")
                    return True
                except Exception as e:
                    print(f"❌ 删除作业失败: {e}")
                    return False
            else:
                print("❌ 已取消删除")
                return False
        else:
            print(f"❌ 找不到作业: {homework_id}")
            return False

    def delete_related_answers_and_grades(self, homework_id):
        """删除相关答案和成绩"""
        # 删除相关答案
        all_answers = self.load_all_answers()
        answers_to_delete = [key for key in all_answers.keys() if key.startswith(homework_id)]
        for key in answers_to_delete:
            del all_answers[key]
        
        if answers_to_delete:
            try:
                with open(self.answers_file, 'w', encoding='utf-8') as f:
                    json.dump(all_answers, f, ensure_ascii=False, indent=2)
            except Exception as e:
                print(f"⚠️  删除相关答案失败: {e}")
        
        # 删除相关成绩
        all_grades = self.load_all_grades()
        grades_to_delete = [key for key in all_grades.keys() if key.startswith(homework_id)]
        for key in grades_to_delete:
            del all_grades[key]
        
        if grades_to_delete:
            try:
                with open(self.grades_file, 'w', encoding='utf-8') as f:
                    json.dump(all_grades, f, ensure_ascii=False, indent=2)
            except Exception as e:
                print(f"⚠️  删除相关成绩失败: {e}")

    def save_answers(self, homework_id, answers, student_id="default_student"):
        """保存学生答案"""
        # 检查作业是否存在
        homework = self.load_homework(homework_id)
        if not homework:
            print(f"❌ 作业 {homework_id} 不存在")
            return False
            
        # 检查是否超过截止时间
        deadline = homework.get('deadline')
        if deadline:
            try:
                deadline_dt = datetime.strptime(deadline, '%Y-%m-%d %H:%M:%S')
                current_dt = datetime.now()
                if current_dt > deadline_dt:
                    print(f"❌ 已超过提交截止时间 {deadline}，无法提交")
                    return False
            except ValueError:
                pass  # 如果日期格式错误，忽略截止时间检查
        
        answer_record = {
            "homework_id": homework_id,
            "student_id": student_id,
            "answers": answers,
            "submitted_at": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            "graded": False
        }
        
        # 读取现有答案
        all_answers = self.load_all_answers()
        answer_key = f"{homework_id}_{student_id}"
        all_answers[answer_key] = answer_record
        
        # 保存到文件
        try:
            with open(self.answers_file, 'w', encoding='utf-8') as f:
                json.dump(all_answers, f, ensure_ascii=False, indent=2)
            print("✅ 答案已提交，等待老师批改")
            return True
        except Exception as e:
            print(f"❌ 保存答案失败: {e}")
            return False

    def load_all_answers(self):
        """加载所有答案"""
        try:
            if os.path.exists(self.answers_file):
                with open(self.answers_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            return {}
        except Exception:
            return {}

    def load_ungraded_answers(self):
        """加载未批改的答案"""
        all_answers = self.load_all_answers()
        ungraded = {}
        for key, answer in all_answers.items():
            if not answer.get("graded", False):
                ungraded[key] = answer
        return ungraded

    def get_ungraded_answers_list(self):
        """获取未批改答案的详细列表"""
        ungraded_answers = self.load_ungraded_answers()
        answer_list = []
        
        for answer_key, answer_data in ungraded_answers.items():
            homework_id = answer_data['homework_id']
            homework = self.load_homework(homework_id)
            
            answer_list.append({
                'answer_key': answer_key,
                'homework_id': homework_id,
                'student_id': answer_data['student_id'],
                'submitted_at': answer_data['submitted_at'],
                'problem_count': len(homework['problems']) if homework else 0,
                'homework_title': homework_id,
                'answers': answer_data['answers']
            })
        
        return answer_list

    def save_grade(self, homework_id, student_id, grade_data):
        """保存成绩"""
        grade_record = {
            "homework_id": homework_id,
            "student_id": student_id,
            "grade_data": grade_data,
            "graded_at": datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        
        # 读取现有成绩
        all_grades = self.load_all_grades()
        grade_key = f"{homework_id}_{student_id}"
        all_grades[grade_key] = grade_record
        
        # 保存到文件
        try:
            with open(self.grades_file, 'w', encoding='utf-8') as f:
                json.dump(all_grades, f, ensure_ascii=False, indent=2)
            
            # 标记答案为已批改
            self.mark_answers_as_graded(homework_id, student_id)
            
            print(f"✅ 成绩已保存，得分: {grade_data['score']}/{grade_data['total']}")
            return True
        except Exception as e:
            print(f"❌ 保存成绩失败: {e}")
            return False

    def mark_answers_as_graded(self, homework_id, student_id):
        """标记答案为已批改"""
        all_answers = self.load_all_answers()
        answer_key = f"{homework_id}_{student_id}"
        if answer_key in all_answers:
            all_answers[answer_key]["graded"] = True
            with open(self.answers_file, 'w', encoding='utf-8') as f:
                json.dump(all_answers, f, ensure_ascii=False, indent=2)

    def load_all_grades(self):
        """加载所有成绩"""
        try:
            if os.path.exists(self.grades_file):
                with open(self.grades_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            return {}
        except Exception:
            return {}

    def load_student_grades(self, student_id="default_student"):
        """加载学生成绩"""
        all_grades = self.load_all_grades()
        student_grades = {}
        for key, grade in all_grades.items():
            if grade["student_id"] == student_id:
                student_grades[grade["homework_id"]] = grade
        return student_grades

    def delete_grade(self, homework_id, student_id):
        """删除成绩记录"""
        all_grades = self.load_all_grades()
        grade_key = f"{homework_id}_{student_id}"
        
        if grade_key in all_grades:
            # 确认删除
            confirm = input(f"确定要删除 {student_id} 的作业 {homework_id} 的成绩吗？(yes/no): ").lower().strip()
            if confirm in ['yes', 'y', '是']:
                del all_grades[grade_key]
                try:
                    with open(self.grades_file, 'w', encoding='utf-8') as f:
                        json.dump(all_grades, f, ensure_ascii=False, indent=2)
                    
                    # 将答案标记为未批改
                    self.mark_answers_as_ungraded(homework_id, student_id)
                    
                    print(f"✅ 成绩记录已删除")
                    return True
                except Exception as e:
                    print(f"❌ 删除成绩失败: {e}")
                    return False
            else:
                print("❌ 已取消删除")
                return False
        else:
            print(f"❌ 找不到对应的成绩记录")
            return False

    def mark_answers_as_ungraded(self, homework_id, student_id):
        """标记答案为未批改"""
        all_answers = self.load_all_answers()
        answer_key = f"{homework_id}_{student_id}"
        if answer_key in all_answers:
            all_answers[answer_key]["graded"] = False
            with open(self.answers_file, 'w', encoding='utf-8') as f:
                json.dump(all_answers, f, ensure_ascii=False, indent=2)

    def get_all_grades_list(self):
        """获取所有成绩列表"""
        all_grades = self.load_all_grades()
        grades_list = []
        
        for grade_key, grade_data in all_grades.items():
            grades_list.append({
                'grade_key': grade_key,
                'homework_id': grade_data['homework_id'],
                'student_id': grade_data['student_id'],
                'score': grade_data['grade_data']['score'],
                'total': grade_data['grade_data']['total'],
                'graded_at': grade_data['graded_at'],
                'grading_method': grade_data['grade_data'].get('grading_method', 'unknown')
            })
        
        return grades_list


# 创建全局管理器实例
problem_manager = ProblemManager()
homework_manager = HomeworkManager()


# 题目生成函数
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
        print(f"⚠️  警告: 只生成了 {len(problems)} 个不重复的加法题目，期望 {num_problems} 个")

    return problems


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
        print(f"⚠️  警告: 只生成了 {len(problems)} 个不重复的减法题目，期望 {num_problems} 个")

    return problems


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
            datetime.strptime(deadline, '%Y-%m-%d %H:%M:%S')
            return deadline
        except ValueError:
            print("❌ 日期格式错误，请使用 YYYY-MM-DD HH:MM:SS 格式")


# 题目显示函数
def display_problems(problems, show_answers=False):
    """显示题目列表"""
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


# 自动批改函数
def auto_grade_answers(homework_problems, student_answers):
    """自动批改学生答案"""
    correct_count = 0
    total_count = len(homework_problems)
    grade_details = {}
    
    for i, problem in enumerate(homework_problems):
        # 提取正确答案
        correct_answer = int(problem.split('=')[1].strip())
        
        # 获取学生答案
        student_answer_str = student_answers.get(str(i), "未作答")
        
        # 判断是否正确
        try:
            student_answer = int(student_answer_str)
            is_correct = (student_answer == correct_answer)
            if is_correct:
                correct_count += 1
        except (ValueError, TypeError):
            is_correct = False
        
        grade_details[str(i)] = {
            'problem': problem,
            'student_answer': student_answer_str,
            'correct_answer': correct_answer,
            'is_correct': is_correct
        }
    
    score = correct_count
    total = total_count
    
    grade_data = {
        "score": score,
        "total": total,
        "correct_count": correct_count,
        "percentage": (score / total) * 100 if total > 0 else 0,
        "details": grade_details,
        "grading_method": "auto"
    }
    
    return grade_data


# 老师模式功能 - 作业管理
def teacher_manage_homework():
    """老师管理已布置的作业"""
    print("\n" + "=" * 50)
    print("👨‍🏫 作业管理")
    print("=" * 50)
    
    homework_list = homework_manager.get_available_homework_list()
    
    if not homework_list:
        print("❌ 目前没有已布置的作业")
        return
    
    print(f"\n已布置的作业 ({len(homework_list)} 份):")
    print("-" * 60)
    
    for i, homework in enumerate(homework_list, 1):
        deadline_info = f"截止: {homework['deadline']}" if homework['deadline'] else "无截止时间"
        print(f"{i}. {homework['id']} - {homework['problem_count']}题 - {deadline_info}")
    
    while True:
        try:
            choice = int(input(f"\n请选择要管理的作业 (1-{len(homework_list)})，输入0返回: "))
            if choice == 0:
                return
            elif 1 <= choice <= len(homework_list):
                selected_homework = homework_list[choice - 1]
                teacher_manage_single_homework(selected_homework)
                break
            else:
                print("❌ 无效选择，请重新输入")
        except ValueError:
            print("❌ 输入无效，请输入数字")


def teacher_manage_single_homework(homework):
    """管理单个作业"""
    homework_id = homework['id']
    
    while True:
        print(f"\n📋 作业管理: {homework_id}")
        print("-" * 40)
        print("1. 设置/修改截止时间")
        print("2. 修改题目内容")
        print("3. 删除作业")
        print("4. 返回上一级")
        
        try:
            choice = int(input("请选择操作（1-4）: "))
            
            if choice == 1:
                # 设置/修改截止时间
                new_deadline = get_deadline_input()
                if new_deadline is not None:
                    homework_manager.update_homework_deadline(homework_id, new_deadline)
            
            elif choice == 2:
                # 修改题目内容
                print(f"\n当前题目 ({len(homework['problems'])} 道):")
                display_problems(homework['problems'], show_answers=True)
                
                print("\n请选择修改方式:")
                print("1. 手动输入新题目")
                print("2. 自动生成新题目")
                
                try:
                    modify_choice = int(input("请选择（1-2）: "))
                    if modify_choice == 1:
                        # 手动输入新题目
                        print("\n📝 请输入新题目，格式如：12 + 34 = 46 或 56 - 23 = 33")
                        print("输入 'done' 结束输入")
                        
                        new_problems = []
                        while True:
                            problem = input("请输入题目: ").strip()
                            if problem.lower() == 'done':
                                break
                            if problem:
                                new_problems.append(problem)
                        
                        if new_problems:
                            homework_manager.update_homework_problems(homework_id, new_problems)
                    
                    elif modify_choice == 2:
                        # 自动生成新题目
                        count = get_valid_problem_count()
                        new_problems = generate_mixed_problems(count)
                        homework_manager.update_homework_problems(homework_id, new_problems)
                    
                    else:
                        print("❌ 无效选择")
                
                except ValueError:
                    print("❌ 输入无效")
            
            elif choice == 3:
                # 删除作业
                homework_manager.delete_homework(homework_id)
                break
            
            elif choice == 4:
                break
            
            else:
                print("❌ 无效选择，请输入1-4")
                
        except ValueError:
            print("❌ 输入无效，请输入数字1-4")
        except Exception as e:
            print(f"❌ 发生错误: {e}")


def teacher_manage_grades():
    """老师管理成绩"""
    print("\n" + "=" * 50)
    print("👨‍🏫 成绩管理")
    print("=" * 50)
    
    grades_list = homework_manager.get_all_grades_list()
    
    if not grades_list:
        print("暂无成绩记录")
        return
    
    print(f"\n所有成绩记录 ({len(grades_list)} 条):")
    print("-" * 60)
    
    for i, grade in enumerate(grades_list, 1):
        method_text = "手动" if grade['grading_method'] == "manual" else "自动"
        print(f"{i}. {grade['homework_id']} - {grade['student_id']} - {grade['score']}/{grade['total']} - {method_text}批改")
    
    while True:
        try:
            choice = int(input(f"\n请选择要管理的成绩记录 (1-{len(grades_list)})，输入0返回: "))
            if choice == 0:
                return
            elif 1 <= choice <= len(grades_list):
                selected_grade = grades_list[choice - 1]
                teacher_manage_single_grade(selected_grade)
                break
            else:
                print("❌ 无效选择，请重新输入")
        except ValueError:
            print("❌ 输入无效，请输入数字")


def teacher_manage_single_grade(grade):
    """管理单个成绩记录"""
    homework_id = grade['homework_id']
    student_id = grade['student_id']
    
    while True:
        print(f"\n📊 成绩管理: {homework_id} - {student_id}")
        print(f"当前成绩: {grade['score']}/{grade['total']}")
        print("-" * 40)
        print("1. 重新批改作业")
        print("2. 删除成绩记录")
        print("3. 返回上一级")
        
        try:
            choice = int(input("请选择操作（1-3）: "))
            
            if choice == 1:
                # 重新批改作业
                print("\n重新批改作业")
                print("1. 手动批改")
                print("2. 自动批改")
                
                try:
                    regrade_choice = int(input("请选择批改方式（1-2）: "))
                    
                    # 加载答案数据
                    all_answers = homework_manager.load_all_answers()
                    answer_key = f"{homework_id}_{student_id}"
                    answer_data = all_answers.get(answer_key)
                    
                    if not answer_data:
                        print("❌ 找不到对应的答案记录")
                        continue
                    
                    if regrade_choice == 1:
                        teacher_manual_grade(answer_data)
                    elif regrade_choice == 2:
                        teacher_auto_grade(answer_data)
                    else:
                        print("❌ 无效选择")
                
                except ValueError:
                    print("❌ 输入无效")
            
            elif choice == 2:
                # 删除成绩记录
                homework_manager.delete_grade(homework_id, student_id)
                break
            
            elif choice == 3:
                break
            
            else:
                print("❌ 无效选择，请输入1-3")
                
        except ValueError:
            print("❌ 输入无效，请输入数字1-3")
        except Exception as e:
            print(f"❌ 发生错误: {e}")


# 老师模式功能 - 原有功能
def teacher_create_homework():
    """老师创建作业"""
    print("\n" + "=" * 50)
    print("👨‍🏫 创建新作业")
    print("=" * 50)

    all_problems = []
    deadline = get_deadline_input()

    while True:
        print("\n请选择出题方式：")
        print("1. 手动输入题目")
        print("2. 自动生成题目")
        print("3. 完成出题")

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
                    if problem.lower() == 'done':
                        break
                    if problem:
                        manual_problems.append(problem)

                # 验证手动输入的题目
                if manual_problems:
                    valid_problems, invalid_problems = validate_problems(manual_problems)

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
                # 完成出题
                if not all_problems:
                    print("❌ 还没有添加任何题目，请先添加题目")
                    continue

                print(f"\n📊 最终作业题目 ({len(all_problems)} 道):")
                display_problems(all_problems, show_answers=True)

                # 保存作业
                homework_id = homework_manager.save_homework(all_problems, deadline=deadline)
                if homework_id:
                    print(f"\n📝 作业创建成功！")
                    print(f"📋 作业ID: {homework_id}")
                    if deadline:
                        print(f"⏰ 截止时间: {deadline}")
                    print("请将作业ID告知学生")
                break
            else:
                print("❌ 无效选择，请输入1-3")

        except ValueError:
            print("❌ 输入无效，请输入数字1-3")
        except Exception as e:
            print(f"❌ 发生错误: {e}")


def teacher_select_ungraded_answer():
    """老师选择要批改的未批改答案"""
    ungraded_list = homework_manager.get_ungraded_answers_list()
    
    if not ungraded_list:
        print("✅ 目前没有需要批改的作业")
        return None
    
    print(f"\n发现有 {len(ungraded_list)} 份未批改的作业：")
    print("-" * 60)
    
    for i, answer_data in enumerate(ungraded_list, 1):
        print(f"{i}. 作业: {answer_data['homework_id']}")
        print(f"   学生: {answer_data['student_id']}")
        print(f"   题目数: {answer_data['problem_count']}")
        print(f"   提交时间: {answer_data['submitted_at']}")
        print()
    
    while True:
        try:
            choice = int(input(f"请选择要批改的作业 (1-{len(ungraded_list)})，输入0返回: "))
            if choice == 0:
                return None
            elif 1 <= choice <= len(ungraded_list):
                return ungraded_list[choice - 1]
            else:
                print("❌ 无效选择，请重新输入")
        except ValueError:
            print("❌ 输入无效，请输入数字")


def teacher_manual_grade(answer_data):
    """老师手动批改作业"""
    homework_id = answer_data['homework_id']
    student_id = answer_data['student_id']
    homework = homework_manager.load_homework(homework_id)
    
    if not homework:
        print(f"❌ 找不到对应的作业: {homework_id}")
        return
    
    print(f"\n📝 手动批改作业: {homework_id}")
    print(f"👨‍🎓 学生: {student_id}")
    print(f"📊 题目数量: {len(homework['problems'])}")
    
    correct_count = 0
    total_count = len(homework['problems'])
    grade_details = {}
    
    print("\n开始批改（输入 'c' 表示正确，其他输入表示错误）:")
    print("-" * 50)
    
    for i, problem in enumerate(homework['problems']):
        # 提取正确答案
        correct_answer = int(problem.split('=')[1].strip())
        
        # 获取学生答案
        student_answer = answer_data['answers'].get(str(i), "未作答")
        
        print(f"\n{i+1}. 题目: {problem.split('=')[0]}= ?")
        print(f"   学生答案: {student_answer}")
        print(f"   正确答案: {correct_answer}")
        
        # 老师判断
        while True:
            judgment = input("   批改结果 (c=正确, 其他=错误): ").strip().lower()
            if judgment == 'c':
                is_correct = True
                correct_count += 1
                print("   ✅ 标记为正确")
                break
            else:
                is_correct = False
                print("   ❌ 标记为错误")
                break
        
        grade_details[str(i)] = {
            'problem': problem,
            'student_answer': student_answer,
            'correct_answer': correct_answer,
            'is_correct': is_correct,
            'teacher_judgment': True
        }
    
    # 计算得分
    score = correct_count
    
    grade_data = {
        "score": score,
        "total": total_count,
        "correct_count": correct_count,
        "percentage": (score / total_count) * 100,
        "details": grade_details,
        "grading_method": "manual"
    }
    
    # 显示批改结果
    print(f"\n📊 批改完成！")
    print(f"得分: {score}/{total_count} ({grade_data['percentage']:.1f}%)")
    
    # 保存成绩
    homework_manager.save_grade(homework_id, student_id, grade_data)


def teacher_auto_grade(answer_data):
    """老师自动批改作业"""
    homework_id = answer_data['homework_id']
    student_id = answer_data['student_id']
    homework = homework_manager.load_homework(homework_id)
    
    if not homework:
        print(f"❌ 找不到对应的作业: {homework_id}")
        return
    
    print(f"\n🤖 自动批改作业: {homework_id}")
    print(f"👨‍🎓 学生: {student_id}")
    
    # 自动批改
    grade_data = auto_grade_answers(homework['problems'], answer_data['answers'])
    
    # 显示批改详情
    print("\n📋 批改详情:")
    print("-" * 50)
    
    for i in range(len(homework['problems'])):
        detail = grade_data['details'][str(i)]
        status = "✅ 正确" if detail['is_correct'] else "❌ 错误"
        print(f"{i+1}. {detail['problem']} | 学生答案: {detail['student_answer']} | {status}")
    
    print(f"\n📊 自动批改完成！")
    print(f"得分: {grade_data['score']}/{grade_data['total']} ({grade_data['percentage']:.1f}%)")
    
    # 保存成绩
    homework_manager.save_grade(homework_id, student_id, grade_data)


def teacher_grade_homework():
    """老师批改作业"""
    print("\n" + "=" * 50)
    print("👨‍🏫 批改作业")
    print("=" * 50)

    # 选择要批改的作业
    answer_data = teacher_select_ungraded_answer()
    if not answer_data:
        return
    
    # 选择批改方式
    print("\n请选择批改方式：")
    print("1. 手动批改")
    print("2. 自动批改")
    
    while True:
        try:
            choice = int(input("请输入选项代号（1-2）："))
            if choice == 1:
                teacher_manual_grade(answer_data)
                break
            elif choice == 2:
                teacher_auto_grade(answer_data)
                break
            else:
                print("❌ 无效选择，请输入1-2")
        except ValueError:
            print("❌ 输入无效，请输入数字1-2")


def teacher_view_grades():
    """老师查看成绩"""
    print("\n" + "=" * 50)
    print("👨‍🏫 查看成绩")
    print("=" * 50)
    
    all_grades = homework_manager.load_all_grades()
    
    if not all_grades:
        print("暂无成绩记录")
        return
        
    # 按作业分组
    homework_grades = {}
    for grade_key, grade_data in all_grades.items():
        homework_id = grade_data['homework_id']
        if homework_id not in homework_grades:
            homework_grades[homework_id] = []
        homework_grades[homework_id].append(grade_data)
    
    for homework_id, grades in homework_grades.items():
        print(f"\n📋 作业: {homework_id}")
        print("-" * 40)
        for grade in grades:
            score = grade['grade_data']['score']
            total = grade['grade_data']['total']
            percentage = grade['grade_data'].get('percentage', (score/total)*100)
            student_id = grade['student_id']
            graded_at = grade['graded_at']
            grading_method = grade['grade_data'].get('grading_method', 'unknown')
            method_text = "手动" if grading_method == "manual" else "自动"
            
            print(f"👨‍🎓 {student_id}: {score}/{total} ({percentage:.1f}%) - {method_text}批改 - {graded_at}")


def teacher_mode():
    """老师主菜单"""
    while True:
        print("\n" + "=" * 50)
        print("👨‍🏫 老师模式")
        print("=" * 50)
        print("1. 创建新作业")
        print("2. 批改作业")
        print("3. 作业管理")
        print("4. 成绩管理")
        print("5. 查看成绩")
        print("6. 返回主菜单")
        
        try:
            choice = int(input("请选择操作（1-6）："))
            
            if choice == 1:
                teacher_create_homework()
            elif choice == 2:
                teacher_grade_homework()
            elif choice == 3:
                teacher_manage_homework()
            elif choice == 4:
                teacher_manage_grades()
            elif choice == 5:
                teacher_view_grades()
            elif choice == 6:
                break
            else:
                print("❌ 无效选择，请输入1-6")
                
        except ValueError:
            print("❌ 输入无效，请输入数字1-6")
        except Exception as e:
            print(f"❌ 发生错误: {e}")


# 学生模式功能（保持不变，为保持代码完整性保留）
def student_select_homework():
    """学生选择要完成的作业"""
    homework_list = homework_manager.get_available_homework_list()
    
    if not homework_list:
        print("❌ 目前没有可用的作业")
        return None
    
    print(f"\n发现有 {len(homework_list)} 份作业：")
    print("-" * 60)
    
    for i, homework in enumerate(homework_list, 1):
        deadline_info = f"截止: {homework['deadline']}" if homework['deadline'] else "无截止时间"
        print(f"{i}. 作业ID: {homework['id']}")
        print(f"   题目数量: {homework['problem_count']}")
        print(f"   创建时间: {homework['created_at']}")
        print(f"   {deadline_info}")
        print()
    
    while True:
        try:
            choice = int(input(f"请选择要完成的作业 (1-{len(homework_list)})，输入0返回: "))
            if choice == 0:
                return None
            elif 1 <= choice <= len(homework_list):
                return homework_list[choice - 1]
            else:
                print("❌ 无效选择，请重新输入")
        except ValueError:
            print("❌ 输入无效，请输入数字")


def student_do_homework():
    """学生完成老师布置的作业"""
    print("\n" + "=" * 50)
    print("👨‍🎓 完成老师布置的作业")
    print("=" * 50)
    
    student_id = get_student_id()
    
    # 选择作业
    homework_data = student_select_homework()
    if not homework_data:
        return
        
    homework_id = homework_data['id']
    problems = homework_data['problems']
    deadline = homework_data.get('deadline')
    
    print(f"\n📋 作业: {homework_id}")
    print(f"题目数量: {len(problems)}")
    print(f"创建时间: {homework_data['created_at']}")
    if deadline:
        print(f"⏰ 截止时间: {deadline}")
    
    # 显示题目（不带答案）
    display_problems(problems, show_answers=False)
    
    # 学生答题
    print("\n请开始答题：")
    answers = {}
    
    for i, problem in enumerate(problems):
        problem_text = problem.split('=')[0] + '='
        while True:
            try:
                answer = input(f"{i+1}. {problem_text} ").strip()
                if answer:
                    # 验证输入是否为数字
                    int(answer)  # 如果转换失败会抛出ValueError
                    answers[str(i)] = answer
                    break
                else:
                    print("⚠️  答案不能为空，请重新输入")
            except ValueError:
                print("⚠️  请输入有效的数字")
    
    # 提交答案
    print("\n是否提交答案？")
    confirm = input("请输入 yes 确认提交，其他输入将取消提交: ").lower().strip()
    if confirm in ['yes', 'y', '是']:
        if homework_manager.save_answers(homework_id, answers, student_id):
            print("✅ 答案已提交，请等待老师批改")
        else:
            print("❌ 提交失败，请重试")
    else:
        print("❌ 已取消提交")


def student_practice():
    """学生自主练习"""
    print("\n" + "=" * 50)
    print("👨‍🎓 自主练习")
    print("=" * 50)
    
    # 生成练习题
    count = get_valid_problem_count()
    problems = generate_mixed_problems(count)
    
    print("\n练习题目：")
    display_problems(problems, show_answers=False)
    
    # 学生答题
    print("\n请开始答题：")
    answers = {}
    correct_count = 0
    
    for i, problem in enumerate(problems):
        problem_text = problem.split('=')[0] + '='
        correct_answer = int(problem.split('=')[1].strip())
        
        while True:
            try:
                answer = input(f"{i+1}. {problem_text} ").strip()
                if answer:
                    student_answer = int(answer)
                    answers[str(i)] = student_answer
                    
                    # 自主练习立即反馈
                    if student_answer == correct_answer:
                        print("   ✅ 正确！")
                        correct_count += 1
                    else:
                        print(f"   ❌ 错误，正确答案是: {correct_answer}")
                    break
                else:
                    print("⚠️  答案不能为空，请重新输入")
            except ValueError:
                print("⚠️  请输入有效的数字")
    
    # 显示练习结果
    print(f"\n📊 练习完成！")
    print(f"得分: {correct_count}/{len(problems)}")
    
    if correct_count == len(problems):
        print("🎉 太棒了！全部答对了！")
    elif correct_count >= len(problems) * 0.8:
        print("👍 做得很好！")
    elif correct_count >= len(problems) * 0.6:
        print("💪 还不错，继续加油！")
    else:
        print("📚 需要多加练习哦！")


def student_view_grades():
    """学生查看成绩"""
    print("\n" + "=" * 50)
    print("👨‍🎓 查看我的成绩")
    print("=" * 50)
    
    student_id = get_student_id()
    grades = homework_manager.load_student_grades(student_id)
    
    if not grades:
        print("暂无成绩记录")
        return
        
    print(f"学号: {student_id}")
    print(f"作业数量: {len(grades)}")
    print("\n成绩详情:")
    print("-" * 40)
    
    for homework_id, grade_data in grades.items():
        score = grade_data['grade_data']['score']
        total = grade_data['grade_data']['total']
        percentage = grade_data['grade_data'].get('percentage', (score / total) * 100)
        graded_at = grade_data['graded_at']
        grading_method = grade_data['grade_data'].get('grading_method', 'unknown')
        method_text = "手动批改" if grading_method == "manual" else "自动批改"
        
        print(f"📋 {homework_id}: {score}/{total} ({percentage:.1f}%) - {method_text} - {graded_at}")


def student_mode():
    """学生主菜单"""
    while True:
        print("\n" + "=" * 50)
        print("👨‍🎓 学生模式")
        print("=" * 50)
        print("1. 完成老师布置的作业")
        print("2. 自主练习")
        print("3. 查看我的成绩")
        print("4. 返回主菜单")
        
        try:
            choice = int(input("请选择操作（1-4）："))
            
            if choice == 1:
                student_do_homework()
            elif choice == 2:
                student_practice()
            elif choice == 3:
                student_view_grades()
            elif choice == 4:
                break
            else:
                print("❌ 无效选择，请输入1-4")
                
        except ValueError:
            print("❌ 输入无效，请输入数字1-4")
        except Exception as e:
            print(f"❌ 发生错误: {e}")


# 自动检测模式
def auto_detect_mode():
    """自动检测模式并提示用户"""
    print("\n" + "=" * 50)
    print("🔍 自动检测模式")
    print("=" * 50)
    
    # 检查是否有未批改的作业
    ungraded_answers = homework_manager.load_ungraded_answers()
    
    # 检查是否有作业
    all_homework = homework_manager.load_all_homework()
    
    # 检查是否有成绩
    all_grades = homework_manager.load_all_grades()
    
    if ungraded_answers:
        print(f"⚠️  发现有 {len(ungraded_answers)} 份未批改的作业")
        print("建议老师进入老师模式进行批改")
        
    if all_homework and not ungraded_answers and not all_grades:
        print("📝 发现有布置的作业，但还没有学生提交")
        print("建议学生进入学生模式完成作业")
        
    if all_grades:
        print("📊 发现已有批改完成的作业")
        print("学生可以查看成绩，老师可以查看统计")
    
    if not all_homework and not ungraded_answers and not all_grades:
        print("🔍 未检测到任何作业或成绩记录")
        print("老师可以创建作业，学生可以进行自主练习")


# 主程序
def main():
    """主控制流程"""
    try:
        while True:
            print("\n" + "=" * 50)
            print("🏫 算术练习系统")
            print("=" * 50)
            print("1. 老师模式")
            print("2. 学生模式")
            print("3. 自动检测模式")
            print("4. 退出系统")
            
            try:
                choice = int(input("请选择模式（1-4）："))
                
                if choice == 1:
                    teacher_mode()
                elif choice == 2:
                    student_mode()
                elif choice == 3:
                    auto_detect_mode()
                elif choice == 4:
                    print("\n感谢使用算术练习系统，再见！")
                    break
                else:
                    print("❌ 无效选择，请输入1-4")
                    
            except ValueError:
                print("❌ 输入无效，请输入数字1-4")
            except Exception as e:
                print(f"❌ 发生错误: {e}")

    except KeyboardInterrupt:
        print("\n\n程序被用户中断")
    except Exception as e:
        print(f"\n❌ 程序发生错误：{e}")


if __name__ == "__main__":
    main()