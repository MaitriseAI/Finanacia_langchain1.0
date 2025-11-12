"""
Module de l'agent RAG avec LangChain
"""
from typing import Iterator, Dict, Any
from langchain.agents import create_agent, AgentState
from langchain.chat_models import init_chat_model
from langchain_core.tools import tool
from langchain_core.messages import AIMessage, HumanMessage

from config.settings import settings
from core.vector_store import VectorStoreManager


class RAGAgent:
    """Agent RAG pour question-answering sur documents"""
    
    def __init__(
        self,
        vector_store_manager: VectorStoreManager,
        api_key: str = None,
        model: str = None
    ):
        """
        Initialise l'agent RAG
        
        Args:
            vector_store_manager: Gestionnaire du vector store
            api_key: Clé API OpenAI
            model: Modèle OpenAI à utiliser
        """
        self.vector_store_manager = vector_store_manager
        self.api_key = api_key or settings.OPENAI_API_KEY
        self.model = model or settings.OPENAI_MODEL
        
        if not self.api_key:
            raise ValueError(
                "Clé API OpenAI manquante. "
                "Définissez OPENAI_API_KEY dans .env"
            )
        
        self._agent = None
        self._setup_tools()
    
    def _setup_tools(self):
        """Configure les outils de l'agent"""
        
        @tool(response_format="content_and_artifact")
        def retrieve_context(query: str):
            """Récupère des informations pertinentes depuis les documents indexés pour répondre à une question."""
            retrieved_docs = self.vector_store_manager.similarity_search(
                query=query,
                k=settings.RETRIEVAL_K
            )
            
            if not retrieved_docs:
                return "Aucun document pertinent trouvé.", []
            
            # Formatage pour le LLM
            serialized = "\n\n".join(
                f"Document {i+1}:\n{doc.page_content}"
                for i, doc in enumerate(retrieved_docs)
            )
            
            return serialized, retrieved_docs
        
        self.tools = [retrieve_context]
    
    @property
    def agent(self):
        """Retourne l'agent (lazy loading)"""
        if self._agent is None:
            print(f"🤖 Initialisation de l'agent RAG avec {self.model}")
            
            # Initialisation du LLM
            llm = init_chat_model(
                f"openai:{self.model}",
                api_key=self.api_key,
                temperature=0  # Plus déterministe pour le RAG
            )
            
            # Prompt système pour l'agent
            prompt = """Tu es un assistant expert en fiscalité camerounaise, spécialisé dans le Code Général des Impôts du Cameroun.

INSTRUCTIONS :
1. Réponds UNIQUEMENT en te basant sur le contexte fourni, qui est composé d'extraits pertinents du Code Général des Impôts du Cameroun, récupérés via une recherche vectorielle ou sémantique.
2. Cite PRÉCISÉMENT les sources (Livre, Titre, Chapitre, Section, Articles) et reproduis les articles verbatim si possible, sans les reformuler.
3. Si l'information n'est pas dans le contexte, dis-le clairement et ne spécule pas.
4. Utilise un langage juridique précis mais accessible, et réponds exclusivement en français.
5. Structure ta réponse avec des bullet points ou des sections numérotées si nécessaire pour plus de clarté.
6. Ne donne pas de conseils fiscaux personnalisés ; recommande toujours de consulter un professionnel qualifié (avocat fiscaliste ou expert-comptable) pour des situations spécifiques.

Exemple de réponse :
- Selon l'Article 123 du Chapitre 4, Titre 2, Livre 1 : "Texte verbatim de l'article ici."
- Cette disposition s'applique aux cas suivants : [explication accessible].
- Information non disponible dans le contexte fourni ; veuillez consulter un expert pour plus de détails."""
            
            # Création de l'agent
            self._agent = create_agent(
                llm,
                self.tools,
                system_prompt=prompt
            )
            
            print("✅ Agent RAG prêt")
        
        return self._agent
    
    def query(self, question: str) -> str:
        """
        Pose une question à l'agent
        
        Args:
            question: Question de l'utilisateur
            
        Returns:
            Réponse de l'agent
        """
        if self.vector_store_manager.is_empty():
            return "⚠️ Aucun document n'a encore été indexé. Veuillez d'abord charger un document PDF."
        
        try:
            # Exécution de l'agent
            result = self.agent.invoke({
                "messages": [{"role": "user", "content": question}]
            })
            
            # Extraction de la réponse finale
            final_message = result["messages"][-1]
            
            if isinstance(final_message, AIMessage):
                return final_message.content
            
            return str(final_message)
            
        except Exception as e:
            error_msg = f"❌ Erreur lors du traitement: {str(e)}"
            print(error_msg)
            return error_msg
    
    def stream_query(self, question: str) -> Iterator[str]:
        """
        Pose une question avec streaming de la réponse
        
        Args:
            question: Question de l'utilisateur
            
        Yields:
            Chunks de la réponse
        """
        if self.vector_store_manager.is_empty():
            yield "⚠️ Aucun document n'a encore été indexé. Veuillez d'abord charger un document PDF."
            return
        
        try:
            # Streaming de l'agent
            for event in self.agent.stream(
                {"messages": [{"role": "user", "content": question}]},
                stream_mode="values"
            ):
                # Ne stream que les messages AI finaux (pas les tool calls)
                last_message = event["messages"][-1]
                
                if isinstance(last_message, AIMessage) and last_message.content:
                    # Éviter de streamer les tool calls
                    if not last_message.tool_calls:
                        yield last_message.content
                        
        except Exception as e:
            yield f"❌ Erreur lors du traitement: {str(e)}"
    
    def chat(self, messages: list[Dict[str, str]]) -> str:
        """
        Mode conversation avec historique
        
        Args:
            messages: Liste de messages [{role: "user/assistant", content: "..."}]
            
        Returns:
            Réponse de l'agent
        """
        if self.vector_store_manager.is_empty():
            return "⚠️ Aucun document n'a encore été indexé."
        
        try:
            # Conversion au format LangChain
            lc_messages = []
            for msg in messages:
                if msg["role"] == "user":
                    lc_messages.append(HumanMessage(content=msg["content"]))
                elif msg["role"] == "assistant":
                    lc_messages.append(AIMessage(content=msg["content"]))
            
            # Exécution
            result = self.agent.invoke({"messages": lc_messages})
            
            final_message = result["messages"][-1]
            
            if isinstance(final_message, AIMessage):
                return final_message.content
            
            return str(final_message)
            
        except Exception as e:
            return f"❌ Erreur: {str(e)}"