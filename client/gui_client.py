import tkinter as tk
from tkinter import messagebox, ttk
import threading
import webbrowser
import os
import subprocess
import platform
from client import login_with_credentials, load_config, get_logger

logger = get_logger('gui_client')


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
        style.theme_use('clam')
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
        self.pw_var = tk.StringVar()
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


class MainWindow:
    def __init__(self, parent, url: str):
        self.win = tk.Toplevel(parent)
        self.win.title('网页预览')
        self.win.geometry('900x700')
        self.url = url

        top_frame = ttk.Frame(self.win)
        top_frame.pack(fill='x', padx=8, pady=6)

        ttk.Label(top_frame, text='网址:').pack(side='left')
        ttk.Label(top_frame, text=url, foreground='blue').pack(side='left', padx=(6,12))

        ttk.Button(top_frame, text='刷新', command=self.load_page).pack(side='right')
        ttk.Button(top_frame, text='在外部打开', command=lambda: webbrowser.open(self.url)).pack(side='right', padx=(6,0))

        body = ttk.Frame(self.win)
        body.pack(fill='both', expand=True, padx=8, pady=6)

        # HTMLLabel will render basic HTML
        self.html = HTMLLabel(body, html='<i>正在加载...</i>')
        self.html.pack(fill='both', expand=True)

        self.load_page()

    def load_page(self):
        try:
            r = requests.get(self.url, timeout=10)
            r.encoding = r.apparent_encoding
            html_text = r.text
            # HTMLLabel may not support full complex pages; show raw HTML as fallback
            try:
                self.html.set_html(html_text)
            except Exception:
                self.html.set_html('<pre>{}</pre>'.format(html_text.replace('<', '&lt;')))
        except Exception as e:
            self.html.set_html(f'<p>加载失败: {e}</p>')

    def open_logs(self):
    