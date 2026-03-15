from config import APIKEY
import requests
import base64
import os
import re#evaluate user input
from PIL import Image
#API key configuration
API_URL="https://router.huggingface.co/v1/chat/completions"
HEADERS={
    "Authorization": f"Bearer {APIKEY}",
    "Content-Type":"application/json"
}
VISION_MODEL = "Qwen/Qwen2.5-VL-7B-Instruct:together" #look at image generation caption
TEXT_MODEL = "openai-community/gpt2" #rewrite the caption as short as possible
#convert image into data url
def imagetodataurl(image_path:str)->str:
    #open image in binary mode
    with open(image_path,'rb')as f:
        encoded=base64.b64encode(f.read()).decode('utf-8')
    return f'data:image/png;base64,{encoded}'
#extract text(convert image to text)
def extract_text(response_json:dict)->str:
    if 'choices' in response_json:
        #several outputs from the url
        return response_json['choices'][0]['message']['content'].strip()
    if isinstance(response_json,list) and len(response_json)>0:
        if 'generated_text' in response_json[0]:#if we have several responses
            return response_json[0]['generated_text'].strip()
        #only one response
        if 'generated_text' in response_json:
            return response_json['generated_text'].strip()
        return ''
    