"""
RAG Retriever - Retrieves relevant knowledge base chunks for user queries.
Uses simple keyword matching to find relevant pricing and policy information.
"""

from typing import List, Dict, Any
from rag.rag_loader import RAGLoader
from utils.logger import get_logger

logger = get_logger(__name__)


class Retriever:
    """
    Retrieves relevant sections from the knowledge base based on user queries.
    Uses keyword matching to identify relevant pricing and policy information.
    """

    def __init__(self, knowledge_base_path: str = None):
        """
        Initialize the retriever.
        
        Args:
            knowledge_base_path: Optional path to knowledge_base.json
        """
        self.loader = RAGLoader(knowledge_base_path)
        self.knowledge_base = self.loader.get_data()
        
        # Define keyword mappings for intent recognition
        self.pricing_keywords = {
            "price", "cost", "plan", "subscription", "monthly",
            "basic", "pro", "payment", "charge", "fee", "afford",
            "how much", "what does it cost", "$", "usd", "currency"
        }
        
        self.policy_keywords = {
            "refund", "policy", "support", "help", "24/7", "hours",
            "return", "money back", "guarantee", "cancel", "customer service",
            "warranty", "terms", "condition", "available"
        }
        
        logger.info("RAG Retriever initialized")

    def _extract_keywords(self, text: str) -> set:
        """
        Extract keywords from text for matching.
        Converts to lowercase and splits by spaces.
        
        Args:
            text: Input text to extract keywords from
            
        Returns:
            Set of lowercase keywords
        """
        return set(text.lower().split())

    def _calculate_relevance_score(self, query: str, keywords: set) -> float:
        """
        Calculate relevance score between query and keyword set.
        Counts matching keywords and normalizes by total keywords in query.
        
        Args:
            query: User query text
            keywords: Set of keywords to match against
            
        Returns:
            Relevance score between 0.0 and 1.0
        """
        query_keywords = self._extract_keywords(query)
        
        if not query_keywords:
            return 0.0
        
        # Count matching keywords
        matches = len(query_keywords & keywords)
        
        # Calculate score as percentage of matching keywords
        score = matches / len(query_keywords)
        
        return score

    def _format_pricing_chunk(self) -> str:
        """
        Format pricing section into a text chunk suitable for LLM input.
        
        Returns:
            Formatted pricing information as string
        """
        pricing = self.loader.get_pricing()
        
        if not pricing or "plans" not in pricing:
            return ""
        
        chunk = "PRICING INFORMATION:\n\n"
        
        for plan in pricing.get("plans", []):
            chunk += f"Plan: {plan.get('name', 'Unknown')}\n"
            
            price_info = plan.get("price", {})
            chunk += f"  Price: ${price_info.get('amount', 'N/A')}/{price_info.get('billing_cycle', 'month')}\n"
            
            features = plan.get("features", {})
            chunk += f"  Videos per month: {features.get('videos_per_month', 'N/A')}\n"
            chunk += f"  Video resolution: {features.get('video_resolution', 'N/A')}\n"
            chunk += f"  AI captions: {features.get('ai_captions', False)}\n\n"
        
        return chunk

    def _format_policy_chunk(self) -> str:
        """
        Format policies section into a text chunk suitable for LLM input.
        
        Returns:
            Formatted policy information as string
        """
        policies = self.loader.get_policies()
        
        if not policies:
            return ""
        
        chunk = "POLICIES:\n\n"
        
        # Add refund policy
        refund = policies.get("refunds", {})
        chunk += f"Refund Policy: {refund.get('description', 'N/A')}\n\n"
        
        # Add support policy
        chunk += "Support Availability:\n"
        for support in policies.get("support", []):
            chunk += f"  - {support.get('tier', 'Unknown').upper()}: {support.get('availability', 'N/A')}\n"
            chunk += f"    {support.get('description', 'N/A')}\n\n"
        
        return chunk

    def retrieve(self, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        """
        Retrieve relevant knowledge base chunks for a user query.
        
        Uses keyword matching to identify relevant sections (pricing/policies).
        Returns chunks formatted for LLM consumption.
        
        Args:
            query: User query/question
            top_k: Number of results to return (not used in basic keyword matching)
            
        Returns:
            List of retrieved chunks with relevance scores
            
        Examples:
            - "What's the price?" -> Returns pricing chunk
            - "Do you have refunds?" -> Returns refund policy chunk
            - "What support do you offer?" -> Returns support policy chunk
            - "Tell me about plans" -> Returns pricing chunk
        """
        if not query or not query.strip():
            logger.warning("Empty query provided")
            return []
        
        logger.info(f"Retrieving chunks for query: {query}")
        
        results = []
        
        # Calculate relevance scores for pricing and policies
        pricing_score = self._calculate_relevance_score(query, self.pricing_keywords)
        policy_score = self._calculate_relevance_score(query, self.policy_keywords)
        
        logger.debug(f"Pricing relevance: {pricing_score:.2f}, Policy relevance: {policy_score:.2f}")
        
        # Retrieve pricing if relevant
        if pricing_score > 0.0:
            pricing_chunk = self._format_pricing_chunk()
            if pricing_chunk:
                results.append({
                    "type": "pricing",
                    "content": pricing_chunk,
                    "relevance_score": pricing_score,
                    "source": "knowledge_base.pricing"
                })
        
        # Retrieve policies if relevant
        if policy_score > 0.0:
            policy_chunk = self._format_policy_chunk()
            if policy_chunk:
                results.append({
                    "type": "policy",
                    "content": policy_chunk,
                    "relevance_score": policy_score,
                    "source": "knowledge_base.policies"
                })
        
        # Sort by relevance score (descending)
        results.sort(key=lambda x: x["relevance_score"], reverse=True)
        
        # Return top-k results
        return results[:top_k]

    def retrieve_as_text(self, query: str) -> str:
        """
        Retrieve and format chunks as a single text string.
        Useful for passing directly to LLM as context.
        
        Args:
            query: User query/question
            
        Returns:
            Concatenated text of retrieved chunks
        """
        chunks = self.retrieve(query)
        
        if not chunks:
            return "No relevant information found in knowledge base."
        
        # Concatenate all chunk contents
        text = "\n---\n".join([chunk["content"] for chunk in chunks])
        
        return text


if __name__ == "__main__":
    # Test the RAG retriever
    retriever = Retriever()
    
    print("\n" + "="*70)
    print("RAG RETRIEVER EXAMPLES")
    print("="*70)
    
    test_queries = [
        "What's the price of the Pro plan?",
        "Do you have refunds?",
        "What support do you offer?",
        "Tell me about plans and pricing",
        "Can I get my money back?",
        "What's included in the Basic plan?",
        "Is there 24/7 support?",
    ]
    
    for query in test_queries:
        print(f"\nQuery: {query}")
        print("-" * 70)
        
        results = retriever.retrieve(query)
        
        if results:
            for i, result in enumerate(results, 1):
                print(f"Result {i} ({result['type']}, score: {result['relevance_score']:.2f}):")
                print(result["content"])
                print()
        else:
            print("No relevant information found.\n")
