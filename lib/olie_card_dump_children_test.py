# Card Spec must discover direct kids from get-project `children`.
from __future__ import annotations

import unittest

from olie_card_dump import child_dump_targets, slim_children


class CardDumpChildrenTest(unittest.TestCase):
    def test_slim_children_keeps_id_code_name(self) -> None:
        kids = slim_children(
            {
                "children": [
                    {
                        "id": "01a21cdc-5dd7-7013-9b56-a4e53578dd8b",
                        "code": "LCV-38",
                        "name": "Relatório de vencimento",
                        "description": "noise",
                        "parent_id": "parent",
                    }
                ]
            }
        )
        self.assertEqual(
            kids,
            [
                {
                    "id": "01a21cdc-5dd7-7013-9b56-a4e53578dd8b",
                    "code": "LCV-38",
                    "name": "Relatório de vencimento",
                }
            ],
        )

    def test_child_dump_targets_prefer_code(self) -> None:
        self.assertEqual(
            child_dump_targets(
                {
                    "children": [
                        {"id": "uuid-1", "code": "lcv-38", "name": "a"},
                        {"id": "uuid-2", "code": None, "name": "b"},
                        {"id": None, "code": "", "name": "skip"},
                    ]
                }
            ),
            ["LCV-38", "uuid-2"],
        )

    def test_empty_children(self) -> None:
        self.assertEqual(slim_children({}), [])
        self.assertEqual(child_dump_targets({"children": []}), [])


if __name__ == "__main__":
    unittest.main()
