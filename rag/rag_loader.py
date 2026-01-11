"""
RAG Loader - Loads and manages knowledge base data.
"""

import json
from pathlib import Path
from typing import Dict, Any, Optional
from utils.logger import get_logger

logger = get_logger(__name__)


class RAGLoader:
    """
    Loads and manages the knowledge base JSON file.
    Provides easy access to pricing, policies, and other knowledge data.
    """

    def __init__(self, knowledge_base_path: Optional[str] = None):
        """
        Initialize the RAG loader.
        
        Args:
            knowledge_base_path: Path to knowledge_base.json
                                If None, uses default location relative to project root
        """
        if knowledge_base_path is None:
            # Default to data/knowledge_base.json relative to project root
            project_root = Path(__file__).parent.parent
            knowledge_base_path = project_root / "data" / "knowledge_base.json"
        
        self.knowledge_base_path = Path(knowledge_base_path)
        self._data: Optional[Dict[str, Any]] = None
        self._load_knowledge_base()

    def _load_knowledge_base(self) -> None:
        """
        Load the knowledge base JSON file.
        Handles file-not-found errors gracefully.
        """
        try:
            if not self.knowledge_base_path.exists():
                logger.warning(
                    f"Knowledge base file not found at {self.knowledge_base_path}"
                )
                self._data = {}
                return
            
            with open(self.knowledge_base_path, "r", encoding="utf-8") as f:
                self._data = json.load(f)
            
            logger.info(f"Successfully loaded knowledge base from {self.knowledge_base_path}")
        
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in knowledge base file: {e}")
            self._data = {}
        
        except Exception as e:
            logger.error(f"Error loading knowledge base: {e}")
            self._data = {}

    def get_data(self) -> Dict[str, Any]:
        """
        Get the entire knowledge base as a dictionary.
        
        Returns:
            Dictionary containing all knowledge base data
        """
        return self._data or {}

    def get_pricing(self) -> Dict[str, Any]:
        """
        Get pricing information.
        
        Returns:
            Dictionary containing pricing plans
        """
        return self._data.get("pricing", {}) if self._data else {}

    def get_policies(self) -> Dict[str, Any]:
        """
        Get policy information.
        
        Returns:
            Dictionary containing policies (refunds, support, etc.)
        """
        return self._data.get("policies", {}) if self._data else {}

    def get_metadata(self) -> Dict[str, Any]:
        """
        Get metadata information.
        
        Returns:
            Dictionary containing metadata
        """
        return self._data.get("metadata", {}) if self._data else {}


if __name__ == "__main__":
    # Test the RAG loader
    loader = RAGLoader()
    
    print("\n" + "="*60)
    print("FULL KNOWLEDGE BASE")
    print("="*60)
    print(json.dumps(loader.get_data(), indent=2))
    
    print("\n" + "="*60)
    print("PRICING")
    print("="*60)
    print(json.dumps(loader.get_pricing(), indent=2))
    
    print("\n" + "="*60)
    print("POLICIES")
    print("="*60)
    print(json.dumps(loader.get_policies(), indent=2))
    
    print("\n" + "="*60)
    print("METADATA")
    print("="*60)
    print(json.dumps(loader.get_metadata(), indent=2))
