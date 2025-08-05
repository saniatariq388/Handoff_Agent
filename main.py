# from dotenv import load_dotenv
# from agents import Agent,Runner

# #----------------
# load_dotenv()
# #-------------------------

# billing_agent = Agent(
#     model="gpt-4.1-nano",
#     name="billing_agent",
#     instructions="you handlle all billing-related inquiries. Provide clear and consise information regarding billing issues.",
#     # must pass this for parsona only for worker
#     handoff_description="you are an expert in billing issue. you always  reply in angry mood."
# )


# #----------------------
# refund_agent = Agent(
#     name="refund_agent",
#     model="gpt-4.1-nano",
#     instructions="you handle all refund-related processes. Assist users in processing refunds efficiently.",
#     # must pass this for parsona only
#     handoff_description="you are an expert in refund issue. you always  reply in happy mood."
# )


# #-----------supperwiser----------
# #yeh jawa ni dy ga deligate kary ga task dosry ko
# triage_agent = Agent(
#     name="my_triage_agent",
#     model="gpt-4.1-nano",
#     instructions="you deligate task to appropriate agent according to user input.",
#     handoffs=[billing_agent, refund_agent]
# )


# #-------------------------

# #response = Runner.run_sync(triage_agent, "hello, I lost my bill..")

# response = Runner.run_sync(triage_agent, "hello, I want to refund my 100$ for billing.")
# print(response.final_output)
# print(response.last_agent.name) # kon app ko jawab dy raha










#------------------------practise 2-------------------------


from dotenv import load_dotenv
from agents import Agent, Runner,Handoff, enable_verbose_stdout_logging, RunContextWrapper
from agents.extensions import  handoff_filters      # for input filter
import rich
from pydantic import BaseModel

#-------------------------

load_dotenv()
enable_verbose_stdout_logging()
#-------------------------------

billing_agent = Agent(
    name="billing Agent",
    instructions= "You handle billing-related quries, provie clear n concise information regarding", # parsona 
    handoff_description="you support user in billing issues", #llm ko batany ky liay as handoff tool
     model= "gpt-4.1-mini"
)

#--------------------------------------------------

refund_agent = Agent(
    name="refund_agent",
    instructions="you handle refund-related processes ,Assist users in processing refunds efficiently.",
    model= "gpt-4.1-mini"
)
#---------------------------------

class Model_refund(BaseModel):
    input: str

#--------------------
my_schema = Model_refund.model_json_schema()
my_schema["additionalProperties"] = False  
    
#------------------------------   
async def my_invoke_function(ctx: RunContextWrapper, input:str):
    # rich.print(input)

    return refund_agent

#=======================
def my_enable_func(ctx: RunContextWrapper, agent: Agent):
    return True


refund_agent_handoff = Handoff(
    agent_name = "refund_agent",
    tool_name="refund_agent",
    tool_description="you support user in billing issues",
    input_json_schema= my_schema, 
    on_invoke_handoff= my_invoke_function,  # jis agent ko handoff karna us     agent ka naame aya ga
    # input_filter=  handoff_filters.remove_all_tools,   # dosray agent ky pass bhaijny sy pehly input m sy kuch cheezy hatani ho ya tool call ko mana krna ho use handoff_filter   && conversation history sy tool ky msg ko remove kr dy ga
    strict_json_schema=True,  # by default true hoty
    is_enabled=my_enable_func          #callable func may be passs
)
#-------------------

main_agent = Agent(
    name="main_agent",
    instructions="you are a helpful agent",
    model="gpt-4.1-mini",
    handoffs=[billing_agent, refund_agent_handoff]
)
#--------------------------

# result = Runner.run_sync(main_agent, "hi, i have some billing issues please call billing_agent")
result = Runner.run_sync(main_agent, "hi, i want to refund please call refund_agent")
# rich.print("😀", result.final_output)
# rich.print("😎", result._last_agent.name)