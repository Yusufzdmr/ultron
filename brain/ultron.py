import anthropic

from skills import apps, files, system, web


TOOL_SCHEMAS = [
    {
        "name": "open_application",
        "description": "Open an application on the computer (chrome, notepad, spotify, calculator, etc.).",
        "input_schema": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "Name of the application to open."}
            },
            "required": ["name"],
        },
    },
    {
        "name": "get_current_time",
        "description": "Get the current date and time.",
        "input_schema": {"type": "object", "properties": {}},
    },
    {
        "name": "set_volume",
        "description": "Set system master volume to a value between 0 and 100.",
        "input_schema": {
            "type": "object",
            "properties": {
                "level": {"type": "integer", "minimum": 0, "maximum": 100}
            },
            "required": ["level"],
        },
    },
    {
        "name": "lock_screen",
        "description": "Lock the computer screen.",
        "input_schema": {"type": "object", "properties": {}},
    },
    {
        "name": "take_screenshot",
        "description": "Take a screenshot and save it to a file.",
        "input_schema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Optional file path to save to."}
            },
        },
    },
    {
        "name": "read_file",
        "description": "Read a text file and return its contents.",
        "input_schema": {
            "type": "object",
            "properties": {"path": {"type": "string"}},
            "required": ["path"],
        },
    },
    {
        "name": "write_file",
        "description": "Write content to a file (overwrites existing file).",
        "input_schema": {
            "type": "object",
            "properties": {
                "path": {"type": "string"},
                "content": {"type": "string"},
            },
            "required": ["path", "content"],
        },
    },
    {
        "name": "list_directory",
        "description": "List files and folders in a directory.",
        "input_schema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Directory path (default: current directory)."}
            },
        },
    },
    {
        "name": "open_url",
        "description": "Open a URL in the default web browser.",
        "input_schema": {
            "type": "object",
            "properties": {"url": {"type": "string"}},
            "required": ["url"],
        },
    },
    {
        "name": "run_shell_command",
        "description": "Run a Windows shell command. ONLY use after the user has confirmed.",
        "input_schema": {
            "type": "object",
            "properties": {"command": {"type": "string"}},
            "required": ["command"],
        },
    },
]


TOOL_HANDLERS = {
    "open_application": lambda i: apps.open_application(i["name"]),
    "get_current_time": lambda i: system.get_current_time(),
    "set_volume": lambda i: system.set_volume(i["level"]),
    "lock_screen": lambda i: system.lock_screen(),
    "take_screenshot": lambda i: system.take_screenshot(i.get("path", "screenshot.png")),
    "read_file": lambda i: files.read_file(i["path"]),
    "write_file": lambda i: files.write_file(i["path"], i["content"]),
    "list_directory": lambda i: files.list_directory(i.get("path", ".")),
    "open_url": lambda i: web.open_url(i["url"]),
    "run_shell_command": lambda i: system.run_shell_command(i["command"]),
}


class Ultron:
    def __init__(
        self,
        api_key: str,
        model: str,
        system_prompt: str,
        effort: str = "low",
        max_tokens: int = 2048,
        max_history_turns: int = 20,
        bus=None,
    ):
        self.client = anthropic.Anthropic(api_key=api_key)
        self.model = model
        self.system_prompt = system_prompt
        self.effort = effort
        self.max_tokens = max_tokens
        self.max_history_turns = max_history_turns
        self.bus = bus
        self.history: list[dict] = []
        self.tools = TOOL_SCHEMAS + [
            {"type": "web_search_20260209", "name": "web_search"},
        ]

    def _emit(self, event_type: str, **data):
        if self.bus is not None:
            self.bus.emit(event_type, **data)

    def _execute_tool(self, name: str, tool_input: dict) -> str:
        handler = TOOL_HANDLERS.get(name)
        if not handler:
            return f"Unknown tool: {name}"
        self._emit("tool_call", name=name, input=tool_input)
        try:
            result = handler(tool_input)
            print(f"[Tool] {name}({tool_input}) -> {str(result)[:120]}")
            self._emit("tool_result", name=name, result=str(result)[:500])
            return str(result)
        except Exception as e:
            err = f"Tool execution error: {e}"
            print(f"[Tool ERR] {err}")
            self._emit("tool_result", name=name, result=err, error=True)
            return err

    def _trim_history(self):
        if len(self.history) > self.max_history_turns * 2:
            self.history = self.history[-self.max_history_turns * 2 :]

    def ask(self, user_input: str) -> str:
        self.history.append({"role": "user", "content": user_input})
        self._emit("state", state="thinking")

        max_iterations = 8
        last_response = None

        for _ in range(max_iterations):
            response = self.client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                system=[
                    {
                        "type": "text",
                        "text": self.system_prompt,
                        "cache_control": {"type": "ephemeral"},
                    }
                ],
                output_config={"effort": self.effort},
                tools=self.tools,
                messages=self.history,
            )
            last_response = response
            self.history.append({"role": "assistant", "content": response.content})

            if response.stop_reason == "end_turn":
                break

            if response.stop_reason == "pause_turn":
                continue

            if response.stop_reason == "tool_use":
                tool_results = []
                for block in response.content:
                    if block.type == "tool_use":
                        result = self._execute_tool(block.name, block.input)
                        tool_results.append(
                            {
                                "type": "tool_result",
                                "tool_use_id": block.id,
                                "content": result,
                            }
                        )
                if tool_results:
                    self.history.append({"role": "user", "content": tool_results})
                continue

            break

        self._trim_history()

        if last_response is None:
            return "Something went wrong."
        text_blocks = [b.text for b in last_response.content if getattr(b, "type", None) == "text"]
        return "\n".join(text_blocks).strip() or "Got it."
