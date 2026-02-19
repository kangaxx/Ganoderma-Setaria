import tkinter as tk
from tkinter import messagebox, ttk
import threading
import webbrowser
import os
import subprocess
import platform
import sys
from client import login_with_credentials, load_config, get_logger
import faulthandler
import signal
from task_handler import TaskHandler
from input_controller import InputController

logger = get_logger('gui_client')


# catch uncaught exceptions in main thread
def _log_unhandled(exc_type, exc_value, exc_traceback):
    if exc_value is None:
        return
    logger.exception('Uncaught exception', exc_info=(exc_type, exc_value, exc_traceback))

sys.excepthook = _log_unhandled

# catch uncaught exceptions in threads (Python 3.8+)
def _thread_excepthook(args):
    logger.exception('Unhandled thread exception', exc_info=(args.exc_type, args.exc_value, args.exc_traceback))

if hasattr(threading, 'excepthook'):
    threading.excepthook = _thread_excepthook

# enable faulthandler to capture native crashes (SIGSEGV/SIGABRT) to a file
try:
    fault_log = os.path.join(os.path.dirname(__file__), 'logs', 'fault.log')
    os.makedirs(os.path.dirname(fault_log), exist_ok=True)
    _f = open(fault_log, 'wb')
    faulthandler.enable(_f)
    for sig in ('SIGABRT', 'SIGSEGV', 'SIGBUS'):
        if hasattr(signal, sig):
            faulthandler.register(getattr(signal, sig), file=_f, all_threads=True)
except Exception:
    logger.exception('Failed to enable faulthandler')


def _open_path(path: str):
    try:
        if platform.system() == 'Darwin':
            subprocess.run(['open', path])
        elif platform.system() == 'Windows':
            os.startfile(path)
        else:
            subprocess.run(['xdg-open', path])
    except Exception:
        logger.exception('Failed to open path: %s', path)


class LoginWindow:
    def __init__(self, root):
        self.root = root
        root.title('Ganoderma 客户端')
        root.resizable(False, False)

        style = ttk.Style()
        try:
            style.theme_use('clam')
        except Exception:
            pass
        style.configure('TLabel', font=('Helvetica', 11))
        style.configure('TButton', font=('Helvetica', 11))
        style.configure('Header.TLabel', font=('Helvetica', 14, 'bold'))

        pad = 12
        frame = ttk.Frame(root, padding=pad)
        frame.grid()

        ttk.Label(frame, text='欢迎使用 Ganoderma 客户端', style='Header.TLabel').grid(row=0, column=0, columnspan=3, pady=(0,10))

        ttk.Label(frame, text='用户名:').grid(row=1, column=0, sticky='e', padx=(0,6), pady=6)
        self.user_var = tk.StringVar(value='gxx')
        self.user_entry = tk.Entry(frame, textvariable=self.user_var, width=28, font=('Helvetica', 11))
        self.user_entry.grid(row=1, column=1, columnspan=2, sticky='w')

        ttk.Label(frame, text='密码:').grid(row=2, column=0, sticky='e', padx=(0,6), pady=6)
        self.pw_var = tk.StringVar(value='123')
        self.pw_entry = tk.Entry(frame, textvariable=self.pw_var, show='*', width=28, font=('Helvetica', 11))
        self.pw_entry.grid(row=2, column=1, columnspan=2, sticky='w')

        self.login_btn = ttk.Button(frame, text='登录', command=self.on_login)
        self.login_btn.grid(row=3, column=0, pady=(10,0), sticky='we')

        self.open_home_btn = ttk.Button(frame, text='打开主页', command=self.open_homepage, state='disabled')
        self.open_home_btn.grid(row=3, column=1, pady=(10,0), sticky='we', padx=(6,6))

        self.open_logs_btn = ttk.Button(frame, text='打开日志', command=self.open_logs)
        self.open_logs_btn.grid(row=3, column=2, pady=(10,0), sticky='we')

        # (提示已存在) 不再添加输入法切换按钮，保留焦点提示以提醒切换到英文输入法

        self.status_var = tk.StringVar(value='等待登录')
        ttk.Label(frame, textvariable=self.status_var).grid(row=4, column=0, columnspan=3, pady=(8,0))

        # Enter key behavior:
        # - In username entry: move focus to password
        # - In password entry: submit login
        self.user_entry.bind('<Return>', lambda e: self.pw_entry.focus_set())
        self.pw_entry.bind('<Return>', lambda e: self.on_login())

        # Show hint when entry focused that IME may interfere
        self.user_entry.bind('<FocusIn>', lambda e: self.set_status('输入框已选中 — 若无法输入，请切换到英文输入法'))
        self.pw_entry.bind('<FocusIn>', lambda e: self.set_status('在密码框输入 — 若无法输入，请切换到英文输入法'))
        self.user_entry.bind('<FocusOut>', lambda e: self.set_status('等待登录'))
        self.pw_entry.bind('<FocusOut>', lambda e: self.set_status('等待登录'))

        self.center()
        self.user_entry.focus()

    def center(self):
        self.root.update_idletasks()
        w = self.root.winfo_width()
        h = self.root.winfo_height()
        ws = self.root.winfo_screenwidth()
        hs = self.root.winfo_screenheight()
        x = (ws // 2) - (w // 2)
        y = (hs // 2) - (h // 2)
        self.root.geometry(f'+{x}+{y}')
        try:
            self.root.lift()
            self.root.attributes('-topmost', True)
            self.root.after(100, lambda: self.root.attributes('-topmost', False))
            self.root.focus_force()
        except Exception:
            pass

    def on_login(self):
        username = self.user_var.get().strip()
        password = self.pw_var.get().strip()
        self.set_status('正在验证...')
        self.login_btn.state(['disabled'])
        threading.Thread(target=self.do_login, args=(username, password), daemon=True).start()

    def do_login(self, username, password):
        ok, info = login_with_credentials(username, password)
        if ok:
            logger.info('GUI login success: %s', info)
            self.root.after(0, lambda: messagebox.showinfo('登录成功', f'欢迎 {username}'))
            cfg = load_config()
            homepage = cfg.get('homepage')
            self.root.after(0, lambda: self.on_login_success(homepage))
        else:
            logger.warning('GUI login failed for %s', username)
            self.root.after(0, lambda: messagebox.showerror('登录失败', '用户名或密码错误'))
            self.root.after(0, lambda: self.set_status('登录失败'))
            self.root.after(0, lambda: self.login_btn.state(['!disabled']))

    def on_login_success(self, homepage):
        self.set_status('已登录')
        self.open_home_btn.state(['!disabled'])
        if homepage:
            webbrowser.open(homepage)
            # After opening the homepage, load and execute example task in background
            threading.Thread(target=self._run_post_open_task, daemon=True).start()

    def _run_post_open_task(self):
        try:
            # small delay to allow browser to open and settle
            import time
            time.sleep(1.5)
            tasks_path = os.path.join(os.path.dirname(__file__), 'tasks', 'example_task.json')
            if not os.path.exists(tasks_path):
                self.root.after(0, lambda: self.set_status('未找到任务文件'))
                return
            with open(tasks_path, 'r', encoding='utf-8') as f:
                raw = f.read()
            handler = TaskHandler()
            seq = handler.parse_actions(raw)
            controller = InputController()
            self.root.after(0, lambda: self.set_status('开始执行任务'))
            handler.execute_sequence(seq, controller)
            self.root.after(0, lambda: self.set_status('任务执行完成'))
        except Exception as e:
            logger.exception('执行任务失败')
            # schedule GUI updates on main thread
            self.root.after(0, lambda: self.set_status(f'任务执行失败: {e}'))

    def set_status(self, text: str):
        self.status_var.set(text)

    def open_homepage(self):
        cfg = load_config()
        homepage = cfg.get('homepage')
        if homepage:
            webbrowser.open(homepage)

    def open_logs(self):
        logs_dir = os.path.join(os.path.dirname(__file__), 'logs')
        if not os.path.exists(logs_dir):
            os.makedirs(logs_dir, exist_ok=True)
        _open_path(logs_dir)


def run_gui():
    root = tk.Tk()
    LoginWindow(root)
    root.mainloop()


if __name__ == '__main__':
    run_gui()
