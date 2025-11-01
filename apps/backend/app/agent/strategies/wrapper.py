import json
import logging
import re
from typing import Any, Dict, List, Tuple

from ..exceptions import StrategyError

from .base import Strategy
from ..providers.base import Provider


logger = logging.getLogger(__name__)

FENCE_PATTERN = re.compile(r"```(?:json)?\s*([\s\S]*?)```", re.IGNORECASE)

class JSONWrapper(Strategy):

  async def __call__(
      self, prompt: str, provider: Provider, **generation_args: Any
  ) -> Dict[str, Any]:
    
    response = await provider(prompt, **generation_args)
    response = response.strip()
    logger.info(f"provider response: {response}")

    try:
        return json.loads(response)
    except json.JSONDecodeError:
         pass
    
    for fence_match in FENCE_PATTERN.finditer(response):
        fenced = fence_match.group(1).strip()
        try:
            return json.loads(fenced)
        except json.JSONDecodeError:
            pass
    
    obj_start, obj_end = response.find("{"), response.rfind("}")

    candidates: List[Tuple[int, str]] = []
    if obj_start != -1 and obj_end != -1 and obj_end > obj_start:
        candidates.append((obj_start, response[obj_start:obj_end + 1]))

    for _, candidate in candidates:
        try: 
            return json.loads(candidate)
        except json.JSONDecodeError:
             candidate2 = candidate.replace("```", "").strip()
             try:
                 return json.loads(candidate2)
             except json.JSONDecodeError:
                  continue
    
    if candidates:
        _err_preview = response if len(response) <= 2000 else response[:2000] + "... (truncated)"
        logger.error(
            "provider returned non-JSON. Failed to parse candidate blocks - response: %s", _err_preview
        )
        raise StrategyError("JSON parsing error: no JSON object detected in provider response")


# class MDWrapper(Strategy):
#     async def __call__(
#             self, prompt: str, provider: Provider, **generation_args: Any
#     ) -> Dict[str, Any]:
        
#         logger.info(f"prompt given to provider: \n{prompt}")
#         response = await provider(prompt, **generation_args)