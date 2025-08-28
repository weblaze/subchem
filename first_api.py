import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel
from typing import Dict
import re
import gem  # Ensure the 'gem' module is correctly imported and functioning

app = FastAPI()

class raw_data(BaseModel):
    data: Dict[str, str]

class textmodel(BaseModel):
    text: str

# CORS middleware to handle cross-origin requests
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows requests from any origin
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods (POST, GET, etc.)
    allow_headers=["*"],  # Allows all headers
)

@app.post("/receive")
async def receive_json(data: raw_data):
    data_list = data.dict()
    for value in data_list.values():
        val = value["additionalProp1"]
        
    # Process input with gem functions
    first_prompt_op = gem.first_prompt(val)
    filtered_pr = re.sub(r"[\[\]']", "", str(first_prompt_op))
    filtered_pr_list = filtered_pr.split(",")
    print(filtered_pr_list)
    chem_list=""
    for i in filtered_pr_list:
        chem_list=chem_list+f"{i}"+', '
    print(chem_list)

    final_ans = gem.chat_chem(filtered_pr)
    final_ans = re.sub(r'\s{2,}', ' ', final_ans)
    final_ans = re.sub(r'\*', '', final_ans)
    final_ans = re.sub(r'\n\s*\n', '\n\n', final_ans)
    final_ans = re.sub(r'^\s+|\s+$', '', final_ans, flags=re.MULTILINE)

    return {"values": final_ans,
            "list":chem_list}

@app.post("/continue")
async def continue_chat(data: textmodel):
    ans = gem.chat_prompt(data.text)  # Ensure gem.chat_prompt works correctly
    return {"response": ans}
