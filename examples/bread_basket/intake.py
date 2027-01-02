"""Bread Basket, episode 1. One shift, one operator, no persistent storage."""
from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class Request:
    ref: str
    minute: int
    kits: int
    urgent: bool = False


def register(book, request):
    if request.kits < 1:
        raise ValueError("kits")
    if request.ref in book:
        raise ValueError("duplicate")
    book[request.ref] = request


def oldest(r):
    return r.minute, r.ref


def urgent_first(r):
    return not r.urgent, r.minute, r.ref


def next_call(book, key: Callable):
    return min(book.values(), key=key, default=None)
