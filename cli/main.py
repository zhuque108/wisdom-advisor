"""
CLI主入口 - 增强版
Rich美化终端输出、流式响应、交互式命令补全
"""
import typer
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.table import Table
from rich.markdown import Markdown
from rich.live import Live
from rich.spinner import Spinner
import questionary
from typing import Optional
from datetime import datetime
import json

from config.settings import settings
from config.llm_config import get_available_models, get_model_config, get_active_model_config
from core.advisor import WisdomAdvisor
from core.role_manager import AdvisorRole, ROLE_PROFILES
from utils.logger import logger

app = typer.Typer()
console = Console()


@app.command()
def chat(
    user_id: Optional[str] = typer.Option(None, "--user", "-u", help="用户ID"),
    model: Optional[str] = typer.Option(None, "--model", "-m", help="模型名称")
):
    """启动交互式对话"""
    
    # 欢迎信息
    console.print(Panel.fit(
        "[bold cyan]智囊团AI助手[/bold cyan]\n"
        "[dim]你的个人决策顾问，具备长期记忆和多维度思维[/dim]\n\n"
        "[yellow]命令:[/yellow] help | profile | history | roles | stats | export | quit",
        border_style="cyan",
        title="Welcome",
        title_align="left"
    ))
    
    # 获取模型配置
    active_config = get_active_model_config()
    
    # 检查API Key
    provider_config = settings.get_active_provider_config()
    if not provider_config.get("api_key"):
        console.print("[red][X] 错误: 未检测到可用的API密钥，请检查.env配置[/red]")
        return
    
    # 使用配置的模型（优先命令行参数，否则用配置）
    selected_model = model or settings.DEFAULT_MODEL
    
    # 显示模型信息
    provider_name = active_config.provider.value if hasattr(active_config.provider, 'value') else active_config.provider
    console.print(f"[dim]提供商: {provider_name} | 模型: {selected_model}[/dim]")
    
    # 初始化顾问
    user = user_id or settings.DEFAULT_USER_ID
    console.print(f"\n[dim]正在初始化...[/dim]")
    
    try:
        advisor = WisdomAdvisor(user_id=user, model_key=selected_model)
    except Exception as e:
        console.print(f"[red]初始化失败: {e}[/red]")
        return
    
    # 显示用户信息
    profile = advisor.get_user_profile()
    if profile:
        console.print("[green][OK] 已加载用户画像[/green]")
    else:
        console.print("[yellow][*] 新用户，让我们开始交流吧！[/yellow]")
    
    # 主对话循环
    console.print(f"\n[bold]开始对话[/bold] [dim](输入 help 查看命令)[/dim]\n")
    
    while True:
        try:
            user_input = Prompt.ask("[bold green]你[/bold green]")
            
            if not user_input.strip():
                continue
            
            # 命令处理
            cmd = user_input.lower().strip()
            
            if cmd in ['quit', 'exit', 'q']:
                console.print("\n[yellow]感谢使用智囊团助手，再见！[/yellow]")
                break
            
            elif cmd == 'help':
                show_help()
                continue
            
            elif cmd == 'profile':
                show_profile(advisor)
                continue
            
            elif cmd == 'history':
                show_history(advisor)
                continue
            
            elif cmd == 'roles':
                show_roles(advisor)
                continue
            
            elif cmd == 'stats':
                show_stats(advisor)
                continue
            
            elif cmd == 'export':
                export_data(advisor)
                continue
            
            elif cmd == 'clear':
                advisor.clear_conversation()
                console.print("[dim][OK] 对话历史已清空[/dim]\n")
                continue
            
            elif cmd.startswith('role '):
                role_name = user_input.split(' ', 1)[1]
                result = advisor.switch_role(role_name)
                console.print(f"[cyan]{result}[/cyan]\n")
                continue
            
            elif cmd.startswith('analyze '):
                question = user_input.split(' ', 1)[1]
                run_analysis(advisor, question)
                continue
            
            elif cmd.startswith('multi '):
                question = user_input.split(' ', 1)[1]
                run_multi_analysis(advisor, question)
                continue
            
            elif cmd.startswith('feedback '):
                parts = user_input.split(' ', 1)
                if len(parts) > 1:
                    advisor.provide_feedback(parts[1])
                    console.print("[dim][OK] 已记录反馈[/dim]\n")
                continue
            
            # 正常对话
            if settings.CLI_ENABLE_STREAM_OUTPUT:
                # 流式输出
                console.print()
                with console.status("[cyan]思考中...[/cyan]", spinner="dots"):
                    pass
                
                response_text = ""
                for chunk in advisor.chat_stream(user_input):
                    console.print(chunk, end="")
                    response_text += chunk
                console.print("\n")
            else:
                # 普通输出
                with console.status("[cyan]思考中...[/cyan]"):
                    response = advisor.chat(user_input)
                console.print(f"\n[bold blue]智囊团[/bold blue]: {response}\n")
        
        except KeyboardInterrupt:
            console.print("\n[yellow]已中断[/yellow]")
            break
        
        except Exception as e:
            console.print(f"[red]错误: {e}[/red]")
            logger.error(f"对话错误: {e}")
    
    # 清理
    advisor.close()


@app.command()
def analyze(
    question: str = typer.Argument(..., help="决策问题"),
    user_id: Optional[str] = typer.Option(None, "--user", "-u", help="用户ID"),
    model: Optional[str] = typer.Option(None, "--model", "-m", help="模型名称")
):
    """决策分析"""
    user = user_id or settings.DEFAULT_USER_ID
    available = get_available_models()
    
    if not available:
        console.print("[red][X] 无可用模型[/red]")
        return
    
    selected = model or available[0]
    
    with console.status("[cyan]分析中...[/cyan]"):
        advisor = WisdomAdvisor(user_id=user, model_key=selected)
        result = advisor.analyze_decision(question)
        advisor.close()
    
    # 显示结果
    console.print(Panel(
        f"[bold]决策类型:[/bold] {result['decision_type']}\n"
        f"[bold]复杂度:[/bold] {result['complexity']}",
        title="[决策分析结果]",
        border_style="blue"
    ))
    
    if result.get('frameworks'):
        console.print("\n[bold]推荐思维框架:[/bold]")
        for fw in result['frameworks'][:3]:
            console.print(f"  • {fw['name']}: {fw['description']}")


@app.command()
def profile(
    user_id: Optional[str] = typer.Option(None, "--user", "-u", help="用户ID"),
    edit: bool = typer.Option(False, "--edit", "-e", help="编辑模式")
):
    """查看/编辑用户画像"""
    user = user_id or settings.DEFAULT_USER_ID
    advisor = WisdomAdvisor(user_id=user)
    
    if edit:
        # 交互式编辑
        console.print("[cyan]编辑用户画像（留空保持不变）[/cyan]\n")
        
        current = advisor.get_user_profile() or {}
        
        occupation = Prompt.ask("职业", default=current.get("occupation", ""))
        values = Prompt.ask("价值观（逗号分隔）", default=",".join(current.get("values", [])))
        
        updates = {}
        if occupation:
            updates["occupation"] = occupation
        if values:
            updates["values"] = [v.strip() for v in values.split(",")]
        
        if updates:
            advisor.update_user_profile(updates)
            console.print("[green][OK] 用户画像已更新[/green]")
    else:
        show_profile(advisor)
    
    advisor.close()


@app.command()
def history(
    user_id: Optional[str] = typer.Option(None, "--user", "-u", help="用户ID"),
    limit: int = typer.Option(10, "--limit", "-l", help="显示数量"),
    export: Optional[str] = typer.Option(None, "--output", "-o", help="导出文件")
):
    """查看决策历史"""
    user = user_id or settings.DEFAULT_USER_ID
    advisor = WisdomAdvisor(user_id=user)
    
    history_data = advisor.get_decision_history(limit)
    
    if export:
        with open(export, 'w', encoding='utf-8') as f:
            json.dump(history_data, f, ensure_ascii=False, indent=2)
        console.print(f"[green][OK] 已导出到 {export}[/green]")
    else:
        show_history(advisor, limit)
    
    advisor.close()


@app.command()
def stats(
    user_id: Optional[str] = typer.Option(None, "--user", "-u", help="用户ID")
):
    """查看统计信息"""
    user = user_id or settings.DEFAULT_USER_ID
    advisor = WisdomAdvisor(user_id=user)
    show_stats(advisor)
    advisor.close()


@app.command()
def export(
    user_id: Optional[str] = typer.Option(None, "--user", "-u", help="用户ID"),
    output: str = typer.Option("export.json", "--output", "-o", help="输出文件")
):
    """导出记忆数据"""
    user = user_id or settings.DEFAULT_USER_ID
    advisor = WisdomAdvisor(user_id=user)
    
    console.print("[cyan]正在导出记忆数据...[/cyan]")
    
    data = advisor.export_memories()
    
    with open(output, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    console.print(f"[green][OK] 已导出到 {output}[/green]")
    advisor.close()


@app.command()
def models():
    """列出可用模型"""
    available = get_available_models()
    
    if not available:
        console.print("[yellow]无可用模型，请检查API密钥配置[/yellow]")
        return
    
    table = Table(title="可用模型")
    table.add_column("模型", style="cyan")
    table.add_column("提供商", style="green")
    table.add_column("层级", style="yellow")
    table.add_column("上下文", style="dim")
    
    for model_key in available:
        config = get_model_config(model_key)
        if config:
            table.add_row(
                model_key,
                config.provider.value,
                config.model_tier.value,
                f"{config.context_window} tokens"
            )
    
    console.print(table)


# ==================== 辅助函数 ====================

def show_help():
    """显示帮助信息"""
    console.print("\n[bold]可用命令:[/bold]")
    
    commands = [
        ("help", "显示帮助"),
        ("profile", "查看用户画像"),
        ("history", "查看决策历史"),
        ("roles", "查看可用角色"),
        ("stats", "查看统计信息"),
        ("export", "导出记忆数据"),
        ("clear", "清空对话历史"),
        ("role <角色>", "切换角色视角"),
        ("analyze <问题>", "决策分析"),
        ("multi <问题>", "多视角分析"),
        ("feedback <类型>", "提供反馈 (positive/negative)"),
        ("quit/exit/q", "退出程序")
    ]
    
    table = Table(show_header=False)
    table.add_column("命令", style="cyan")
    table.add_column("说明", style="dim")
    
    for cmd, desc in commands:
        table.add_row(cmd, desc)
    
    console.print(table)
    console.print()


def show_profile(advisor: WisdomAdvisor):
    """显示用户画像"""
    profile = advisor.get_user_profile()
    
    if not profile:
        console.print("[yellow]用户画像尚未建立[/yellow]\n")
        return
    
    console.print("\n[bold cyan][用户画像][/bold cyan]")
    
    table = Table(show_header=False)
    table.add_column("属性", style="cyan")
    table.add_column("值", style="white")
    
    # 基本信息
    if profile.get("occupation"):
        table.add_row("职业", profile["occupation"])
    if profile.get("age"):
        table.add_row("年龄段", f"{profile['age']}岁左右")
    
    # 核心特质
    if profile.get("values"):
        table.add_row("价值观", ", ".join(profile["values"][:5]))
    
    if profile.get("decision_style"):
        style_names = {
            "analytical": "理性分析型",
            "intuitive": "直觉判断型",
            "collaborative": "协商讨论型",
            "directive": "果断决策型"
        }
        table.add_row("决策风格", style_names.get(profile["decision_style"], profile["decision_style"]))
    
    # 风险偏好
    risk = profile.get("risk_tolerance", 0.5)
    if risk > 0.7:
        table.add_row("风险偏好", "较高")
    elif risk < 0.3:
        table.add_row("风险偏好", "较低")
    else:
        table.add_row("风险偏好", "中等")
    
    # 目标
    if profile.get("short_term_goals"):
        table.add_row("近期目标", profile["short_term_goals"][0])
    if profile.get("long_term_goals"):
        table.add_row("长期目标", ", ".join(profile["long_term_goals"][:3]))
    
    console.print(table)
    console.print()


def show_history(advisor: WisdomAdvisor, limit: int = 10):
    """显示决策历史"""
    history_data = advisor.get_decision_history(limit)
    
    if not history_data:
        console.print("[yellow]暂无决策历史[/yellow]\n")
        return
    
    console.print(f"\n[bold cyan][决策历史] (最近{len(history_data)}条)[/bold cyan]")
    
    table = Table()
    table.add_column("时间", style="dim", width=12)
    table.add_column("决策", style="white", width=40)
    table.add_column("类型", style="cyan", width=10)
    
    for record in history_data:
        timestamp = record.get("timestamp", record.get("created_at", ""))[:10]
        decision = record.get("title", record.get("decision", "无标题"))[:40]
        dtype = record.get("type", "general")
        table.add_row(timestamp, decision, dtype)
    
    console.print(table)
    console.print()


def show_roles(advisor: WisdomAdvisor):
    """显示可用角色"""
    roles = advisor.get_all_roles()
    
    console.print("\n[bold cyan][智囊团角色][/bold cyan]")
    
    table = Table()
    table.add_column("角色", style="cyan")
    table.add_column("名称", style="white")
    table.add_column("描述", style="dim")
    table.add_column("思维模型", style="yellow")
    
    for role in roles:
        models = ", ".join(role["thinking_models"][:2])
        table.add_row(
            role["role"],
            role["name"],
            role["description"][:25],
            models
        )
    
    console.print(table)
    
    current = advisor.get_current_role()
    if current:
        console.print(f"\n[dim]当前角色: {current}[/dim]")
    console.print()


def show_stats(advisor: WisdomAdvisor):
    """显示统计信息"""
    stats = advisor.get_statistics()
    
    console.print("\n[bold cyan][统计信息][/bold cyan]")
    
    table = Table(show_header=False)
    table.add_column("指标", style="cyan")
    table.add_column("值", style="white")
    
    table.add_row("用户ID", stats.get("user_id", ""))
    table.add_row("后端", stats.get("backend", ""))
    table.add_row("决策记录", str(stats.get("total_decisions", 0)))
    table.add_row("洞见数量", str(stats.get("total_insights", 0)))
    table.add_row("知识节点", str(stats.get("knowledge_nodes", 0)))
    table.add_row("知识关系", str(stats.get("knowledge_edges", 0)))
    table.add_row("对话轮数", str(stats.get("conversation_turns", 0)))
    
    current_role = stats.get("current_role")
    if current_role:
        table.add_row("当前角色", current_role)
    
    # Token使用
    token_stats = stats.get("token_usage", {})
    if token_stats.get("total_requests"):
        table.add_row("API调用次数", str(token_stats["total_requests"]))
        table.add_row("总Token数", str(token_stats["total_tokens"]))
        table.add_row("估算成本", f"${token_stats['total_cost']:.4f}")
    
    console.print(table)
    console.print()


def run_analysis(advisor: WisdomAdvisor, question: str):
    """运行决策分析"""
    with console.status("[cyan]分析中...[/cyan]"):
        result = advisor.analyze_decision(question)
    
    console.print("\n[bold blue][决策分析结果][/bold blue]")
    console.print(f"[cyan]类型:[/cyan] {result['decision_type']}")
    console.print(f"[cyan]复杂度:[/cyan] {result['complexity']}")
    
    if result.get('summary'):
        console.print(f"\n[bold]摘要:[/bold]")
        console.print(result['summary'].get('key_insights', ['无'])[0])
    
    console.print()


def run_multi_analysis(advisor: WisdomAdvisor, question: str):
    """运行多视角分析"""
    with console.status("[cyan]多视角分析中...[/cyan]"):
        result = advisor.multi_perspective_analysis(question)
    
    console.print("\n[bold blue][多视角分析][/bold blue]")
    
    perspectives = result.get("perspectives", {})
    for role, analysis in perspectives.items():
        console.print(f"\n[cyan]【{role}】[/cyan]")
        console.print(analysis[:300] + "..." if len(analysis) > 300 else analysis)
    
    console.print()


def export_data(advisor: WisdomAdvisor):
    """导出数据"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"export_{timestamp}.json"
    
    data = advisor.export_memories()
    
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    console.print(f"[green][OK] 已导出到 {filename}[/green]\n")


if __name__ == "__main__":
    app()
