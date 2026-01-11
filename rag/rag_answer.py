"""
RAG Answer Generator - Generates answers using retrieved context from knowledge base.
Uses LLM with strict instructions to only use provided context.
"""

from typing import Optional
from utils.logger import get_logger

logger = get_logger(__name__)


# LLM Prompt Template for Answer Generation
RAG_ANSWER_PROMPT = """You are a helpful customer service assistant for an AI SaaS company.
Your task is to answer the user's question based ONLY on the provided context.

IMPORTANT INSTRUCTIONS:
1. Answer the user's question using ONLY the information provided in the context below
2. If the answer cannot be found in the context, respond with: "I do not know"
3. Do NOT make up or infer information not present in the context
4. Be concise and direct in your response
5. If relevant, provide specific details (prices, features, policies) from the context

---CONTEXT---
{context}
---END CONTEXT---

User Question: {user_question}

Answer:"""


def generate_answer(user_question: str, retrieved_context: str) -> Optional[str]:
    """
    Generate an answer to a user question using retrieved context.
    
    Uses LLM with strict instructions to only use provided context.
    If information is not in the context, the LLM will respond "I do not know".
    
    Args:
        user_question: The user's question or query
        retrieved_context: Retrieved context from RAG retriever (formatted text chunks)
        
    Returns:
        Generated answer from LLM, or None if generation fails
        
    Example:
        question = "What's the price of the Pro plan?"
        context = \"\"\"
        PRICING INFORMATION:
        Plan: Pro Plan
          Price: $79/month
          Videos per month: unlimited
          Video resolution: 4K
          AI captions: True
        \"\"\"
        answer = generate_answer(question, context)
        # Returns: "The Pro Plan costs $79 per month..."
    """
    if not user_question or not user_question.strip():
        logger.warning("Empty user question provided")
        return None
    
    if not retrieved_context or not retrieved_context.strip():
        logger.warning("Empty context provided")
        # Return a default response when no context is available
        return "I do not know. No relevant information is available."
    
    logger.info(f"Generating answer for: {user_question[:50]}...")
    
    # Format the prompt with user question and context
    prompt = RAG_ANSWER_PROMPT.format(
        user_question=user_question,
        context=retrieved_context
    )
    
    logger.debug(f"Generated prompt:\n{prompt}")
    
    # TODO: Replace with actual LLM API call
    # Example: response = llm.generate(prompt, temperature=0.3, max_tokens=500)
    # For now, this demonstrates the structure
    
    logger.info("Placeholder: LLM call would occur here")
    return None


def get_prompt_template() -> str:
    """
    Get the RAG answer prompt template.
    
    Returns:
        The prompt template string
    """
    return RAG_ANSWER_PROMPT


if __name__ == "__main__":
    # Test the RAG answer generator
    
    print("\n" + "="*70)
    print("RAG ANSWER GENERATOR - PROMPT TEMPLATE")
    print("="*70)
    print(get_prompt_template())
    
    print("\n" + "="*70)
    print("EXAMPLE USAGE")
    print("="*70)
    
    # Example 1: Question about pricing
    example_question_1 = "What's the price of the Pro plan?"
    example_context_1 = """PRICING INFORMATION:

Plan: Basic Plan
  Price: $29/month
  Videos per month: 10
  Video resolution: 720p
  AI captions: False

Plan: Pro Plan
  Price: $79/month
  Videos per month: unlimited
  Video resolution: 4K
  AI captions: True

"""
    
    print(f"\nExample 1:")
    print(f"Question: {example_question_1}")
    print(f"\nContext provided:\n{example_context_1}")
    print(f"Expected Answer: The Pro Plan costs $79 per month with unlimited videos, 4K resolution, and AI captions.")
    
    # Example 2: Question about features not in context
    example_question_2 = "Do you offer a lifetime license?"
    example_context_2 = """PRICING INFORMATION:

Plan: Basic Plan
  Price: $29/month
  Videos per month: 10
  Video resolution: 720p
  AI captions: False

Plan: Pro Plan
  Price: $79/month
  Videos per month: unlimited
  Video resolution: 4K
  AI captions: True

"""
    
    print(f"\n\nExample 2:")
    print(f"Question: {example_question_2}")
    print(f"\nContext provided:\n{example_context_2}")
    print(f"Expected Answer: I do not know (information about lifetime licenses not in context)")
    
    # Example 3: Question about refunds
    example_question_3 = "What's your refund policy?"
    example_context_3 = """POLICIES:

Refund Policy: No refunds after 7 days

Support Availability:
  - BASIC: Business hours
    Limited support during business hours
  - PREMIUM: 24/7
    24/7 customer support for Pro plan members

"""
    
    print(f"\n\nExample 3:")
    print(f"Question: {example_question_3}")
    print(f"\nContext provided:\n{example_context_3}")
    print(f"Expected Answer: We have a 7-day refund window. No refunds are offered after 7 days.")
    
    print("\n" + "="*70)
    print("KEY DESIGN DECISIONS")
    print("="*70)
    print("""
1. GROUNDING IN CONTEXT
   - Prompt explicitly instructs LLM to use ONLY provided context
   - Prevents hallucination and false information
   
2. FALLBACK RESPONSE
   - "I do not know" for information not in context
   - Maintains customer trust through honesty
   
3. NO HARDCODED DATA
   - Prompt accepts context as a parameter
   - Works with any knowledge base structure
   - Flexible for future data sources
   
4. LLM FLEXIBILITY
   - Function is a skeleton ready for API integration
   - Temperature/token parameters can be adjusted per use case
   - Easy to swap LLM providers (OpenAI, Anthropic, etc.)
    """)
