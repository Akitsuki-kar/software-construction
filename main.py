import random
import json
import os
from datetime import datetime
from managers import ProblemManager, HomeworkManager
from generators import generate_addition_problems, generate_subtraction_problems, generate_mixed_problems
from validators import validate_single_problem, validate_problems
from utils import get_valid_problem_count, get_valid_quescnt, get_student_id, get_deadline_input, display_problems
from grading import auto_grade_answers
from modes import teacher_mode, student_mode, auto_detect_mode

# 创建全局管理器实例
problem_manager = ProblemManager()
homework_manager = HomeworkManager()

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
                    teacher_mode(problem_manager, homework_manager)
                elif choice == 2:
                    student_mode(problem_manager, homework_manager)
                elif choice == 3:
                    auto_detect_mode(homework_manager)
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