import ast
import inspect
from pathlib import Path
from typing import Dict, List, Any

import aiofiles


class CodeAnalyzer:
    """增强版代码分析工具类"""

    @staticmethod
    async def analyze_code_snippet(code: str) -> Dict[str, Any]:
        """分析代码片段"""
        analysis = {
            "issues": [],
            "suggestions": [],
            "complexity": "低",
            "readability": "良好",
            "security_concerns": [],
            "performance_tips": [],
            "function_count": 0,
            "class_count": 0,
            "import_count": 0
        }

        try:
            # 解析AST
            tree = ast.parse(code)

            # 统计信息
            functions = [node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]
            classes = [node for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]
            imports = [node for node in ast.walk(tree) if isinstance(node, (ast.Import, ast.ImportFrom))]

            analysis["function_count"] = len(functions)
            analysis["class_count"] = len(classes)
            analysis["import_count"] = len(imports)

            # 分析函数
            for func in functions:
                # 检查函数长度
                if len(func.body) > 20:
                    analysis["issues"].append(f"函数 '{func.name}' 可能过长（{len(func.body)}行）")
                    analysis["suggestions"].append(f"考虑将函数 '{func.name}' 拆分为更小的函数")

                # 检查参数数量
                if len(func.args.args) > 5:
                    analysis["issues"].append(f"函数 '{func.name}' 参数过多（{len(func.args.args)}个）")
                    analysis["suggestions"].append(f"考虑使用对象或字典来简化 '{func.name}' 的参数")

                # 检查文档字符串
                if not ast.get_docstring(func):
                    analysis["suggestions"].append(f"为函数 '{func.name}' 添加文档字符串")

            # 检查变量命名
            for node in ast.walk(tree):
                if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
                    var_name = node.id
                    if len(var_name) < 2:
                        analysis["issues"].append(f"变量命名过短: '{var_name}'")
                        analysis["suggestions"].append(f"为变量 '{var_name}' 使用更具描述性的名称")

                    # 检查命名约定
                    if var_name.lower() != var_name and '_' not in var_name:
                        analysis["suggestions"].append(f"变量 '{var_name}' 可能不符合Python命名约定")

            # 检查异常处理
            has_try_except = any(isinstance(node, ast.Try) for node in ast.walk(tree))
            if not has_try_except and functions:
                analysis["suggestions"].append("考虑添加异常处理来提高代码健壮性")

            # 检查导入风格
            for imp in imports:
                if isinstance(imp, ast.ImportFrom) and imp.module and imp.level == 0:
                    if any(alias.name == '*' for alias in imp.names):
                        analysis["issues"].append("发现通配符导入 (from module import *)")
                        analysis["suggestions"].append("避免使用通配符导入，明确指定需要导入的名称")

            # 评估复杂度
            total_nodes = len(list(ast.walk(tree)))
            if total_nodes > 50:
                analysis["complexity"] = "中"
            if total_nodes > 100:
                analysis["complexity"] = "高"
                analysis["suggestions"].append("代码复杂度较高，考虑进行重构")

            # 根据统计信息调整可读性评估
            if analysis["function_count"] > 10:
                analysis["readability"] = "中等"
            if analysis["function_count"] > 20:
                analysis["readability"] = "需要改进"

            return analysis

        except SyntaxError as e:
            return {"error": f"语法错误: {e}"}
        except Exception as e:
            return {"error": f"分析错误: {e}"}

    # ... 保持原有的 generate_project_structure 和 read_python_file 方法不变

    @staticmethod
    def generate_project_structure(project_type: str) -> Dict[str, str]:
        """生成项目结构建议"""
        structures = {
            "flask": {
                "description": "Flask Web应用标准结构",
                "structure": """
📁 my_flask_app/
├── 📁 app/
│   ├── __init__.py
│   ├── routes.py
│   ├── models.py
│   ├── forms.py
│   ├── 📁 templates/
│   │   ├── base.html
│   │   ├── index.html
│   │   └── error.html
│   └── 📁 static/
│       ├── 📁 css/
│       ├── 📁 js/
│       └── 📁 images/
├── config.py
├── requirements.txt
├── run.py
└── README.md
                """,
                "notes": "适合中小型Flask项目，清晰的模块分离"
            },
            "django": {
                "description": "Django Web应用标准结构",
                "structure": """
📁 my_django_project/
├── manage.py
├── 📁 project_name/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── 📁 apps/
├── 📁 app1/
│   ├── migrations/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── tests.py
│   ├── views.py
│   └── 📁 templates/
├── requirements.txt
└── README.md
                """,
                "notes": "Django标准项目结构，支持多个应用"
            },
            "data_analysis": {
                "description": "数据分析项目结构",
                "structure": """
📁 data_analysis_project/
├── 📁 data/
│   ├── 📁 raw/
│   ├── 📁 processed/
│   └── 📁 external/
├── 📁 notebooks/
│   ├── 01_data_exploration.ipynb
│   ├── 02_feature_engineering.ipynb
│   └── 03_model_training.ipynb
├── 📁 src/
│   ├── __init__.py
│   ├── data_processing.py
│   ├── analysis.py
│   ├── visualization.py
│   └── utils.py
├── 📁 models/
├── 📁 reports/
│   ├── figures/
│   └── presentation.md
├── requirements.txt
├── config.yaml
└── README.md
                """,
                "notes": "适合数据分析项目，清晰的数据流水线"
            },
            "fastapi": {
                "description": "FastAPI 项目结构",
                "structure": """
📁 fastapi_project/
├── 📁 app/
│   ├── __init__.py
│   ├── main.py
│   ├── 📁 api/
│   │   ├── __init__.py
│   │   ├── endpoints.py
│   │   └── dependencies.py
│   ├── 📁 core/
│   │   ├── config.py
│   │   └── security.py
│   ├── 📁 models/
│   ├── 📁 schemas/
│   └── 📁 services/
├── requirements.txt
├── Dockerfile
└── README.md
                """,
                "notes": "FastAPI推荐结构，支持异步处理"
            }
        }
        return structures.get(project_type.lower(), {})

    @staticmethod
    async def read_python_file(file_path: str) -> str:
        """读取Python文件内容"""
        try:
            async with aiofiles.open(file_path, 'r', encoding='utf-8') as f:
                content = await f.read()
            return content
        except Exception as e:
            return f"读取文件错误: {e}"