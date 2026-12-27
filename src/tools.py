import os

def read_file(path): 
    with open(path) as f:
        return f.read()[:4000]

def list_files(path):
    paths = []
    for root,_,filenames in os.walk(path):
        for name in filenames:
            paths.append(os.path.join(root, name))
    return "\n".join(paths)

    


TOOLS = [
    {
        "name":"read_file",
        "description":"Read the contents of a single file at the given path. Returns the file's text, truncated to the first 4000 characters.",
        "input_schema":{
            "type":"object",
            "properties":{
                "path":{
                    "type":"string",
                    "description":"Path to the file ,relative to the project root"
                },
            },
            "required":["path"],
            "additionalProperties": False,
        },
        "strict":True,
    }, 
    {
            "name":"list_files",
            "description":"Fetch all the files present at the given path. Returns one file path per line",
            "input_schema":{
                "type":"object",
                "properties":{
                    "path":{
                        "type":"string",
                        "description":"Path to the Directory ,relative to the project root",
                    },
                },
                "required":["path"],
                "additionalProperties": False,
            },
            "strict":True,
        }, 

]

def execute_tools(name, args):
    if name == "read_file":
        return read_file(args["path"])
    elif name == "list_files":
        return list_files(args["path"])
    return f"unknown tool: {name}"