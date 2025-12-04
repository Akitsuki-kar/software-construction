from datetime import datetime
from managers.homework_manager import HomeworkManager
from generators.problem_generator import generate_mixed_problems
from validators.problem_validator import validate_problems
from utils.input_utils import get_valid_problem_count, get_deadline_input
from utils.display_utils import display_problems
from grading.auto_grader import auto_grade_answers


def teacher_manage_homework(homework_manager):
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
                teacher_manage_single_homework(homework_manager, selected_homework)
                break
            else:
                print("❌ 无效选择，请重新输入")
        except ValueError:
            print("❌ 输入无效，请输入数字")


def teacher_manage_single_homework(homework_manager, homework):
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


def teacher_manage_grades(homework_manager):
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
                teacher_manage_single_grade(homework_manager, selected_grade)
                break
            else:
                print("❌ 无效选择，请重新输入")
        except ValueError:
            print("❌ 输入无效，请输入数字")


def teacher_manage_single_grade(homework_manager, grade):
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
                        teacher_manual_grade(homework_manager, answer_data)
                    elif regrade_choice == 2:
                        teacher_auto_grade(homework_manager, answer_data)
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
def teacher_create_homework(homework_manager):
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


def teacher_select_ungraded_answer(homework_manager):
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


def teacher_manual_grade(homework_manager, answer_data):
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


def teacher_auto_grade(homework_manager, answer_data):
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


def teacher_grade_homework(homework_manager):
    """老师批改作业"""
    print("\n" + "=" * 50)
    print("👨‍🏫 批改作业")
    print("=" * 50)

    # 选择要批改的作业
    answer_data = teacher_select_ungraded_answer(homework_manager)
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
                teacher_manual_grade(homework_manager, answer_data)
                break
            elif choice == 2:
                teacher_auto_grade(homework_manager, answer_data)
                break
            else:
                print("❌ 无效选择，请输入1-2")
        except ValueError:
            print("❌ 输入无效，请输入数字1-2")


def teacher_view_grades(homework_manager):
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


def teacher_mode(problem_manager, homework_manager):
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
                teacher_create_homework(homework_manager)
            elif choice == 2:
                teacher_grade_homework(homework_manager)
            elif choice == 3:
                teacher_manage_homework(homework_manager)
            elif choice == 4:
                teacher_manage_grades(homework_manager)
            elif choice == 5:
                teacher_view_grades(homework_manager)
            elif choice == 6:
                break
            else:
                print("❌ 无效选择，请输入1-6")
                
        except ValueError:
            print("❌ 输入无效，请输入数字1-6")
        except Exception as e:
            print(f"❌ 发生错误: {e}")