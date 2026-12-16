"""Small, typed data structures shared by the application."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ChatMessage:
    role: str
    content: str


@dataclass(frozen=True)
class ModelReply:
    content: str
    model: str
