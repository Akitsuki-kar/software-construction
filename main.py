# 导入必要的模块
import sys
import os

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))


if __name__ == "__main__":
    """主程序入口，直接启动GUI应用"""
    try:
        # 导入GUI主模块
        from TkinterMain import ArithmeticPracticeGUI
        import tkinter as tk

        # 创建并运行GUI应用
        root = tk.Tk()
        app = ArithmeticPracticeGUI(root)
        root.mainloop()
    except ImportError as e:
        print(f"导入错误: {e}")
    except Exception as e:
        print(f"启动GUI应用失败: {e}")