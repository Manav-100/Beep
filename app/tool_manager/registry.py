import pkgutil
import importlib
from app.tool_manager.base import base

class ToolRegistry:
    def __init__(self):
        self._tools: dict[str, base] = {}

    def discover(self, package):
        """Walk through a package and register all BaseTool subclasses."""
        for _, module_name, _ in pkgutil.iter_modules(package.__path__):
            module = importlib.import_module(f"{package.__name__}.{module_name}")
            for obj in vars(module).values():
                if (
                    isinstance(obj, type)
                    and issubclass(obj, base)
                    and obj is not base
                ):
                    instance: base = obj()
                    self._tools[instance.name] = instance

    def get(self, name: str) -> base:
        return self._tools[name]
    
    def schemas(self):
        defs = []
        for tool in self._tools.values():
            defs.append(tool.json_schema())
        return defs

    @property
    def all(self) -> list[base]:
        return list(self._tools.values())



