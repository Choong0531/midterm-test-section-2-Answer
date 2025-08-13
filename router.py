"""LangChain router implementation for handling different query types."""

from typing import List, Dict, Any
from langchain.schema import BaseMessage
from langchain.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.tools import BaseTool


class QueryRouter:
    """Routes queries to appropriate tools based on content analysis."""
    
    def __init__(self, llm: ChatGoogleGenerativeAI, tools: List[BaseTool]):
        self.llm = llm
        self.tools = tools
        self.tool_map = {tool.name: tool for tool in tools}
        
        # Create routing prompt
        self.routing_prompt = PromptTemplate(
            input_variables=["query", "available_tools"],
            template="""
        You are a query router.

        User Query:
        {query}

        Available tools:
        {available_tools}

        Your task:
        Return only the exact name of the best matching tool from the list above.
        If none apply, return "general_chat".
        """
        )
                
        self.routing_chain = self.routing_prompt | self.llm | StrOutputParser()
    
    def route_query(self, query: str) -> str:
        """Route a query to the appropriate tool."""
        tool_descriptions = [f"- {tool.name}: {tool.description}" for tool in self.tools]
        available_tools = "\n".join(tool_descriptions)
        
        result = self.routing_chain.invoke({
            "query": query,
            "available_tools": available_tools
        })
        
        tool_name = result.strip().lower()
        return tool_name if tool_name in self.tool_map else "general_chat"
    
    def execute_tool(self, tool_name: str, query: str) -> str:   # ✅ Now inside the class
        """Execute the selected tool with the query."""
        if tool_name not in self.tool_map:
            return "I'm not sure how to help with that. Could you please rephrase your question?"
        
        tool = self.tool_map[tool_name]
        
        param_extraction_prompt = PromptTemplate(
            input_variables=["query", "tool_description"],
template = """
You are a parameter extraction engine. Your job is to return ONLY the key parameter values needed for the selected tool.

Available tools and their expected parameters:
1. Weather Search Tool → expects: location (and optional date/time if given)
2. Calculator Tool → expects: numbers and operators (exactly as they appear)
3. News Search Tool → expects: topic or keywords

User Query:
{query}

Tool description:
{tool_description}

Strict Output Rules:
- Return only the parameter values — no extra words, punctuation, or explanation.
- If location is multi-word, keep it intact (e.g., "New York City").
- For Calculator, keep operators exactly as in the query (+, -, *, /, ^).
- If no parameters are found, return "NONE".
- If multiple parameters exist, separate them with commas.

Examples:
Query: "What's the weather like in Tokyo tomorrow?"
Output: Tokyo, tomorrow

Query: "Calculate 15 * 23"
Output: 15, *, 23

Query: "Find news about artificial intelligence"
Output: artificial intelligence

Now, return ONLY the parameter(s) for the given query.
"""
        )
        
        param_chain = param_extraction_prompt | self.llm | StrOutputParser()
        
        parameter = param_chain.invoke({
            "query": query,
            "tool_description": tool.description
        }).strip()
        
        try:
            return tool._run(parameter)
        except Exception as e:
            return f"Error executing tool: {str(e)}"
    
def execute_tool(self, tool_name: str, query: str) -> str:
        """Execute the selected tool with the query."""
        if tool_name not in self.tool_map:
            return "I'm not sure how to help with that. Could you please rephrase your question?"
        
        tool = self.tool_map[tool_name]
        
        param_extraction_prompt = PromptTemplate(
            input_variables=["query", "tool_description"],
            template="""
            You are a helpful assistant.  
            Extract the required parameter(s) from the user query for the tool described below.

            Tool description:
            {tool_description}

            User Query:
            {query}

            Return ONLY the extracted parameter(s), nothing else.
            """
        )
        
        param_chain = param_extraction_prompt | self.llm | StrOutputParser()
        
        parameter = param_chain.invoke({
            "query": query,
            "tool_description": tool.description
        }).strip()
        
        try:
            return tool._run(parameter)
        except Exception as e:
            return f"Error executing tool: {str(e)}"

class ConversationRouter:
    """Advanced router that maintains conversation context."""
    
    def __init__(self, llm: ChatGoogleGenerativeAI, tools: List[BaseTool]):
        self.llm = llm
        self.query_router = QueryRouter(llm, tools)
        self.conversation_history = []
    
    def process_message(self, message: str) -> str:
        """Process a message with conversation context."""
        # Add to conversation history
        self.conversation_history.append({"role": "user", "content": message})
        
        # Route the query
        tool_name = self.query_router.route_query(message).strip().lower()

        
        if tool_name == "general_chat":
            response = self._handle_general_chat(message)
        else:
            response = self.query_router.execute_tool(tool_name, message)
        
        # Add response to history
        self.conversation_history.append({"role": "assistant", "content": response})
        
        return response
    
    def _handle_general_chat(self, message: str) -> str:
        """Handle general conversation that doesn't require tools."""
        context = "\n".join([
            f"{msg['role']}: {msg['content']}" 
            for msg in self.conversation_history[-4:]  # Last 4 messages for context
        ])
        
        general_prompt = PromptTemplate(
            input_variables=["context", "message"],
            template="""Previous conversation context:
{context}

User message: {message}

Please respond naturally to the user's message, considering the conversation context."""
        )
        
        general_chain = general_prompt | self.llm | StrOutputParser()
        return general_chain.invoke({"context": context, "message": message})