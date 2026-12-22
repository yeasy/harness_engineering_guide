"""Parser for API responses: extracts text, tool calls, and thinking blocks into structured content."""

import json
from dataclasses import dataclass
from typing import Any, List, Optional, Union


@dataclass
class TextBlock:
    type: str = "text"
    text: str = ""


@dataclass
class ToolUseBlock:
    type: str = "tool_use"
    id: str = ""
    name: str = ""
    input: Optional[dict[str, Any]] = None


@dataclass
class ThinkingBlock:
    type: str = "thinking"
    thinking: str = ""
    signature: str = ""  # 回传思考块时须原样附上


def parse_tool_arguments(tool_name: str, arguments: Any) -> dict[str, Any]:
    """解析工具参数；残缺或不是对象时报错，不能当作空参数执行"""
    if isinstance(arguments, str):
        try:
            arguments = json.loads(arguments)
        except json.JSONDecodeError as error:
            raise ValueError(f"Invalid JSON arguments for tool {tool_name!r}") from error
    if not isinstance(arguments, dict):
        raise ValueError(f"Arguments for tool {tool_name!r} must be a JSON object")
    return arguments


ContentBlock = Union[TextBlock, ToolUseBlock, ThinkingBlock]


@dataclass
class ParsedMessage:
    content_blocks: List[ContentBlock]
    stop_reason: str
    tokens_used: int

    def text_content(self) -> str:
        texts = [b.text for b in self.content_blocks if isinstance(b, TextBlock)]
        return "".join(texts)

    def tool_calls(self) -> List[ToolUseBlock]:
        return [b for b in self.content_blocks if isinstance(b, ToolUseBlock)]


class ResponseParser:
    @staticmethod
    def _count_usage_tokens(usage: dict) -> int:
        return sum(
            int(usage.get(field, 0) or 0)
            for field in (
                "input_tokens",
                "cache_creation_input_tokens",
                "cache_read_input_tokens",
                "output_tokens",
            )
        )

    @staticmethod
    def parse_response(raw_response: dict) -> ParsedMessage:
        content_blocks: List[ContentBlock] = []
        for block in raw_response.get("content", []):
            block_type = block.get("type")
            if block_type == "text":
                content_blocks.append(TextBlock(text=block.get("text", "")))
            elif block_type == "tool_use":
                name = block.get("name", "")
                content_blocks.append(
                    ToolUseBlock(
                        id=block.get("id", ""),
                        name=name,
                        input=parse_tool_arguments(name, block.get("input", {})),
                    )
                )
            elif block_type == "thinking":
                content_blocks.append(
                    ThinkingBlock(
                        thinking=block.get("thinking", ""), signature=block.get("signature", "")
                    )
                )
        return ParsedMessage(
            content_blocks=content_blocks,
            stop_reason=raw_response.get("stop_reason", "end_turn"),
            tokens_used=ResponseParser._count_usage_tokens(raw_response.get("usage", {})),
        )
