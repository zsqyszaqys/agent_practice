# backend/run.py
import subprocess
import sys
import os


def main():
    print("=" * 60)
    print("建设性对抗辩论AI Agent - 简化版")
    print("=" * 60)

    # 检查Python版本
    python_version = sys.version_info
    print(f"Python版本: {python_version.major}.{python_version.minor}.{python_version.micro}")

    if python_version.major < 3 or python_version.minor < 8:
        print("错误: 需要Python 3.8或更高版本")
        return

    # 检查并安装依赖
    print("\n检查依赖...")
    requirements = [
        "fastapi",
        "uvicorn",
        "pydantic",
        "python-dotenv",
        "zhipuai"
    ]

    for req in requirements:
        try:
            __import__(req.replace("-", "_"))
            print(f"✓ {req}")
        except ImportError:
            print(f"✗ {req} - 正在安装...")
            try:
                subprocess.check_call([sys.executable, "-m", "pip", "install", req])
                print(f"  ✓ {req} 安装成功")
            except subprocess.CalledProcessError:
                print(f"  ✗ {req} 安装失败")
                return

    # 创建环境文件
    print("\n检查环境配置...")
    env_file = ".env"
    if not os.path.exists(env_file):
        print("创建环境配置文件...")
        with open(env_file, "w", encoding="utf-8") as f:
            f.write("# 智谱AI配置（可选，如果没有可以留空）\n")
            f.write("# 申请地址：https://open.bigmodel.cn/\n")
            f.write("ZHIPUAI_API_KEY=\n")
            f.write("\n# 系统配置\n")
            f.write("PORT=8000\n")
        print("✓ .env 文件已创建")
        print("\n请在 .env 文件中添加你的智谱AI API密钥")
        print("如果没有密钥，系统将使用本地备用响应")
    else:
        print("✓ .env 文件已存在")

    # 检查知识库
    knowledge_file = "app/knowledge/knowledge_base.json"
    if not os.path.exists(knowledge_file):
        print(f"\n创建知识库文件...")
        os.makedirs(os.path.dirname(knowledge_file), exist_ok=True)
        # 知识库内容已在 retriever_simple.py 中自动创建

    print("\n" + "=" * 60)
    print("所有依赖检查完成！")
    print("\n启动服务器...")
    print(f"访问地址: http://localhost:8000")
    print(f"API文档: http://localhost:8000/docs")
    print("按 Ctrl+C 停止服务器")
    print("=" * 60)

    # 启动服务器
    os.system(f"{sys.executable} -m app.main_simple")


if __name__ == "__main__":
    main()