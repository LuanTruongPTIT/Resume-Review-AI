from typing import Any
from abc import ABC, abstractmethod


class Provider(ABC):
  @abstractmethod
  async def __call__(self, prompt: str, **generation_args: Any) -> str: ...


class EmbeddingProvider(ABC):
  
  @abstractmethod
  async def embed(self, text: str) -> list[float]: ...