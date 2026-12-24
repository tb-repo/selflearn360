from pathlib import Path
import json
import sys
import typer
from rich.console import Console
from rich.panel import Panel

from .config import load_settings
from .llm import LiteLLMAdapter
from .prompts import CORE_POLICY, DISCOVERY_TASK
from .safety import assess
from .workspace import append_session, create_subject, recent_context, slugify
from .steering import install_steering
from .mcp_config import install_mcp_configs
from .integration import ContextExchangeService

app = typer.Typer(no_args_is_help=True, help="AI-agnostic Personal Learning Framework")
console = Console()


def _adapter():
    settings = load_settings()
    return settings, LiteLLMAdapter(settings.model)


@app.command()
def start(topic: str = typer.Argument(..., help="Topic or skill to learn")):
    """Create a subject workspace and begin learner discovery."""
    settings, adapter = _adapter()
    decision = assess(topic)
    if decision.status == "block":
        console.print(Panel(f"[bold red]Learning request blocked[/bold red]\n{decision.reason}\n\nSafe alternative: {decision.safe_alternative}"))
        raise typer.Exit(code=2)
    try:
        subject_path = create_subject(settings.workspace, topic)
    except FileExistsError as exc:
        console.print(f"[yellow]{exc}[/yellow]\nUse `aiplf chat {slugify(topic)} ...` to continue the existing workspace.")
        raise typer.Exit(code=1)
    safety_note = "" if decision.status == "allow" else f"\n\nSAFETY SCOPE: {decision.reason} {decision.safe_alternative}"
    prompt = f"Topic: {topic}\n{ safety_note }\nWorkspace context:\n{recent_context(subject_path)}\n\nTask: {DISCOVERY_TASK}"
    answer = adapter.complete(CORE_POLICY, prompt)
    append_session(subject_path, f"Start learning: {topic}", answer)
    console.print(Panel(answer, title=f"AIPLF · {topic}"))
    console.print(f"\n[green]Workspace created:[/green] {subject_path}")


@app.command()
def chat(subject: str, message: str):
    """Continue a learning conversation in an existing subject workspace."""
    settings, adapter = _adapter()
    path = settings.workspace / slugify(subject)
    if not path.is_dir():
        console.print(f"[red]Subject workspace not found:[/red] {path}")
        raise typer.Exit(code=1)
    decision = assess(message)
    if decision.status == "block":
        answer = f"I can't help with that operational request. {decision.reason}\n\nA safe direction: {decision.safe_alternative}"
    else:
        context = recent_context(path)
        safety_note = "" if decision.status == "allow" else f"\n\nSAFETY SCOPE: {decision.reason} {decision.safe_alternative}"
        prompt = f"SUBJECT WORKSPACE CONTEXT:\n{context}\n\nLEARNER MESSAGE:\n{message}{safety_note}\n\nRespond as the learning agent. If the curriculum is not approved, continue discovery or present a draft for approval."
        answer = adapter.complete(CORE_POLICY, prompt)
    transcript = append_session(path, message, answer)
    console.print(Panel(answer, title=f"AIPLF · {subject}"))
    console.print(f"[dim]Session saved: {transcript}[/dim]")


@app.command()
def status(subject: str):
    """Show the current curriculum and progress snapshot."""
    settings = load_settings()
    path = settings.workspace / slugify(subject)
    if not path.is_dir():
        console.print(f"[red]Subject workspace not found:[/red] {path}")
        raise typer.Exit(code=1)
    for name in ("CURRICULUM.md", "PROGRESS.md"):
        console.print(Panel((path / name).read_text(encoding="utf-8"), title=name))


@app.command()
def design(subject: str):
    """Generate a curriculum draft from the discovery conversation."""
    settings, adapter = _adapter()
    path = settings.workspace / slugify(subject)
    if not path.is_dir():
        console.print(f"[red]Subject workspace not found:[/red] {path}")
        raise typer.Exit(code=1)
    context = recent_context(path, max_chars=24000)
    task = f"""Using the learner discovery evidence in the workspace, decide whether enough information exists to draft a useful curriculum.
If key information is missing, return exactly `DISCOVERY_REQUIRED:` followed by one concise, high-value question. Do not invent learner details.
If sufficient, return a complete Markdown curriculum draft with: purpose and observable outcomes; learner starting point; scope and exclusions; prerequisites; diagnostic findings; learning design; a progressive curriculum map; module outcomes, practice, deliverables and assessment criteria; progression gates; project/capstone; source plan; risks and assumptions; and approval status marked DRAFT.
Do not claim research sources have been verified. Include a source plan, not fabricated citations.

SUBJECT: {subject}
WORKSPACE RECORDS:
{context}"""
    answer = adapter.complete(CORE_POLICY, task)
    if answer.startswith("DISCOVERY_REQUIRED:"):
        console.print(Panel(answer.removeprefix("DISCOVERY_REQUIRED:").strip(), title="More discovery needed"))
        return
    draft = path / "CURRICULUM_DRAFT.md"
    draft.write_text(answer + "\n", encoding="utf-8")
    console.print(Panel(f"Curriculum draft generated: {draft}\nReview it, then run `aiplf approve {slugify(subject)}` to make it active.", title="Draft ready"))


@app.command()
def approve(subject: str):
    """Approve a reviewed curriculum draft and make it the active curriculum."""
    settings = load_settings()
    path = settings.workspace / slugify(subject)
    draft = path / "CURRICULUM_DRAFT.md"
    if not draft.exists():
        console.print(f"[red]No curriculum draft found:[/red] {draft}")
        raise typer.Exit(code=1)
    if not typer.confirm("Have you reviewed the draft and do you approve its goal, scope, sequence and assessment standards?"):
        console.print("Approval cancelled; the draft was left unchanged.")
        raise typer.Exit(code=1)
    content = draft.read_text(encoding="utf-8")
    content = content.replace("**Status:** DRAFT", "**Status:** Approved", 1)
    (path / "CURRICULUM.md").write_text(content, encoding="utf-8")
    draft.unlink()
    progress_file = path / "PROGRESS.md"
    progress = progress_file.read_text(encoding="utf-8")
    progress = progress.replace("**Programme status:** Discovery", "**Programme status:** Active", 1)
    progress = progress.replace("**Curriculum approval:** Pending", "**Curriculum approval:** Approved by learner", 1)
    progress += "\n\n## Curriculum approval\n\n- **Status:** Approved by learner through the AIPLF CLI.\n"
    progress_file.write_text(progress, encoding="utf-8")
    console.print(f"[green]Curriculum approved and activated:[/green] {path / 'CURRICULUM.md'}")


@app.command()
def checkpoint(subject: str, summary: str = typer.Argument(..., help="Brief factual summary of the session and learner evidence")):
    """Append a learner-supplied session checkpoint without inventing competence."""
    settings = load_settings()
    path = settings.workspace / slugify(subject)
    if not path.is_dir():
        console.print(f"[red]Subject workspace not found:[/red] {path}")
        raise typer.Exit(code=1)
    decision = assess(summary)
    if decision.status == "block":
        console.print(Panel(f"Checkpoint rejected by safety policy. {decision.reason}", title="Safety gate"))
        raise typer.Exit(code=2)
    from datetime import datetime, timezone
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    entry = f"\n\n## Checkpoint — {stamp}\n\n- **Learner-supplied session summary:** {summary}\n- **Evidence handling:** This is a learner-supplied note, not independently verified evidence. No competency status is changed by this command.\n- **Next action:** Review the note during the next learning session.\n"
    progress_file = path / "PROGRESS.md"
    progress_file.write_text(progress_file.read_text(encoding="utf-8") + entry, encoding="utf-8")
    console.print(f"[green]Checkpoint appended:[/green] {progress_file}")


@app.command()
def list_subjects():
    """List existing subject workspaces."""
    root = load_settings().workspace
    if not root.exists():
        console.print("No subject workspaces yet.")
        return
    subjects = sorted(p.name for p in root.iterdir() if p.is_dir())
    if not subjects:
        console.print("No subject workspaces yet.")
    else:
        for item in subjects:
            console.print(f"• {item}")


@app.command("install-steering")
def install_steering_command(
    target: Path = typer.Option(Path("."), "--target", "-t", help="Project/repository directory where steering files should be installed"),
    platform: list[str] = typer.Option(["all"], "--platform", "-p", help="One or more: all, codex, claude, gemini, copilot, cursor, kiro"),
    force: bool = typer.Option(False, "--force", help="Overwrite existing steering files (review/backup first)"),
):
    """Install AIPLF instructions for IDE agents; chat-app setup guides are also generated."""
    try:
        written = install_steering(target, platform, force=force)
    except ValueError as exc:
        console.print(f"[red]{exc}[/red]")
        raise typer.Exit(code=2)
    console.print(Panel(f"Installed {len(written)} AIPLF steering file(s) under {target.resolve()}\n\n" + "\n".join(str(p) for p in written), title="AIPLF steering installed"))
    console.print("[dim]ChatGPT/Claude/Gemini chat setup instructions are in integrations/chat/. See docs/PLATFORM_INTEGRATIONS.md.[/dim]")


@app.command("install-mcp")
def install_mcp_command(
    target: Path = typer.Option(Path("."), "--target", "-t", help="Project/repository directory where MCP client configs should be installed"),
    client: list[str] = typer.Option(["all"], "--client", "-c", help="One or more: all, claude, cursor, gemini, copilot, kiro, codex"),
    python_executable: str = typer.Option(sys.executable, "--python", help="Python executable in the environment where SelfLearn360 is installed"),
    workspace: Path | None = typer.Option(None, "--workspace", help="Learner data directory (default: <target>/.selflearn360/subjects)"),
    force: bool = typer.Option(False, "--force", help="Replace only an existing SelfLearn360 server entry; preserve other servers"),
):
    """Merge SelfLearn360's local stdio MCP server into native client configuration files."""
    try:
        written = install_mcp_configs(
            target, client, python_executable=python_executable,
            workspace=workspace, force=force,
        )
    except (ValueError, OSError) as exc:
        console.print(f"[red]MCP configuration was not completed:[/red] {exc}")
        raise typer.Exit(code=2)
    console.print(Panel(
        f"Updated {len(written)} file(s) under {target.resolve()}\n\n"
        + ("\n".join(str(p) for p in written) if written else "All selected client entries were already current."),
        title="SelfLearn360 MCP configuration",
    ))
    console.print("[yellow]Restart or reload the selected AI clients, then verify that SelfLearn360 tools are listed. "
                  "The installer does not install Python or the SelfLearn360 package in another environment.[/yellow]")


@app.command("context-export")
def context_export(
    subject: str,
    output: Path | None = typer.Option(None, "--output", "-o", help="Output JSON package path"),
):
    """Export a portable learner context package for a chat-only AI assistant."""
    settings = load_settings()
    service = ContextExchangeService(settings.workspace)
    try:
        result = service.export_context(subject)
    except ValueError as exc:
        console.print(f"[red]Context export failed:[/red] {exc}")
        raise typer.Exit(code=1)
    target = output or (settings.workspace.parent / "exports" / f"selflearn360-context-{slugify(subject)}.json")
    target = target.expanduser().resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(result["package"], indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    console.print(f"[green]Portable context exported:[/green] {target}")


@app.command("context-import")
def context_import(
    subject: str,
    input_file: Path = typer.Option(..., "--input", "-i", exists=True, dir_okay=False, readable=True, help="Portable learner context JSON file"),
):
    """Validate and queue a portable context package for learner review."""
    service = ContextExchangeService(load_settings().workspace)
    try:
        package = json.loads(input_file.read_text(encoding="utf-8"))
        result = service.import_context(subject, package)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        console.print(f"[red]Context import failed:[/red] {exc}")
        raise typer.Exit(code=1)
    console.print(Panel(json.dumps(result, indent=2, ensure_ascii=False), title="Context import"))


@app.command("context-imports")
def context_imports(subject: str):
    """List portable context packages awaiting learner review."""
    service = ContextExchangeService(load_settings().workspace)
    try:
        result = service.list_imports(subject)
    except ValueError as exc:
        console.print(f"[red]Unable to list context imports:[/red] {exc}")
        raise typer.Exit(code=1)
    console.print(Panel(json.dumps(result, indent=2, ensure_ascii=False), title="Pending context imports"))


@app.command("context-apply")
def context_apply(
    subject: str,
    import_id: str,
    approve: bool = typer.Option(False, "--approve", help="Explicitly approve applying the imported updates"),
):
    """Apply a reviewed portable context import; requires the explicit --approve flag."""
    service = ContextExchangeService(load_settings().workspace)
    try:
        result = service.apply_import(subject, import_id, learner_approved=approve)
    except ValueError as exc:
        console.print(f"[red]Context application failed:[/red] {exc}")
        raise typer.Exit(code=1)
    console.print(Panel(json.dumps(result, indent=2, ensure_ascii=False), title="Context import application"))


if __name__ == "__main__":
    app()
