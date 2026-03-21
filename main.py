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
VISION_MODEL = "Qwen/Qwen2-VL-7B-Instruct:together"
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
#generate the description
def imagetotext(image_path:str)->str:
    #convert image to url
    dataurl=imagetodataurl(image_path)
    #Create an API request
    payload={
        'model':VISION_MODEL,
        'messages':[
            {
                'role':'user',
                'content':[
                        #instruction to the model
                        {'type':'text','text':'Describe the image clearly and simply'},
                        {'type':'image_url','image_url':{'url':dataurl}}
                ]
            }
        ],
        'max_tokens':180
    }
    #send the request
    response=requests.post(API_URL,headers=HEADERS,json=payload)
    #check if it was successful
    if response.status_code!=200:
        print('Error:',response.status_code)
        print(response.text)
        return ''
    result=response.json()
    #stract the description
    return extract_text(result)
#function to shorten the description
def shortentext(text:str)->str:
    payload={
        'model':TEXT_MODEL,
        'messages':[
            {
            'role':'user',
            'content':f"Rewrite this in a very short way:{text}"
            }
        ],
        'max_tokens':40
    }
    #send the request
    response=requests.post(API_URL,headers=HEADERS,json=payload)
    #chexxk if the request was successful
    if response.status_code!=200:
        print("Shortening error:",response.status_code)
        print(response.text)
        return text #return the original text
    result=response.json()
    #shorten the text
    shortened=extract_text(result)
    if shortened:
        return shortened
    return text
def main():
    image_path=input('Enter Image path:').strip()
    if not os.path.exists(image_path):
        print('Image file not found!')
    else:
        #generate caption
        caption=imagetotext(image_path)
        if caption:
            print('\n Full caption',caption)
            print('Short caption',shortentext(caption))
        else:
            print('Could not generate caption(description)')
if __name__=='__main__':
    main()