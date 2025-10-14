import os
import asyncio
from openai import AsyncOpenAI
from dotenv import load_dotenv
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.prompt import Prompt
import aiofiles
from pathlib import Path

# 加载环境变量
load_dotenv()

console = Console()


class PythonDevAssistant:
    def __init__(self):
        self.client = AsyncOpenAI(
            api_key=os.getenv("DEEPSEEK_API_KEY"),
            base_url=os.getenv("DEEPSEEK_BASE_URL")
        )
        self.conversation_history = []
        self.project_root = Path.home() / "Projects"

    async def chat(self, user_input):
        """与AI助手对话"""
        try:
            # 构建消息历史
            messages = [
                {
                    "role": "system",
                    "content": """你是一个专业的Python开发助手，具备以下专长：

🎯 核心能力：
1. 代码分析与优化建议
2. 项目架构设计指导  
3. 问题诊断和调试帮助
4. 学习路径和资源推荐
5. 技术概念详细解释

📝 回答要求：
- 使用清晰的中文回答
- 提供实用的代码示例
- 给出具体的实施步骤
- 对于复杂问题分点说明
- 重要的技术点要详细解释

💡 输出格式：
- 使用Markdown格式组织内容
- 代码块使用语法高亮
- 重要概念使用强调
- 步骤说明使用编号列表"""
                }
            ]

            # 添加上下文历史（保留最近6条消息）
            messages.extend(self.conversation_history[-6:])

            # 添加当前用户输入
            messages.append({"role": "user", "content": user_input})

            console.print("[yellow]🤔 AI思考中...[/yellow]")

            response = await self.client.chat.completions.create(
                model=os.getenv("DEEPSEEK_MODEL"),
                messages=messages,
                max_tokens=int(os.getenv("MAX_TOKENS", 2000)),
                temperature=float(os.getenv("TEMPERATURE", 0.7))
            )

            assistant_reply = response.choices[0].message.content

            # 更新对话历史
            self.conversation_history.extend([
                {"role": "user", "content": user_input},
                {"role": "assistant", "content": assistant_reply}
            ])

            # 限制历史记录长度
            if len(self.conversation_history) > 20:
                self.conversation_history = self.conversation_history[-20:]

            return assistant_reply

        except Exception as e:
            return f"❌ 发生错误: {str(e)}"

    async def run(self):
        """运行交互式聊天"""
        console.print(Panel.fit(
            "[bold green]🚀 Python AI开发助手[/bold green]",
            subtitle="输入 'help' 查看可用命令 | 输入 'exit' 退出"
        ))

        console.print("\n📋 [bold]可用命令:[/bold]")
        console.print("  • [cyan]直接提问[/cyan] - 获得AI助手的回答")
        console.print("  • [cyan]help[/cyan] - 显示帮助信息")
        console.print("  • [cyan]clear[/cyan] - 清除对话历史")
        console.print("  • [cyan]exit[/cyan] - 退出程序\n")

        while True:
            try:
                user_input = Prompt.ask("[bold blue]💬 你的问题[/bold blue]").strip()

                if user_input.lower() in ['退出', 'exit', 'quit']:
                    console.print("[green]👋 感谢使用，再见！[/green]")
                    break

                elif user_input.lower() == 'help':
                    console.print("\n📖 [bold]帮助信息:[/bold]")
                    console.print("  [cyan]代码分析[/cyan] - 提供代码进行审查和优化建议")
                    console.print("  [cyan]项目设计[/cyan] - 获取项目架构和结构建议")
                    console.print("  [cyan]问题调试[/cyan] - 描述问题获得解决方案")
                    console.print("  [cyan]学习指导[/cyan] - 获取学习路径和资源推荐\n")
                    continue

                elif user_input.lower() == 'clear':
                    self.conversation_history.clear()
                    console.print("[green]🗑️ 对话历史已清除[/green]")
                    continue

                if not user_input:
                    console.print("[red]⚠️ 输入不能为空[/red]")
                    continue

                response = await self.chat(user_input)

                # 使用Markdown格式输出
                console.print(Markdown(response))
                console.print()  # 空行

            except KeyboardInterrupt:
                console.print("\n\n[red]⏹️ 对话被中断[/red]")
                break
            except Exception as e:
                console.print(f"[red]❌ 错误: {e}[/red]")


if __name__ == "__main__":
    assistant = PythonDevAssistant()
    asyncio.run(assistant.run())