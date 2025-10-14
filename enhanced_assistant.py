import asyncio
from ai_assistant import PythonDevAssistant
from code_analyzer import CodeAnalyzer
from file_operations import FileOperations  # 新增导入
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.prompt import Prompt
from rich.tree import Tree

console = Console()


class EnhancedPythonAssistant(PythonDevAssistant):
    """增强版Python开发助手（含文件操作）"""

    def __init__(self):
        super().__init__()
        self.file_ops = FileOperations()  # 初始化文件操作工具

    async def analyze_user_code(self, code_input: str):
        """分析用户提供的代码"""
        console.print("[yellow]🔍 分析代码中...[/yellow]")
        analysis = await CodeAnalyzer.analyze_code_snippet(code_input)

        if "error" in analysis:
            return f"❌ 代码分析错误: {analysis['error']}"

        analysis_report = "# 📊 代码分析报告\n\n"

        # 问题部分
        if analysis["issues"]:
            analysis_report += "## ❗ 发现的问题\n"
            for issue in analysis["issues"]:
                analysis_report += f"- {issue}\n"
            analysis_report += "\n"

        # 建议部分
        if analysis["suggestions"]:
            analysis_report += "## 💡 改进建议\n"
            for suggestion in analysis["suggestions"]:
                analysis_report += f"- {suggestion}\n"
            analysis_report += "\n"

        # 安全顾虑
        if analysis["security_concerns"]:
            analysis_report += "## 🛡️ 安全顾虑\n"
            for concern in analysis["security_concerns"]:
                analysis_report += f"- {concern}\n"
            analysis_report += "\n"

        # 性能提示
        if analysis["performance_tips"]:
            analysis_report += "## ⚡ 性能提示\n"
            for tip in analysis["performance_tips"]:
                analysis_report += f"- {tip}\n"
            analysis_report += "\n"

        # 质量评估
        analysis_report += f"## 📈 代码质量评估\n"
        analysis_report += f"- **复杂度**: {analysis['complexity']}\n"
        analysis_report += f"- **可读性**: {analysis['readability']}\n"

        return analysis_report

    async def read_and_analyze_file(self, file_path: str):
        """读取并分析文件"""
        console.print(f"[yellow]📖 正在读取文件: {file_path}[/yellow]")

        # 读取文件
        read_result = await self.file_ops.read_file_content(file_path)

        if not read_result["success"]:
            return f"❌ 文件读取失败: {read_result['error']}"

        file_info = read_result["file_info"]
        content = read_result["content"]

        # 构建文件信息报告
        file_report = f"# 📄 文件分析报告: {file_info['path']}\n\n"
        file_report += "## 文件信息\n"
        file_report += f"- **大小**: {file_info['size']} bytes\n"
        file_report += f"- **编码**: {file_info['encoding']}\n"
        file_report += f"- **行数**: {file_info['lines']}\n"
        file_report += f"- **类型**: {file_info['extension']}\n\n"

        # 如果是Python文件，进行代码分析
        if file_info['extension'] == '.py':
            analysis = await CodeAnalyzer.analyze_code_snippet(content)

            if "error" not in analysis:
                file_report += "## 🐍 Python代码分析\n"

                if analysis["issues"]:
                    file_report += "### ❗ 发现问题\n"
                    for issue in analysis["issues"]:
                        file_report += f"- {issue}\n"
                    file_report += "\n"

                if analysis["suggestions"]:
                    file_report += "### 💡 改进建议\n"
                    for suggestion in analysis["suggestions"]:
                        file_report += f"- {suggestion}\n"
                    file_report += "\n"

                file_report += f"### 📊 质量评级\n"
                file_report += f"- **复杂度**: {analysis['complexity']}\n"
                file_report += f"- **可读性**: {analysis['readability']}\n"
                file_report += "\n"

        # 添加文件内容预览（前50行）
        file_report += "## 📋 文件内容预览\n```" + file_info['extension'][1:] + "\n"
        lines = content.split('\n')
        preview_lines = lines[:50]  # 预览前50行
        file_report += '\n'.join(preview_lines)

        if len(lines) > 50:
            file_report += f"\n\n... 还有 {len(lines) - 50} 行未显示"

        file_report += "\n```"

        return file_report

    async def list_directory_contents(self, dir_path: str = None):
        """列出目录内容"""
        list_result = await self.file_ops.list_directory(dir_path)

        if not list_result["success"]:
            return f"❌ 列出目录失败: {list_result['error']}"

        items = list_result["items"]
        current_path = list_result["path"]

        report = f"# 📁 目录内容: {current_path}\n\n"

        # 统计信息
        dir_count = sum(1 for item in items if item["is_dir"])
        file_count = sum(1 for item in items if item["is_file"])

        report += f"## 📊 统计信息\n"
        report += f"- **文件夹**: {dir_count} 个\n"
        report += f"- **文件**: {file_count} 个\n"
        report += f"- **总计**: {len(items)} 项\n\n"

        # 目录内容
        report += "## 📋 内容列表\n"

        for item in items:
            if item["is_dir"]:
                report += f"- 📁 **{item['name']}**/\n"
            else:
                size_kb = item["size"] / 1024
                report += f"- 📄 {item['name']}"
                if item["size"] > 0:
                    report += f" ({size_kb:.1f} KB)"
                report += "\n"

        return report

    async def show_directory_tree(self, dir_path: str = None):
        """显示目录树"""
        if dir_path is None:
            dir_path = str(Path.cwd())

        tree = self.file_ops.create_directory_tree(dir_path)
        return tree

    async def find_and_analyze_python_files(self, start_path: str = None):
        """查找并分析Python文件"""
        console.print("[yellow]🔍 正在查找Python文件...[/yellow]")

        python_files = await self.file_ops.find_python_files(start_path)

        if not python_files:
            return "❌ 未找到Python文件"

        report = f"# 🐍 找到 {len(python_files)} 个Python文件\n\n"

        for i, file_path in enumerate(python_files[:10], 1):  # 限制前10个文件
            report += f"## {i}. {file_path}\n"

            # 读取并简要分析每个文件
            read_result = await self.file_ops.read_file_content(file_path)
            if read_result["success"]:
                content = read_result["content"]
                analysis = await CodeAnalyzer.analyze_code_snippet(content)

                if "error" not in analysis:
                    report += f"- **复杂度**: {analysis['complexity']}\n"
                    report += f"- **可读性**: {analysis['readability']}\n"
                    if analysis["issues"]:
                        report += f"- **问题**: {len(analysis['issues'])} 个\n"
                report += "\n"

        if len(python_files) > 10:
            report += f"... 还有 {len(python_files) - 10} 个文件未显示\n"

        return report

    async def enhanced_run(self):
        """增强版运行方法（含文件操作）"""
        console.print(Panel.fit(
            "[bold green]🚀 增强版 Python AI开发助手[/bold green]",
            subtitle="文件操作 + 代码分析 | 更多功能"
        ))

        console.print("\n🎯 [bold]新增文件操作功能:[/bold]")
        console.print("  • [cyan]读取文件[/cyan] - 读取并分析代码文件")
        console.print("  • [cyan]列出目录[/cyan] - 查看目录内容")
        console.print("  • [cyan]目录树[/cyan] - 图形化显示目录结构")
        console.print("  • [cyan]查找Python文件[/cyan] - 扫描并分析项目\n")

        console.print("📝 [bold]特殊命令:[/bold]")
        console.print("  • [green]读取文件 [/green][路径] - 读取并分析文件")
        console.print("  • [green]列出目录 [/green][路径] - 列出目录内容")
        console.print("  • [green]目录树 [/green][路径] - 显示目录树")
        console.print("  • [green]查找Python文件 [/green][路径] - 扫描Python文件")
        console.print("  • [green]分析代码:[/green] [代码] - 分析提供的代码")
        console.print("  • [green]项目结构 [/green][类型] - 获取项目结构建议")
        console.print("  • [green]help[/green] - 显示完整帮助")
        console.print("  • [green]exit[/green] - 退出程序\n")

        while True:
            try:
                user_input = Prompt.ask("[bold blue]💬 输入命令或问题[/bold blue]").strip()

                if user_input.lower() in ['退出', 'exit', 'quit']:
                    console.print("[green]👋 感谢使用增强版助手，再见！[/green]")
                    break

                elif user_input.lower() == 'help':
                    self.show_enhanced_help()
                    continue

                elif user_input.startswith('读取文件'):
                    file_path = user_input[5:].strip()
                    if file_path:
                        analysis = await self.read_and_analyze_file(file_path)
                        console.print(Markdown(analysis))
                    else:
                        console.print("[red]❌ 请提供文件路径[/red]")

                elif user_input.startswith('列出目录'):
                    dir_path = user_input[5:].strip() or None
                    listing = await self.list_directory_contents(dir_path)
                    console.print(Markdown(listing))

                elif user_input.startswith('目录树'):
                    dir_path = user_input[4:].strip() or None
                    tree = await self.show_directory_tree(dir_path)
                    console.print(tree)

                elif user_input.startswith('查找Python文件'):
                    start_path = user_input[8:].strip() or None
                    result = await self.find_and_analyze_python_files(start_path)
                    console.print(Markdown(result))

                elif user_input.startswith('分析代码:'):
                    code = user_input[5:].strip()
                    if code:
                        analysis = await self.analyze_user_code(code)
                        console.print(Markdown(analysis))
                    else:
                        console.print("[red]❌ 请提供要分析的代码[/red]")

                elif user_input.startswith('项目结构'):
                    parts = user_input.split()
                    project_type = parts[1] if len(parts) > 1 else "flask"
                    structure = await self.show_project_structure(project_type)
                    console.print(Markdown(structure))

                elif user_input.lower() == 'clear':
                    self.conversation_history.clear()
                    console.print("[green]🗑️ 对话历史已清除[/green]")

                else:
                    # 普通对话
                    response = await self.chat(user_input)
                    console.print(Markdown(response))

                console.print()  # 空行

            except KeyboardInterrupt:
                console.print("\n\n[red]⏹️ 对话被中断[/red]")
                break
            except Exception as e:
                console.print(f"[red]❌ 错误: {e}[/red]")

    def show_enhanced_help(self):
        """显示增强版帮助信息（含文件操作）"""
        console.print(Panel.fit(
            "[bold cyan]📖 增强版助手完整帮助（含文件操作）[/bold cyan]"
        ))

        console.print("\n🎯 [bold]文件操作功能[/bold]")
        console.print("  [cyan]1. 文件读取与分析[/cyan]")
        console.print("     • 读取代码文件内容")
        console.print("     • 自动编码检测")
        console.print("     • 代码质量分析")
        console.print("     • 安全路径限制")

        console.print("\n  [cyan]2. 目录浏览[/cyan]")
        console.print("     • 列出目录内容")
        console.print("     • 图形化目录树")
        console.print("     • 文件类型识别")
        console.print("     • 大小统计")

        console.print("\n  [cyan]3. 项目扫描[/cyan]")
        console.print("     • 自动查找Python文件")
        console.print("     • 批量代码分析")
        console.print("     • 项目质量评估")

        console.print("\n🔧 [bold]使用命令[/bold]")
        console.print("  [green]读取文件 [/green][文件路径]")
        console.print("    示例: 读取文件 C:/Projects/myapp/main.py")

        console.print("  [green]列出目录 [/green][目录路径]")
        console.print("    示例: 列出目录 C:/Projects")

        console.print("  [green]目录树 [/green][目录路径]")
        console.print("    示例: 目录树 C:/Projects")

        console.print("  [green]查找Python文件 [/green][起始路径]")
        console.print("    示例: 查找Python文件 C:/Projects")

        console.print("  [green]分析代码:[/green] [代码内容]")
        console.print("    示例: 分析代码: def test(): return 1")

        console.print("  [green]项目结构 [/green][类型]")
        console.print("    类型: flask, django, data_analysis, fastapi")
        console.print("    示例: 项目结构 flask")

        console.print("  [green]help[/green] - 显示此帮助")
        console.print("  [green]clear[/green] - 清除对话历史")
        console.print("  [green]exit[/green] - 退出程序\n")

        console.print("⚠️  [bold]安全限制[/bold]")
        console.print("  • 只能访问用户目录下的Projects、workspace等安全目录")
        console.print("  • 文件大小限制为2MB")
        console.print("  • 禁止访问系统目录和敏感位置")


if __name__ == "__main__":
    assistant = EnhancedPythonAssistant()
    asyncio.run(assistant.enhanced_run())