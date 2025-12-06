import json
import os
import random
from datetime import datetime

# 作业管理器类 - 新增：用于管理作业和成绩
class HomeworkManager:
    def __init__(self):
        self.homework_file = "homework.json"
        self.answers_file = "answers.json"
        self.grades_file = "grades.json"
        self.homeworks = self.load_all_homework()

    def save_homework(self, problems, deadline=None, homework_id=None):
        """保存作业到JSON文件"""
        try:
            # 如果没有提供作业ID，则生成一个
            if not homework_id:
                homework_id = f"HW_{datetime.now().strftime('%Y%m%d%H%M%S')}_{random.randint(1000, 9999)}"
            
            homework_data = {
                "id": homework_id,
                "problems": problems,
                "problem_count": len(problems),
                "deadline": deadline,
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            
            self.homeworks[homework_id] = homework_data
            self._save_homework_data()
            return homework_id
            
        except Exception as e:
            print(f"保存作业时出错: {e}")
            return None

    def _save_homework_data(self):
        """保存作业数据到文件"""
        try:
            with open(self.homework_file, 'w', encoding='utf-8') as f:
                json.dump(self.homeworks, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存作业数据时出错: {e}")
            raise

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
        try:
            # 验证新题目
            all_homework = self.load_all_homework()
            if homework_id in all_homework:
                all_homework[homework_id]['problems'] = problems
                all_homework[homework_id]['problem_count'] = len(problems)
                with open(self.homework_file, 'w', encoding='utf-8') as f:
                    json.dump(all_homework, f, ensure_ascii=False, indent=2)
                print(f"✅ 作业 {homework_id} 的题目已更新")
                return True
            else:
                print(f"❌ 找不到作业: {homework_id}")
                return False
        except Exception as e:
            print(f"❌ 更新作业题目失败: {e}")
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
