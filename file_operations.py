import os
import aiofiles
import chardet
from pathlib import Path
from typing import List, Dict, Any
from rich.console import Console
from rich.tree import Tree
from rich.panel import Panel
import asyncio

console = Console()


class FileOperations:
    """文件操作工具类"""

    def __init__(self):
        # 允许访问的安全目录
        self.allowed_dirs = [
            Path.home() / "Projects",
            Path.home() / "workspace",
            Path.home() / "Downloads",
            Path.home() / "Desktop",
            Path.cwd()  # 当前工作目录
        ]

    def is_path_allowed(self, file_path: Path) -> bool:
        """检查路径是否在允许访问的目录内"""
        try:
            absolute_path = file_path.resolve()
            return any(
                absolute_path.is_relative_to(allowed_dir)
                for allowed_dir in self.allowed_dirs
            )
        except Exception:
            return False

    async def read_file_content(self, file_path: str) -> Dict[str, Any]:
        """读取文件内容，自动检测编码"""
        try:
            path = Path(file_path)

            # 安全检查
            if not self.is_path_allowed(path):
                return {
                    "success": False,
                    "error": f"访问被拒绝：路径不在允许的目录内",
                    "allowed_dirs": [str(d) for d in self.allowed_dirs]
                }

            if not path.exists():
                return {"success": False, "error": f"文件不存在: {file_path}"}

            if not path.is_file():
                return {"success": False, "error": f"路径不是文件: {file_path}"}

            # 检查文件大小（限制为2MB）
            file_size = path.stat().st_size
            if file_size > 2 * 1024 * 1024:  # 2MB
                return {
                    "success": False,
                    "error": f"文件过大 ({file_size} bytes)，请选择小于2MB的文件"
                }

            # 检测文件编码
            async with aiofiles.open(path, 'rb') as f:
                raw_data = await f.read()

            encoding = chardet.detect(raw_data)['encoding'] or 'utf-8'

            # 读取文件内容
            async with aiofiles.open(path, 'r', encoding=encoding) as f:
                content = await f.read()

            # 获取文件信息
            file_info = {
                "path": str(path),
                "size": file_size,
                "encoding": encoding,
                "lines": len(content.splitlines()),
                "extension": path.suffix.lower()
            }

            return {
                "success": True,
                "content": content,
                "file_info": file_info
            }

        except Exception as e:
            return {"success": False, "error": f"读取文件失败: {str(e)}"}

    async def list_directory(self, dir_path: str = None) -> Dict[str, Any]:
        """列出目录内容"""
        try:
            if dir_path is None:
                dir_path = str(Path.cwd())

            path = Path(dir_path)

            # 安全检查
            if not self.is_path_allowed(path):
                return {
                    "success": False,
                    "error": f"访问被拒绝：路径不在允许的目录内"
                }

            if not path.exists():
                return {"success": False, "error": f"目录不存在: {dir_path}"}

            if not path.is_dir():
                return {"success": False, "error": f"路径不是目录: {dir_path}"}

            # 获取目录内容
            items = []
            for item in path.iterdir():
                item_info = {
                    "name": item.name,
                    "is_file": item.is_file(),
                    "is_dir": item.is_dir(),
                    "size": item.stat().st_size if item.is_file() else 0,
                    "extension": item.suffix.lower() if item.is_file() else ""
                }
                items.append(item_info)

            # 按类型和名称排序
            items.sort(key=lambda x: (not x["is_dir"], x["name"]))

            return {
                "success": True,
                "path": str(path),
                "items": items
            }

        except Exception as e:
            return {"success": False, "error": f"列出目录失败: {str(e)}"}

    def create_directory_tree(self, dir_path: str, max_depth: int = 3) -> Tree:
        """创建目录树形结构"""

        def add_items(tree: Tree, path: Path, current_depth: int):
            if current_depth > max_depth:
                return

            try:
                for item in sorted(path.iterdir(), key=lambda x: (x.is_file(), x.name)):
                    if item.is_dir():
                        branch = tree.add(f"📁 [cyan]{item.name}[/cyan]")
                        add_items(branch, item, current_depth + 1)
                    else:
                        # 根据文件类型使用不同图标
                        ext = item.suffix.lower()
                        icon = "📄"  # 默认
                        if ext in ['.py']:
                            icon = "🐍"
                        elif ext in ['.js', '.ts']:
                            icon = "📜"
                        elif ext in ['.html', '.css']:
                            icon = "🌐"
                        elif ext in ['.json', '.xml', '.yaml', '.yml']:
                            icon = "📋"
                        elif ext in ['.md', '.txt']:
                            icon = "📝"
                        elif ext in ['.jpg', '.png', '.gif']:
                            icon = "🖼️"

                        tree.add(f"{icon} [green]{item.name}[/green]")
            except PermissionError:
                tree.add("[red]权限不足[/red]")

        path = Path(dir_path)
        tree = Tree(f"📂 [bold]{path}[/bold]")
        add_items(tree, path, 1)
        return tree

    async def find_python_files(self, start_path: str = None) -> List[str]:
        """查找Python文件"""
        if start_path is None:
            start_path = str(Path.cwd())

        path = Path(start_path)
        python_files = []

        try:
            for py_file in path.rglob("*.py"):
                if self.is_path_allowed(py_file):
                    python_files.append(str(py_file))
        except Exception as e:
            console.print(f"[red]查找Python文件时出错: {e}[/red]")

        return python_files