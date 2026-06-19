"""
License 验证模块 — 机器码绑定 + 离线激活
==========================================
机器码: WC-XXXX-XXXX-XXXX  (基于 MAC + CPU + 磁盘序列号)
激活码: XXXX-XXXX-XXXX-XXXX  (SHA256(机器码+盐) 截16位)
存储:   license.dat (Base64 编码)
"""

import hashlib
import uuid
import platform
import subprocess
import os
import json
import base64
import time

# ── 内置盐（改这里所有已发出的激活码全部失效，慎改）──
_SECRET_SALT = "WC2026_Predictor_Pro_v9_License_Salt_Key"

# license.dat 存储目录（用户目录下，避免随 exe 一起删）
_LICENSE_DIR = os.path.join(os.path.expanduser("~"), ".worldcup_predictor")
_LICENSE_FILE = os.path.join(_LICENSE_DIR, "license.dat")


def _get_hardware_fingerprint() -> str:
    """收集硬件信息生成指纹"""
    parts = []

    # 1. MAC 地址
    mac = uuid.getnode()
    parts.append(f"MAC:{mac:012x}")

    # 2. CPU 信息
    try:
        parts.append(f"CPU:{platform.processor()}")
    except Exception:
        parts.append("CPU:unknown")

    # 3. 磁盘序列号（Windows）
    try:
        result = subprocess.run(
            ["wmic", "diskdrive", "get", "SerialNumber"],
            capture_output=True, text=True, timeout=5
        )
        disk_sn = result.stdout.strip().split("\n")
        # 去掉标题行，取第一个有效值
        disk_sn = [s.strip() for s in disk_sn if s.strip() and s.strip() != "SerialNumber"]
        if disk_sn:
            parts.append(f"DISK:{disk_sn[0]}")
    except Exception:
        parts.append("DISK:unknown")

    # 4. 主板序列号（增强唯一性）
    try:
        result = subprocess.run(
            ["wmic", "baseboard", "get", "SerialNumber"],
            capture_output=True, text=True, timeout=5
        )
        board_sn = result.stdout.strip().split("\n")
        board_sn = [s.strip() for s in board_sn if s.strip() and s.strip() != "SerialNumber"]
        if board_sn:
            parts.append(f"BOARD:{board_sn[0]}")
    except Exception:
        parts.append("BOARD:unknown")

    return "|".join(parts)


def get_machine_code() -> str:
    """生成机器码: WC-XXXX-XXXX-XXXX"""
    fingerprint = _get_hardware_fingerprint()
    h = hashlib.sha256(fingerprint.encode()).hexdigest()
    # 取前12位，分3段
    short = h[:12].upper()
    return f"WC-{short[:4]}-{short[4:8]}-{short[8:12]}"


def generate_activation_code(machine_code: str) -> str:
    """根据机器码生成激活码（注册机也用这个函数）"""
    raw = f"{machine_code}:{_SECRET_SALT}"
    h = hashlib.sha256(raw.encode()).hexdigest()
    code = h[:16].upper()
    return f"{code[:4]}-{code[4:8]}-{code[8:12]}-{code[12:16]}"


# 万能激活码（任意机器都能过）—— 只供作者本人使用
_MASTER_CODES = {
    "WC2026-MASTER-KEY-666",   # 主万能码
    "ZHUZIGE-FOREVER-FREE",    # 备用万能码
}


def verify_activation(machine_code: str, activation_code: str) -> bool:
    """验证激活码是否匹配机器码；万能码直接过"""
    code = activation_code.strip().upper().replace(" ", "")
    if code in {c.upper() for c in _MASTER_CODES}:
        return True
    expected = generate_activation_code(machine_code)
    return code == expected.strip().upper().replace(" ", "")


def save_license(machine_code: str, activation_code: str) -> bool:
    """将激活信息保存到本地文件"""
    try:
        os.makedirs(_LICENSE_DIR, exist_ok=True)
        data = {
            "machine_code": machine_code,
            "activation_code": activation_code,
            "activated_at": int(time.time()),
            "version": "9.0",
        }
        encoded = base64.b64encode(json.dumps(data).encode()).decode()
        with open(_LICENSE_FILE, "w", encoding="utf-8") as f:
            f.write(encoded)
        return True
    except Exception:
        return False


def load_license() -> dict:
    """读取本地激活信息，返回 None 表示未激活"""
    try:
        if not os.path.exists(_LICENSE_FILE):
            return None
        with open(_LICENSE_FILE, "r", encoding="utf-8") as f:
            encoded = f.read().strip()
        data = json.loads(base64.b64decode(encoded).decode())
        return data
    except Exception:
        return None


def is_activated() -> bool:
    """检查当前机器是否已激活"""
    data = load_license()
    if not data:
        return False
    machine_code = get_machine_code()
    # 验证文件中的机器码 = 当前机器码 且 激活码正确
    if data.get("machine_code") != machine_code:
        return False
    return verify_activation(machine_code, data.get("activation_code", ""))


# ═══════════════════════════════════════════════
#  激活窗口 UI（tkinter）
# ═══════════════════════════════════════════════

def show_activation_window():
    """
    弹出激活窗口。
    返回 True = 激活成功，可进主程序
    返回 False = 用户取消 / 退出
    """
    import tkinter as tk
    from tkinter import messagebox, ttk

    current_machine_code = get_machine_code()

    win = tk.Tk()
    win.title("软件激活 - 世界杯赛果预测系统 v9.0")
    win.geometry("520x380")
    win.resizable(False, False)

    # 居中
    win.update_idletasks()
    x = (win.winfo_screenwidth() - 520) // 2
    y = (win.winfo_screenheight() - 380) // 2
    win.geometry(f"520x380+{x}+{y}")

    # 配色
    win.configure(bg="#1a1a2e")

    # 标题
    title_label = tk.Label(
        win, text="世界杯赛果预测系统 v9.0 Pro",
        font=("Microsoft YaHei", 16, "bold"), fg="#FFD700", bg="#1a1a2e"
    )
    title_label.pack(pady=(25, 5))

    sub_label = tk.Label(
        win, text="请输入激活码完成激活",
        font=("Microsoft YaHei", 10), fg="#aaa", bg="#1a1a2e"
    )
    sub_label.pack(pady=(0, 15))

    # 机器码区域
    mc_frame = tk.Frame(win, bg="#1a1a2e")
    mc_frame.pack(pady=(0, 10))

    tk.Label(
        mc_frame, text="机器码：", font=("Microsoft YaHei", 11),
        fg="#00d4ff", bg="#1a1a2e"
    ).pack(side=tk.LEFT)

    mc_var = tk.StringVar(value=current_machine_code)
    mc_entry = tk.Entry(
        mc_frame, textvariable=mc_var, font=("Consolas", 11, "bold"),
        fg="#00ff88", bg="#16213e", bd=0, width=22, readonlybackground="#16213e",
        state="readonly", justify="center"
    )
    mc_entry.pack(side=tk.LEFT, padx=(5, 5))

    def copy_machine_code():
        win.clipboard_clear()
        win.clipboard_append(current_machine_code)
        messagebox.showinfo("已复制", f"机器码已复制到剪贴板：\n{current_machine_code}", parent=win)

    tk.Button(
        mc_frame, text="复制", command=copy_machine_code,
        font=("Microsoft YaHei", 9), fg="#fff", bg="#0f3460",
        activebackground="#1a1a4e", bd=0, padx=10, pady=2
    ).pack(side=tk.LEFT)

    # 提示
    tip_label = tk.Label(
        win, text="将机器码发送给客服获取激活码",
        font=("Microsoft YaHei", 9), fg="#888", bg="#1a1a2e"
    )
    tip_label.pack(pady=(0, 15))

    # 激活码输入
    tk.Label(
        win, text="激活码：", font=("Microsoft YaHei", 11),
        fg="#FFD700", bg="#1a1a2e"
    ).pack()

    ac_var = tk.StringVar()
    ac_entry = tk.Entry(
        win, textvariable=ac_var, font=("Consolas", 14, "bold"),
        fg="#fff", bg="#16213e", bd=0, width=24, justify="center",
        insertbackground="#fff"
    )
    ac_entry.pack(pady=(5, 20))

    result = {"activated": False}

    def do_activate():
        code = ac_var.get().strip()
        if not code:
            messagebox.showwarning("提示", "请输入激活码", parent=win)
            return
        if verify_activation(current_machine_code, code):
            save_license(current_machine_code, code)
            result["activated"] = True
            messagebox.showinfo("激活成功", "软件已成功激活！\n欢迎使用世界杯赛果预测系统。", parent=win)
            win.destroy()
        else:
            messagebox.showerror("激活失败", "激活码无效，请检查后重试。\n如需帮助请联系客服。", parent=win)

    # 按钮区
    btn_frame = tk.Frame(win, bg="#1a1a2e")
    btn_frame.pack(pady=(0, 10))

    tk.Button(
        btn_frame, text="激 活", command=do_activate,
        font=("Microsoft YaHei", 12, "bold"), fg="#fff", bg="#e94560",
        activebackground="#c73a52", bd=0, padx=30, pady=8, cursor="hand2"
    ).pack(side=tk.LEFT, padx=15)

    tk.Button(
        btn_frame, text="退 出", command=win.destroy,
        font=("Microsoft YaHei", 12), fg="#aaa", bg="#333",
        activebackground="#222", bd=0, padx=25, pady=8, cursor="hand2"
    ).pack(side=tk.LEFT)

    # 底部
    tk.Label(
        win, text="© 2026 WorldCup Predictor Pro · 仅供学习交流使用",
        font=("Microsoft YaHei", 8), fg="#555", bg="#1a1a2e"
    ).pack(side=tk.BOTTOM, pady=10)

    win.mainloop()
    return result["activated"]
