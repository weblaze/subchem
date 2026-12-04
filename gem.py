import os
import json
import google.generativeai as genai
from google.generativeai.types import HarmCategory, HarmBlockThreshold
import requests
from bs4 import BeautifulSoup
genai.configure(api_key=os.environ["GEMINI_API_KEY"])  # set GEMINI_API_KEY before running
with open('my_list.json', 'r') as f:
    data = json.load(f)
name_of_agent=[]
link_of_agent=[]
for alph in data:
    for chem in alph:
        name_of_agent.append(chem[0])
        link_of_agent.append(chem[1])
name_of_agent_str=str(name_of_agent)
type(name_of_agent)

chat_model=genai.GenerativeModel("models/gemini-1.5-flash")
chat = chat_model.start_chat()

instruction=("You're a industrial chemical engineer with years of experience in assessing the risk and quality of chemicals, and with suggesting safer alternatives to chemicals."
             "I want you to extract the list of chemicals from the user's inputs that match the list that will be provided to you. return me the response in the form of a python list dont provide me with code provide me with a bare python list"
             "I want you to extract the list of chemicals from the user's inputs that match the list, in the increasing order of their toxicity"
             "I want you to use your inteligence to guess the chemicals they are using if they only mention a process of any sort"             
             "you are not allowed to speak in any way other than the python list"
             "here is the python list of chemicals: " + name_of_agent_str)
text_extraction = genai.GenerativeModel("models/gemini-1.5-flash",system_instruction=instruction)

def first_prompt(prompt):
    response = text_extraction.generate_content(prompt, safety_settings={
        HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_NONE,
        HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_NONE,
        HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT:  HarmBlockThreshold.BLOCK_NONE })
    return response.text

def chat_prompt(prompt):
    response = chat.send_message(prompt, safety_settings={
        HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_NONE,
        HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_NONE,
        HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT:  HarmBlockThreshold.BLOCK_NONE })
    return response.text

def chat_chem(chem_ls):
    prompt="based on the information given below, Give me safer and eco friendlier alternative chemicals to it along side each ones pros and cons: "
    for i in chem_ls.split(","):
        print(prompt)
        print(i)
        prompt=prompt+" "+get_chemical(i)
    print(prompt)
    response = chat.send_message(prompt, safety_settings={
        HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_NONE,
        HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_NONE,
        HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT:  HarmBlockThreshold.BLOCK_NONE })
    return response.text

def extract_data(soup,label):
    result = soup.find('div', text=label)
    if result:
        return result.find_next_sibling('div').text.strip()
    return None
def get_chemical(chem):
    chem=chem.strip()
    print("ran get_chemical")
    if chem in name_of_agent:
        print("found chem")
        print(name_of_agent.index(chem))
        url=link_of_agent[name_of_agent.index(chem)]
        response = requests.get(url)
        soup = BeautifulSoup(response.content, 'html.parser')
        data = {
            "Agent Name": extract_data(soup,"Agent Name"),
            "CAS Number": extract_data(soup,"CAS Number"),
            "Formula": extract_data(soup,"Formula"),
            "Major Category": extract_data(soup,"Major Category"),
            "Synonyms": extract_data(soup,"Synonyms"),
            "Category": extract_data(soup,"Category"),
            "Description": extract_data(soup,"Description"),
            "Comments": extract_data(soup,"Comments"),
            "Lethal Concentration": extract_data(soup,"Lethal Concentration"),
            "Other Poison": extract_data(soup,"Other Poison")
                }
        structured_data = {
        data['Agent Name']: {
                'CAS Number': data['CAS Number'],
                'Formula': data['Formula'],
                'Major Category': data['Major Category'],
                'Synonyms': data['Synonyms'],
                'Category': data['Category'],
                'Description': data['Description'],
                'Comments': data['Comments'],
                'Lethal Concentration': data['Lethal Concentration'],
                'Other Poison': data['Other Poison']
                }
        }
        print(structured_data)
        return str(structured_data)
    else:
        return ""