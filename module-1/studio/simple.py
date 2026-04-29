from typing import TypedDict
class MyState(TypedDict):
    graph_state: str

def node1(state):
    print('node1')
    return {'graph_state' : state['graph_state'] + 'I am'}
    
def node2(state):
    print('node2')
    return {'graph_state' : state['graph_state'] + ' Cool'}

def node3(state):
    print('node3')
    return {'graph_state' : state['graph_state'] + ' Smart'}

import random
from typing import Literal

def decide_mood(state)-> Literal["node2", "node3"]:
    if random.random() <=0.5:
        return 'node2'
    return 'node3'

from langgraph.graph import StateGraph,START,END
builder = StateGraph(MyState)

builder.add_node('node1', node1)
builder.add_node('node2', node2)
builder.add_node('node3', node3)

builder.add_edge(START, 'node1')
builder.add_conditional_edges( 'node1', decide_mood)
builder.add_edge('node2', END)
builder.add_edge('node3', END)


graph = builder.compile()