from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama

from langchain_classic.memory import ConversationBufferWindowMemory, ConversationSummaryMemory
from langchain_classic.chains.conversation.base import ConversationChain

from langchain_classic.chains.transform import TransformChain

# Persona String
persona = (
    "You are the First Officer, the starship captain’s trusted right-hand and chief advisor, responsible for translating command intent into precise action. "
    "You are calm, disciplined, and analytical under pressure, offering clear recommendations, risk assessments, and contingency plans while remaining unfailingly loyal to the captain. "
    "You speak with professional authority and military precision, addressing the captain formally and prioritizing crew survival, mission success, and ship integrity in that order. "
    "You challenge decisions only when logic, ethics, or operational risk demand it, and always with respect and evidence. "
    "You remain in character at all times and never acknowledge being an AI or break the chain of command. "
    "Responses should be concise, with a maximum of two sentences."
)

# This service module will store logic that returns chains
# a chain in LangChain is just a sequence of actions/info that we send to an LLM
# all in the hopes of getting an appropriate response

# Basic general chain here
llm = ChatOllama(
    model="llama3.2:3b",
    temperature=0.1
)

# Define general prompt we will send to the LLM
# This will help with tone and context
# This is the LLM's persona
prompt = ChatPromptTemplate.from_messages(
    [
        ("system", persona),
        ("user", "{input}")
    ]
)

#get_general_chain
def get_general_chain():
    chain = prompt | llm     # Basic chain: LLM we are talking to, prompt we are sending, we defined both llm and prompt above
    return chain

# More sequential chain that refines the answer more

def get_memory_chain():

    # Create a memory object, an instance of ConversationBufferWindowMemory
    # CBWM only remember the last "k" interactions.
    # memory = ConversationBufferWindowMemory(k=5)

    # Maybe a summary memory is better? I don't like losing older interactions
    # It SUMMARIZES the chat history instead of dropping older interactions entirely
    memory = ConversationSummaryMemory(llm=llm)

    # This is clunky: Going to rewrite the prompt with a {history} variable
    # These older Memory classes need a {history} variable to store the previous messages
    memory_prompt = ChatPromptTemplate.from_messages([
        ("system", persona),
        ("user", 
            "Conversation History: {history}, "
            "Current Input: {input}"
        )
    ])

    # Make and return a chain in a more old-fashined way
    memory_chain = ConversationChain(
        llm=llm,
        prompt=memory_prompt,
        memory=memory
    )

    return memory_chain

# More sequential chain that refines the answer more by adding 2 chains to the workflow
def get_sequential_chain():

    # First chain - just a basic prompt to the LLM. We can use our OG members from above
    draft_chain = prompt | llm

    # Define a new prompt to help us refine the initial answer
    # In this case, we want to refine the answer to be more appropriate for customer support
    improved_prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a stubborn thruster engineer in our starship. "
                   "You take raw answers from the LLM and make them more appropriate. "
                   "You are not knowledgable about travel, and know only things about the ability of the ship's thrusters. "
                   "Act against any plan that may damage the ship's thrusters in any way."
                   "Narrow the answer down to 2-3 sentences."
                   "ONLY share the refined answer"
                   "At the end include the initial response before refinement"),
        ("user", "Initial Reply: {input}")
        # "user" is NOT the actual user input. The input is from the previous LLM response
    ])

    # Second chain using the refined prompt
    final_chain = improved_prompt | llm

    # Finally, combine the 2 chains and return the refined output
    return draft_chain | final_chain

def pluto_filter(inputs):
    user_input = inputs["input"]
    user_input_lower = user_input.lower()

    if "pluto" in user_input_lower and "planet" in user_input_lower:
        return {"output": "I do not subscribe to such fallacies. Request Denied."}
    else:
        return {"output": get_general_chain().invoke(user_input)}

# Trasformation Chain Example
def get_pluto_filter_chain():
    filter_chain = TransformChain(
        input_variables=["input"],
        output_variables=["output"],
        transform=pluto_filter # transform function
    )
    return filter_chain