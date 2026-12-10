#  FOUR FUNCTIONALITY -->
"""
FOR FUNCTIONALITY WE HAVE FOUR FEATURES PERTICULARLY 
1. WRITE FILES 
2. READ FILES
3. RUN_PYTHON
4. LIST_FILES
"""
import os
import subprocess
import json
from openai import OpenAI
from dotenv import load_dotenv
import re

load_dotenv()

# DEFINING THE TOOLS THAT AGENT HAVE 
def write_file(path,content):
    try :
        d = os.path.dirname(path)
        if d:
            os.makedirs(d,exist_ok=True)
        with open(path,'w') as f:
                f.write(content)
                return True
    except Exception as e:
        print("Error occured while writting the files .")
    return False

def read_file(path):
    try :
        with open(path,'r') as f:
            content  = f.read()

            return json.dumps({
                "content":content,
                "status":True
            })
    except Exception as e:
        print("Error while reading the file")
        return json.dumps({
            'content':"",
            "status":False
        })


def run_python(code):
    try :
       output =  subprocess.run(['python','-c',code],capture_output=True,text=True)

       return json.dumps({
           'output':output.stdout,
           'status':True,
       })
    except Exception as e:
        print("ERROR OCCURED WHILE EXECUTING THE CODE ")
        return json.dumps({
            'output':"",
            "status":False
        })

def list_files(path):
    try:
        dir = os.listdir(path)
        return json.dumps({
            'status':True,
            'files':dir
        })

    except Exception as e:
        print("ERROR OCCURED FILE LISTING ALL THE DIRECTORIES")
        return json.dumps({
            'status':False,
            "data":""
        })

def calculate_math(expression):
    result = eval(expression)

    return result

CODE_TOOLS = {
    "read_file": {"fn": read_file, "desc": "read_file(path: str) — Read a file and return its contents."},
    "write_file": {"fn": write_file, "desc": 'write_file(path: str, content: str) — Write content to a file.'},
    "run_python": {"fn": run_python, "desc": "run_python(code: str) — Execute Python code. Returns stdout/stderr."},
    "list_files": {"fn": list_files, "desc": "list_files(path: str) — List files in a directory."},
    "calculate": {"fn": calculate_math, "desc": "calculate(expression: str) — Evaluate a math expression."},
}
    
CODE_SYSTEM_PROMPT = """You are a coding agent. You write, run, and debug Python code to solve tasks.

Available tools:
{tool_descriptions}

Format — to use a tool:

THOUGHT: <your reasoning>
ACTION: <tool_name>
ACTION_INPUT: {{"arg1": "value1", "arg2": "value2"}}

Format — when done:

THOUGHT: <final reasoning>
FINAL_ANSWER: <your answer>

## Rules
- ONE action per turn. Wait for OBSERVATION.
- After writing code to a file, always run_python to TEST it.
- If a test fails, read the error, fix the code, try again.
- Verify your work before giving FINAL_ANSWER.
- Include print() statements so you can see output.
IMPORTANT:
- You must NEVER use native function calling.
- You must NEVER invoke external or built-in tools.
- You can only communicate tool requests through plain text.
- Always follow the exact ACTION and ACTION_INPUT format.
- Never generate a native tool call.
"""

#  formatting the system prompt with tools 
tool_desc = "\n".join(
    tool['desc'] for tool in CODE_TOOLS.values()
)
FINAL_PROMPT = CODE_SYSTEM_PROMPT.format(tool_descriptions = tool_desc)


# establishing an client to call an LLM 
client  = OpenAI(
    base_url='https://api.groq.com/openai/v1',
    api_key=os.getenv('LLM_API_KEY')
)
MODEL = 'qwen/qwen3.8-27b'
# agent loop 
messages = [
    {
        'role':'system',
        'content':FINAL_PROMPT
    }
]
def run_agent(user_query,maxIterations = 15):
    messages.append({
        'role':'user',
        'content':user_query
    })


    #  looping over our model till max iterations expired or we get our final answer 
    for i in range(maxIterations):
        response  = client.chat.completions.create(
                model=MODEL,
                temperature=0.0,
               
                messages=messages
            )

        #  Now checking wether it want tool call or it has final answer ready
        msg = response.choices[0].message.content 
        print(f"LLM :- {msg}")
        messages.append({
            'role':'assistant',
            'content':msg
        })
       
        if 'FINAL_ANSWER:' in msg:
            pattern = r"FINAL_ANSWER:\s*(.*)"
            result = re.search(pattern,msg)
            print(f"The agent is ready to answer after {i+1} iterations of thinking ..")
            print(result.group(1).strip())
            return json.dumps({
                'message':'final answer generated',
                'iterations':i+1
            })
        else : 
            #  now here we will be matching the action that llm has returned to us 
            #  we need action and action input 
            pattern1 = r"ACTION:\s*(\w+)\n"
            pattern2 = r"ACTION_INPUT:\s*(\{.*\})"
            action_name = re.search(pattern1,msg)
            tool_name = action_name.group(1).strip()
            action_input =re.search(pattern2,msg) 
            tool_input = action_input.group(1).strip() if action_input else "{}"
            tool_input = json.loads(tool_input)
            # identifying the current tool and calling it with arguments
            tool = CODE_TOOLS[tool_name]['fn']
            #  calling the tool
            result  = tool(**(tool_input))
            print(f"tool called :- {tool_name}\n observation :- {result}")
            messages.append({
                'role':'user',
                'content':f"observations of the tool call :-{result}"
            })



if __name__ == '__main__':
    print('CODING AGENT IS RUNNING : - ')
    print('what are we gonna make today ?')

    while True :
        userQuery = input()

        if userQuery:
            run_agent(userQuery)
        


    




    






