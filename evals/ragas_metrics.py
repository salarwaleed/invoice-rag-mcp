from . import ragas_compat  # noqa: F401  -- must run before any ragas import

import os
import warnings
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from ragas.llms import LangchainLLMWrapper
from ragas.embeddings import LangchainEmbeddingsWrapper
from ragas.dataset_schema import SingleTurnSample
from ragas.metrics import Faithfulness, ResponseRelevancy

warnings.filterwarnings("ignore", category=DeprecationWarning, module="ragas")

_llm = None
_embeddings = None
_faithfulness = None
_relevancy = None


def _setup():
    global _llm, _embeddings, _faithfulness, _relevancy
    if _llm is not None:
        return
    api_key = os.environ["GEMINI_API_KEY"]
    _llm = LangchainLLMWrapper(ChatGoogleGenerativeAI(model="gemini-2.5-flash", google_api_key=api_key))
    _embeddings = LangchainEmbeddingsWrapper(
        GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001", google_api_key=api_key)
    )
    _faithfulness = Faithfulness(llm=_llm)
    _relevancy = ResponseRelevancy(llm=_llm, embeddings=_embeddings)


async def score_faithfulness(question: str, answer: str, contexts: list[str]) -> float:
    _setup()
    sample = SingleTurnSample(user_input=question, response=answer, retrieved_contexts=contexts)
    return await _faithfulness.single_turn_ascore(sample)


async def score_relevancy(question: str, answer: str, contexts: list[str]) -> float:
    _setup()
    sample = SingleTurnSample(user_input=question, response=answer, retrieved_contexts=contexts)
    return await _relevancy.single_turn_ascore(sample)
