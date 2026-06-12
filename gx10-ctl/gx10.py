#!/usr/bin/env python3
"""GX10 remote control CLI — connects to ASUS GX10 at 192.168.50.15 via SSH."""

import argparse
import subprocess
import sys

DEFAULT_HOST = "192.168.50.15"
DEFAULT_USER = "user"


def ping(host: str) -> bool:
    result = subprocess.run(
        ["ping", "-c", "3", "-W", "2", host],
        capture_output=True,
    )
    return result.returncode == 0


def ssh(host: str, user: str, cmd: str, timeout: int = 10) -> int:
    return subprocess.call([
        "ssh",
        "-o", "ConnectTimeout=10",
        "-o", "StrictHostKeyChecking=accept-new",
        f"{user}@{host}",
        cmd,
    ])


def cmd_ping(args: argparse.Namespace) -> None:
    print(f"Pinging {args.host} ...")
    if ping(args.host):
        print(f"✓  GX10 ({args.host}) 在線")
    else:
        print(f"✗  GX10 ({args.host}) 無回應")
        sys.exit(1)


def cmd_shutdown(args: argparse.Namespace) -> None:
    if not args.yes:
        confirm = input(f"確定要關閉 GX10 ({args.host})？[y/N] ").strip().lower()
        if confirm not in ("y", "yes"):
            print("已取消")
            return
    print(f"正在關機 GX10 ({args.host}) ...")
    rc = ssh(args.host, args.user, "sudo shutdown -h now")
    if rc not in (0, 255):  # 255 = SSH disconnected cleanly after shutdown
        sys.exit(rc)
    print("關機指令已送出")


def cmd_reboot(args: argparse.Namespace) -> None:
    if not args.yes:
        confirm = input(f"確定要重新開機 GX10 ({args.host})？[y/N] ").strip().lower()
        if confirm not in ("y", "yes"):
            print("已取消")
            return
    print(f"正在重新開機 GX10 ({args.host}) ...")
    rc = ssh(args.host, args.user, "sudo reboot")
    if rc not in (0, 255):
        sys.exit(rc)
    print("重開機指令已送出")


def cmd_status(args: argparse.Namespace) -> None:
    print(f"=== GX10 ({args.host}) 狀態 ===")
    ssh(args.host, args.user, "uptime && echo && free -h && echo && df -h /")


def cmd_shell(args: argparse.Namespace) -> None:
    print(f"連線至 GX10 ({args.host}) ...")
    subprocess.call([
        "ssh",
        "-o", "ConnectTimeout=10",
        "-o", "StrictHostKeyChecking=accept-new",
        f"{args.user}@{args.host}",
    ])


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="gx10",
        description="ASUS GX10 遠端控制工具",
    )
    parser.add_argument("--host", default=DEFAULT_HOST, help=f"裝置 IP（預設 {DEFAULT_HOST}）")
    parser.add_argument("--user", "-u", default=DEFAULT_USER, help=f"SSH 帳號（預設 {DEFAULT_USER}）")

    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("ping", help="測試連線")
    sub.add_parser("status", help="查看系統狀態 (uptime / 記憶體 / 磁碟)")
    sub.add_parser("shell", help="開啟互動式 SSH 連線")

    p_off = sub.add_parser("shutdown", help="遠端關機")
    p_off.add_argument("-y", "--yes", action="store_true", help="略過確認提示")

    p_rb = sub.add_parser("reboot", help="遠端重新開機")
    p_rb.add_argument("-y", "--yes", action="store_true", help="略過確認提示")

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    dispatch = {
        "ping":     cmd_ping,
        "status":   cmd_status,
        "shell":    cmd_shell,
        "shutdown": cmd_shutdown,
        "reboot":   cmd_reboot,
    }
    dispatch[args.command](args)


if __name__ == "__main__":
    main()
