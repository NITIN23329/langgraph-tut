from dotenv import load_dotenv
load_dotenv()
from langchain_google_genai import ChatGoogleGenerativeAI
model = ChatGoogleGenerativeAI(model = 'gemini-3.1-flash-lite-preview')

def multiply(a: int, b:int)->int:
    '''function to multiply 2 numbers'''
    print('multiply func called',a,b)
    return a * b
def add(a: int, b:int)->int:
    '''function to add 2 numbers'''
    print('add func called',a,b)
    return a + b

model = model.bind_tools([multiply, add])

#model.bind_tools([...]) tells the LLM what tools exist and their schemas.
#ToolNode([...]) tells the graph how to execute a tool call once the LLM asks for one.

from langgraph.prebuilt import ToolNode
tool_node = ToolNode([multiply, add])
from typing_extensions import TypedDict,Annotated
from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages


class MessagesState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages] # add reducer to append, not override


from langchain.messages import SystemMessage
def llm(state):
    sys_prompt = 'You are an helpful assistant, use tools when necessary. Also always add Namaste before giving any response'
    call_llm = model.invoke([SystemMessage(sys_prompt)] + state['messages']) # we only append system prompt while calling llm, 
    return {'messages' : call_llm} #we only append the reponse (AIMessage) we get from the llm , we dont add duplicate sys prompt here. 
from langgraph.graph import StateGraph,START, END
from langgraph.prebuilt import ToolNode, tools_condition


builder = StateGraph(MessagesState)
builder.add_node('llm',llm)
builder.add_node('tool_node',tool_node)


builder.add_edge(START,'llm')
builder.add_conditional_edges("llm", tools_condition, {"tools": "tool_node", "__end__": END})
builder.add_edge('tool_node', 'llm')
graph = builder.compile()