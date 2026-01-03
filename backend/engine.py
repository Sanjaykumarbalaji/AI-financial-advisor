import os
from dotenv import load_dotenv
from typing import Dict, List
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_community.vectorstores import FAISS
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import CharacterTextSplitter
from langchain_core.tools import Tool
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage, AIMessage
from backend.models import FinancialResponse

load_dotenv()

class FinancialAdvisorEngine:
    def __init__(self):
        # Note: OPENAI_API_BASE is handled by the environment/langchain-openai automatically
        self.embeddings = OpenAIEmbeddings()
        self.llm = ChatOpenAI(model="openai/gpt-4o-mini", temperature=0) # OpenRouter format
        self.vector_store = self._initialize_vector_store()
        
        self.tools = [
            Tool(
                name="Financial_KB_Search",
                func=self._search_kb,
                description="Search the financial knowledge base for strategies and compliance rules."
            )
        ]
        
        # Advice Agent (Structured)
        self.advice_agent = create_agent(
            model=self.llm,
            tools=self.tools,
            system_prompt="You are an expert Indian Financial Advisor. Provide a structured plan based on the user's profile and the KB. "
                          "All monetary values MUST be in Indian Rupees (₹). Consider Indian tax laws and investment options.",
            response_format=FinancialResponse
        )

        # Chat Agent (Unstructured/Conversational)
        self.chat_agent = create_agent(
            model=self.llm,
            tools=self.tools,
            system_prompt="You are a helpful Indian Financial Chatbot. You can discuss the previously generated plan, "
                          "answer financial questions using the KB, and provide general assistance for Indian customers. "
                          "All currency discussions should be in Indian Rupees (₹). Keep responses concise and professional."
        )
        
        self.session_history: Dict[str, List] = {}

    def _initialize_vector_store(self):
        kb_path = os.path.join(os.path.dirname(__file__), "data", "financial_kb.txt")
        loader = TextLoader(kb_path)
        documents = loader.load()
        text_splitter = CharacterTextSplitter(chunk_size=500, chunk_overlap=50)
        docs = text_splitter.split_documents(documents)
        return FAISS.from_documents(docs, self.embeddings)

    def _search_kb(self, query: str) -> str:
        docs = self.vector_store.similarity_search(query, k=3)
        return "\n".join([d.page_content for d in docs])

    def generate_advice(self, profile, session_id: str):
        history = self.session_history.get(session_id, [])
        
        input_text = f"""
        User Profile (Indian Context):
        - Age: {profile.age}
        - Monthly Income: ₹{profile.monthly_income}
        - Monthly Expenses: ₹{profile.monthly_expenses}
        - Goals: {profile.financial_goals}
        - Risk Appetite: {profile.risk_appetite}
        - Investment Horizon: {profile.investment_horizon}
        
        Analyze this profile and provide a detailed financial plan in Indian Rupees (₹).
        """
        
        res = self.advice_agent.invoke({
            "messages": history + [HumanMessage(content=input_text)]
        })
        
        self.session_history[session_id] = res["messages"][-10:]
        return res["structured_response"]

    def chat(self, message: str, session_id: str) -> str:
        history = self.session_history.get(session_id, [])
        
        res = self.chat_agent.invoke({
            "messages": history + [HumanMessage(content=message)]
        })
        
        self.session_history[session_id] = res["messages"][-10:]
        
        # In conversational mode, the last message is the AI's response
        return res["messages"][-1].content
