from __future__ import annotations

import sys
from typing import TYPE_CHECKING

from importlinter.contracts import forbidden
from importlinter.domain import fields
from importlinter.domain import imports


if TYPE_CHECKING:
    from grimp import ImportGraph
    from importlinter.domain.imports import Module


def filter_stdlib_modules(modules: list[Module]) -> None:
    for idx, module in reversed(list(enumerate(modules))):
        package, *_ = module.name.partition('.')
        if package in sys.stdlib_module_names:
            del modules[idx]


class Contract(forbidden.ForbiddenContract):
    # Copy some configuration fields from ForbiddenContract.
    source_modules = fields.SetField(subfield=fields.ModuleExpressionField())
    ignore_imports = fields.SetField(
        subfield=fields.ImportExpressionField(), required=False
    )

    # Explicitly set some configuration values.
    # These cause a 'Incompatible types in assignment' mypy error, which we ignore.
    forbidden_modules = (imports.ModuleExpression('*'),)  # type: ignore[assignment]
    allow_indirect_imports = False  # type: ignore[assignment]
    as_packages = True  # type: ignore[assignment]

    @classmethod
    def _get_field_names(cls) -> list[str]:  # pragma: no cover
        field_names = super()._get_field_names()
        field_names.remove('forbidden_modules')
        field_names.remove('allow_indirect_imports')
        field_names.remove('as_packages')
        return field_names

    def _find_forbidden_modules_to_visit(
        self,
        source_module: Module,
        forbidden_modules: list[Module],
        graph: ImportGraph,
        verbose: bool,  # noqa: FBT001
    ) -> list[Module]:  # pragma: no cover
        filter_stdlib_modules(forbidden_modules)
        return super()._find_forbidden_modules_to_visit(
            source_module, forbidden_modules, graph, verbose
        )
