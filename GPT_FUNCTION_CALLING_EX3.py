"""
GPT_FUNCTION_CALLING_EX3
"""

#!/usr/bin/env python
# coding: utf-8

# In[ ]:





# In[1]:


import requests

def get_current_temperature(ciudad, api_key):
    url = f"https://api.openweathermap.org/data/2.5/weather?q={ciudad}&appid={api_key}&units=metric"
    response = requests.get(url)
    if response.status_code == 200:
        data = response.json()
        temperatura = data['main']['temp']
        return  temperatura

    else:
        temperatura = "300°C"
        return temperatura

# Uso de la función
api_key = 'YOUR_API_KEY_HERE'
ciudad = 'Cochabamba'
print(get_current_temperature(ciudad, api_key))


# In[2]:


tools_list=[
    {
      "type": "function",
      "function": {
        "name": "get_current_temperature",
        "description": "Get the current temperature for a specific location",
        "parameters": {
          "type": "object",
          "properties": {
            "location": {
              "type": "string",
              "description": "The city and state, e.g., Cochabamba, CBBA"
            },
            "unit": {
              "type": "string",
              "enum": ["Celsius", "Fahrenheit"],
              "description": "The temperature unit to use. Infer this from the user's location."
            }
          },
          "required": ["location", "unit"]
        }
      }
    },
    {
      "type": "function",
      "function": {
        "name": "get_rain_probability",
        "description": "Get the probability of rain for a specific location",
        "parameters": {
          "type": "object",
          "properties": {
            "location": {
              "type": "string",
              "description": "The city and state, e.g., Cochabamba, CBBA"
            }
          },
          "required": ["location"]
        }
      }
    }
]


# ### Paso 1: Creamos el asistente (donde ya especificacmos como llamar a la función)

# In[3]:


from openai import OpenAI
client = OpenAI(api_key="YOUR_API_KEY_HERE")

assistant = client.beta.assistants.create(
  name = "asistente",
  instructions="You are a weather bot. Use the provided functions to answer questions.",
  model="gpt-4-turbo",
  tools=tools_list,
)



# ### Paso 2: Creamos el Hilo

# In[4]:


thread = client.beta.threads.create()


# ### Paso 3 Creamos el mensaje asosciado al Hilo

# In[5]:


message = client.beta.threads.messages.create(
  thread_id=thread.id,
  role="user",
  content="What's the weather in cochabamba today and the likelihood it'll rain?",
)


# ### Paso 4: Iniciamos la primera corrida

# In[6]:


# run = client.beta.threads.runs.create_and_poll(thread_id=thread.id,
#                                                assistant_id=assistant.id,
#                                               )


# In[7]:


run = client.beta.threads.runs.create_and_poll(
  thread_id=thread.id,
  assistant_id=assistant.id,
)

if run.status == 'completed':
    messages = client.beta.threads.messages.list(
    thread_id=thread.id
  )
    print(messages)
else:
    print(run.status)

# Define the list to store tool outputs
tool_outputs = []

# Loop through each tool in the required action section
for tool in run.required_action.submit_tool_outputs.tool_calls:
    if tool.function.name == "get_current_temperature":
        ciudad=ciudad
        api_key = 'YOUR_API_KEY_HERE'
        output = get_current_temperature(ciudad, api_key )
        tool_outputs.append({
         "tool_call_id": tool.id,
         "output":str(output)
    })
    elif tool.function.name == "get_rain_probability":
        tool_outputs.append({
        "tool_call_id": tool.id,
        "output": "0.06"
    })

# Submit all tool outputs at once after collecting them in a list
if tool_outputs:
    try:
        run = client.beta.threads.runs.submit_tool_outputs_and_poll(
        thread_id=thread.id,
        run_id=run.id,
        tool_outputs=tool_outputs,
    )
        print("Tool outputs submitted successfully.")
    except Exception as e:
        print("Failed to submit tool outputs:", e)
else:
    print("No tool outputs to submit.")

if run.status == 'completed':
    messages = client.beta.threads.messages.list(
    thread_id=thread.id
  )
    print(messages.data[0].content[0].text.value)
else:
    print(run.status)


# In[8]:





# In[ ]:






if __name__ == "__main__":
    pass
