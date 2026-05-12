"""
一键部署脚本：将网站部署到 GitHub Pages
需要用户提供 GitHub Personal Access Token
"""
import urllib.request
import urllib.error
import json
import os
import subprocess
import sys

REPO_NAME = "my-blog"
REPO_DESC = "Personal blog site"
USERNAME = "hozechang"
WEBSITE_DIR = r"E:\share\play\website"


def create_github_repo(token):
    """通过 GitHub API 创建仓库"""
    url = "https://api.github.com/user/repos"
    data = json.dumps({
        "name": REPO_NAME,
        "description": REPO_DESC,
        "private": False,
        "auto_init": False,
        "has_pages": True
    }).encode()

    req = urllib.request.Request(url, data=data, method="POST")
    req.add_header("Authorization", f"token {token}")
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("User-Agent", "Python-deploy-script")

    try:
        with urllib.request.urlopen(req) as resp:
            result = json.loads(resp.read())
            print(f"仓库创建成功: {result['html_url']}")
            return result
    except urllib.error.HTTPError as e:
        error_body = e.read().decode()
        error_json = json.loads(error_body)
        print(f"创建仓库失败: {error_json.get('message', error_body)}")
        if "already exists" in error_body.lower() or e.code == 422:
            print(f"仓库可能已存在，尝试直接推送...")
            return {"name": REPO_NAME, "html_url": f"https://github.com/{USERNAME}/{REPO_NAME}"}
        sys.exit(1)


def git_push(token):
    """推送代码到 GitHub"""
    os.chdir(WEBSITE_DIR)

    # 配置远程仓库（token 嵌入 URL 认证）
    remote_url = f"https://{USERNAME}:{token}@github.com/{USERNAME}/{REPO_NAME}.git"

    # 检查是否已有 remote
    result = subprocess.run(["git", "remote", "get-url", "origin"],
                            capture_output=True, text=True)
    if result.returncode != 0:
        subprocess.run(["git", "remote", "add", "origin", remote_url], check=True)
    else:
        subprocess.run(["git", "remote", "set-url", "origin", remote_url], check=True)

    # 添加并提交
    subprocess.run(["git", "add", "-A"], check=True)
    subprocess.run(["git", "commit", "-m", "Deploy personal blog site"], check=True)

    # 推送
    print("\n正在推送到 GitHub...")
    subprocess.run(["git", "push", "-u", "origin", "main", "--force"], check=True)
    print("推送成功!")


def enable_github_pages(token):
    """启用 GitHub Pages"""
    url = f"https://api.github.com/repos/{USERNAME}/{REPO_NAME}/pages"
    data = json.dumps({
        "source": {"branch": "main", "path": "/"},
        "build_type": "workflow"
    }).encode()

    req = urllib.request.Request(url, data=data, method="POST")
    req.add_header("Authorization", f"token {token}")
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("User-Agent", "Python-deploy-script")

    # 先尝试直接设置 Pages
    try:
        with urllib.request.urlopen(req) as resp:
            result = json.loads(resp.read())
            print(f"GitHub Pages 已启用")
    except urllib.error.HTTPError as e:
        # 如果 workflow 方式不行，尝试 legacy 方式
        url2 = f"https://api.github.com/repos/{USERNAME}/{REPO_NAME}/pages"
        data2 = json.dumps({"source": {"branch": "main", "path": "/"}}).encode()
        req2 = urllib.request.Request(url2, data=data2, method="POST")
        req2.add_header("Authorization", f"token {token}")
        req2.add_header("Accept", "application/vnd.github+json")
        req2.add_header("User-Agent", "Python-deploy-script")
        try:
            with urllib.request.urlopen(req2) as resp:
                result = json.loads(resp.read())
                print(f"GitHub Pages 已启用 (legacy mode)")
        except urllib.error.HTTPError as e2:
            error_body = e2.read().decode()
            print(f"Pages 配置可能需要手动操作: {error_body[:200]}")


def main():
    token = os.environ.get("GITHUB_TOKEN")

    if not token:
        print("=" * 50)
        print("需要 GitHub Personal Access Token")
        print("=" * 50)
        print()
        print("创建步骤（30秒）:")
        print("1. 打开 https://github.com/settings/tokens/new")
        print("2. Note 填写: blog-deploy")
        print("3. Expiration 选: 7 days (or custom)")
        print('4. 勾选: repo (全部) 和 workflow')
        print("5. 点 Generate token，复制生成的 token")
        print()
        token = input("请粘贴 GitHub Token: ").strip()

    if not token:
        print("未提供 Token，退出。")
        sys.exit(1)

    print("\n1/3 创建 GitHub 仓库...")
    create_github_repo(token)

    print("\n2/3 推送代码...")
    git_push(token)

    print("\n3/3 启用 GitHub Pages...")
    enable_github_pages(token)

    site_url = f"https://{USERNAME}.github.io/{REPO_NAME}/"
    print()
    print("=" * 50)
    print("部署完成!")
    print(f"网站地址: {site_url}")
    print("(GitHub Pages 可能需要 1-2 分钟生效)")
    print(f"仓库地址: https://github.com/{USERNAME}/{REPO_NAME}")
    print("=" * 50)


if __name__ == "__main__":
    main()
