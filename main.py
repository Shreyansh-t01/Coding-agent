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


def run_python(list):
    try :
       output =  subprocess.run(list,capture_output=True)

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

def list_file(path):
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



    






