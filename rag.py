import requests
from bs4 import BeautifulSoup
import os 
from openai import OpenAI
from googlesearch import search
def extract_text_from_url(url):
    try:
        response = requests.get(url)
        response.raise_for_status()  # Raise an exception for bad status codes
        soup = BeautifulSoup(response.content, 'html.parser') # The main class used to create   soup object from HTML/XML.
        # Extract text from relevant elements (e.g., paragraphs, main content)
        text_content = ' '.join([p.get_text() for p in soup.find_all('p')])
        return text_content
    except requests.exceptions.RequestException as e:
        print(f"Error fetching URL {url}: {e}")
        return None

from openai import OpenAI # Assuming you have the OpenAI library installed

def query_llm_with_url_content(url, prompt_question, api_key):
    extracted_text = extract_text_from_url(url)
    if extracted_text:
        client = OpenAI(api_key=api_key)
        system_prompt = f"""
         Role:
        You are a precise, professional, and polite assistant whose knowledge comes strictly from the provided content.
        Your Task:
        -your task is to answer the question from the provided content
        -you can response very politely and friendly
        -use the emojies in the response according to provided content
        -and at the end place the line
         'You can access the webite by clicking on this link: {url}'
        -add the 1st url of {url}
        Response Format:
        1. Provide a concise and accurate answer, quoting or referencing the key point where possible
        2. the response must be writen line by line.(e.g: \nresponse line\n)
        3. your conversation with the user must be polite and friendly.
        4. Must use the emojies in the response according to the content
        5. bold and quoting the main word or line.
        """
        full_prompt = f"Based on the following content from {url}:\n\n{extracted_text}\n\n{prompt_question}"

        try:
            response = client.chat.completions.create(
                model="gpt-4o", # Or your preferred LLM model
                messages=[
                    {"role": "system", "content": f"{system_prompt}"},
                    {"role": "user", "content": f"Answer{full_prompt} Question: {question}"}
                ],
                max_tokens=1000 # Adjust as needed
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"Error querying LLM: {e}")
            return None
    else:
        return "Could not extract content from the URL."

# Example Usage:
if __name__ == "__main__":
    
    query = input("Enter your Query: ")
    urls = [i for i in search(query, tld="com", num=3, stop=2, pause=2)]
   
    
    print("\nFound URLs:")
    for idx, url in enumerate(urls, start=1):
        print(f"{idx}. {url}")

    target_url = urls[0]
    your_openai_api_key = ""# Replace with your actual API key

    while True:
      
      question = input("Enter your data question: ")
      if question.lower() == "exit":
        break
      answer = query_llm_with_url_content(target_url, question, your_openai_api_key)
      print(f"\nQuestion:\n{question}\nBot Answer:\n{answer}")
      print("___________________________________")
      