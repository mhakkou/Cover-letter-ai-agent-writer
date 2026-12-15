"""Tiny console logger to trace each step of the agent."""
import time

RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
CYAN = "\033[36m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
RED = "\033[31m"
MAGENTA = "\033[35m"

_start = time.time()


def _ts() -> str:
    return f"{DIM}[{time.time() - _start:6.1f}s]{RESET}"


def step(msg: str) -> None:
    """A major agent step."""
    print(f"\n{_ts()} {BOLD}{CYAN}▶ {msg}{RESET}")


def tool(msg: str) -> None:
    """A tool (file parser) call."""
    print(f"{_ts()}   {MAGENTA}🔧 {msg}{RESET}")


def llm(msg: str) -> None:
    """An LLM call."""
    print(f"{_ts()}   {YELLOW}🤖 {msg}{RESET}")


def info(msg: str) -> None:
    print(f"{_ts()}   {DIM}• {msg}{RESET}")


def ok(msg: str) -> None:
    print(f"{_ts()}   {GREEN}✔ {msg}{RESET}")


def warn(msg: str) -> None:
    print(f"{_ts()}   {RED}⚠ {msg}{RESET}")


def preview(text: str, limit: int = 200) -> str:
    text = " ".join(text.split())
    return text if len(text) <= limit else text[:limit] + "…"
