from src.memory.short_term import ShortTermMemory
from src.memory.long_term import LongTermMemory
from src.rag.embedder import Embedder
from src.rag.retriever import Retriever
from src.llm.gemini import GeminiClient


def process_message(
    user_input: str,
    embedder,
    long_term,
    short_term,
    retriever,
    gemini,
    session_id,
    debug: bool = False
) -> str:
    if debug:
        long_term_context, raw_results = retriever.get_context_with_meta(user_input)
        print("\n[Debug] Hosszú távú találatok:")
        for r in raw_results:
            print(f"  score={r['score']} | {r['role']} | {r['text'][:60]}...")
    else:
        long_term_context = retriever.get_context(user_input)

    short_term_context = short_term.get_formatted()

    response = gemini.chat(
        user_input=user_input,
        short_term_context=short_term_context,
        long_term_context=long_term_context
    )

    short_term.save(role="user", text=user_input)
    short_term.save(role="assistant", text=response)

    user_embedding = embedder.embed(user_input)
    response_embedding = embedder.embed(response)

    long_term.save(
        text=user_input,
        embedding=user_embedding,
        role="user",
        session_id=session_id
    )
    long_term.save(
        text=response,
        embedding=response_embedding,
        role="assistant",
        session_id=session_id
    )

    return response
