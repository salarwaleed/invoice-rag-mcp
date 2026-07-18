"""Compatibility shim, import this before anything from `ragas`.

ragas.llms.base unconditionally imports langchain_community's old Vertex AI
integration (no try/except), which was removed in current langchain-community
versions. We don't use Vertex AI at all (we're on the Gemini Developer API via
langchain-google-genai), so we stub the missing module out rather than pin
langchain-community to an old version that conflicts with langchain-core."""
import sys
import types

for name in ["langchain_community.chat_models.vertexai", "langchain_community.llms.vertexai"]:
    if name not in sys.modules:
        stub = types.ModuleType(name)
        class_name = "ChatVertexAI" if "chat_models" in name else "VertexAI"
        setattr(stub, class_name, type(class_name, (), {}))
        sys.modules[name] = stub
