from abc import ABC
from typing import Any, Dict

from ..providers.base import Provider


class Strategy(ABC):

  async def __call__(
      self, prompt: str, provider: Provider, **generation_args: Any
  ) -> Dict[str, Any]:
    ...