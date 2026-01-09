#!/usr/bin/env python3
"""设置 Git 仓库并关联远程"""
import subprocess
import os
import sys

def run_cmd(cmd, cwd=None):
    """执行命令"""
    try:
        result = subprocess.run(
            cmd,
            shell=True,
            cwd=cwd,
            capture_output=True,
            text=True,
            check=False
        )
        return result.returncode == 0, result.stdout, result.stderr
    except Exception as e:
        return False, "", str(e)

def main():
    repo_dir = "/root/litai-data/tongw/code/rag/tutor-app"
    remote_url = "https://github.com/wangtong198/tutor_app.git"
    
    print(f"📁 工作目录: {repo_dir}")
    print(f"🔗 远程仓库: {remote_url}\n")
    
    # 1. 检查目录是否存在
    if not os.path.exists(repo_dir):
        print(f"❌ 目录不存在: {repo_dir}")
        sys.exit(1)
    
    # 2. 初始化 Git（如果还没有）
    if not os.path.exists(os.path.join(repo_dir, ".git")):
        print("📦 初始化 Git 仓库...")
        success, stdout, stderr = run_cmd("git init", cwd=repo_dir)
        if success:
            print("✅ Git 仓库初始化成功")
        else:
            print(f"❌ 初始化失败: {stderr}")
            sys.exit(1)
    else:
        print("✅ Git 仓库已存在")
    
    # 3. 配置用户信息
    print("\n👤 配置 Git 用户信息...")
    run_cmd('git config user.name "wangtong"', cwd=repo_dir)
    run_cmd('git config user.email "wangtong198@163.com"', cwd=repo_dir)
    print("✅ 用户信息配置完成")
    
    # 4. 设置远程仓库
    print("\n🔗 设置远程仓库...")
    # 先删除旧的 origin（如果存在）
    run_cmd("git remote remove origin", cwd=repo_dir)
    # 添加新的 origin
    success, stdout, stderr = run_cmd(f'git remote add origin {remote_url}', cwd=repo_dir)
    if success:
        print("✅ 远程仓库设置成功")
    else:
        print(f"⚠️  设置远程仓库: {stderr}")
    
    # 5. 检查远程仓库
    success, stdout, stderr = run_cmd("git remote -v", cwd=repo_dir)
    if success:
        print(f"\n📋 远程仓库配置:\n{stdout}")
    
    # 6. 检查当前状态
    print("\n📊 检查 Git 状态...")
    success, stdout, stderr = run_cmd("git status", cwd=repo_dir)
    if success:
        print(stdout)
    
    # 7. 检查分支
    success, stdout, stderr = run_cmd("git branch", cwd=repo_dir)
    if success:
        print(f"\n🌿 当前分支:\n{stdout}")
    
    print("\n✅ Git 仓库设置完成！")
    print("\n下一步：")
    print("1. git add .")
    print("2. git commit -m 'your message'")
    print("3. git branch -M main  # 如果分支不是 main")
    print("4. git push -u origin main")

if __name__ == "__main__":
    main()

