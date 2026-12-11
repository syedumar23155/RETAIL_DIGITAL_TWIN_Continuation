"""
Category Taxonomy and Product Hierarchy Service.

Provides hierarchical category graph traversal, ancestor lineage resolution,
and category affinity scoring based on datasets/raw/category_tree.csv and DuckDB.
"""

from typing import Dict, List, Optional, Set
import os
import pandas as pd


class CategoryTaxonomy:
    """
    In-memory representation of the RetailRocket category hierarchy.
    """
    _instance: Optional["CategoryTaxonomy"] = None

    def __init__(self, category_tree_csv: str = "datasets/raw/category_tree.csv"):
        self.parent_map: Dict[int, int] = {}
        self.children_map: Dict[int, List[int]] = {}
        self.roots: Set[int] = set()
        self._load(category_tree_csv)

    def _load(self, csv_path: str):
        if not os.path.exists(csv_path):
            return

        df = pd.read_csv(csv_path)
        for _, row in df.iterrows():
            cat_id = int(row["categoryid"])
            parent_id = row["parentid"]

            if pd.isna(parent_id):
                self.roots.add(cat_id)
            else:
                p_int = int(parent_id)
                self.parent_map[cat_id] = p_int
                if p_int not in self.children_map:
                    self.children_map[p_int] = []
                self.children_map[p_int].append(cat_id)

    @classmethod
    def get_instance(cls) -> "CategoryTaxonomy":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def get_parent(self, category_id: int) -> Optional[int]:
        """Return immediate parent category ID if available."""
        return self.parent_map.get(int(category_id))

    def get_lineage(self, category_id: int, max_depth: int = 10) -> List[int]:
        """
        Return the hierarchical lineage path from child to root.
        e.g., [1146, 542, 378] where 378 is root.
        """
        lineage = [int(category_id)]
        curr = int(category_id)
        visited = {curr}

        while curr in self.parent_map and len(lineage) < max_depth:
            curr = self.parent_map[curr]
            if curr in visited:
                break
            visited.add(curr)
            lineage.append(curr)

        return lineage

    def get_root_category(self, category_id: int) -> int:
        """Return top-level root department/category for a category."""
        lineage = self.get_lineage(category_id)
        return lineage[-1] if lineage else category_id

    def are_related(self, cat_a: int, cat_b: int) -> bool:
        """Check if two categories share common lineage."""
        lineage_a = set(self.get_lineage(cat_a))
        lineage_b = set(self.get_lineage(cat_b))
        return len(lineage_a.intersection(lineage_b)) > 0
