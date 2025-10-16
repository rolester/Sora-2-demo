import os
import requests
import json
import time
from azure.identity import DefaultAzureCredential

endpoint = "https://XXXXXXXXXXXXXXXXXXX.openai.azure.com/"

api_version = "preview"
path = f'openai/v1/videos'
params = f'?api-version={api_version}'
constructed_url = endpoint + path + params

credential = DefaultAzureCredential()
token_response = credential.get_token("https://cognitiveservices.azure.com/.default")

headers = {
  'Authorization': 'Bearer ' + token_response.token,
  'Content-Type': 'application/json',
}

body = {"model":"sora-2","prompt":"Vampires talking to a tabby cat","seconds":"8","size": "1280x720", "seconds": "8"}

job_response = requests.post(constructed_url, headers=headers, json=body)

if not job_response.ok:
    print("❌ Video generation failed.")
    print(json.dumps(job_response.json(), sort_keys=True, indent=4, separators=(',', ': ')))
else:
    print(json.dumps(job_response.json(), sort_keys=True, indent=4, separators=(',', ': ')))
    job_response = job_response.json()
    job_id = job_response.get("id")
    status = job_response.get("status")
    progress = "0"
    status_url = f"{endpoint}openai/v1/videos/{job_id}?api-version={api_version}"

    print(f"⏳ Polling job status for ID: {job_id}")
    while status not in ["completed", "failed"]:
        time.sleep(5)
        job_response = requests.get(status_url, headers=headers).json()
        status = job_response.get("status")
        progress = job_response.get("progress")
        print(f"Status: {status}", f" Progress: {progress}")
        if status == "completed":
          video_url= f"{endpoint}openai/v1/videos/{job_id}/content?api-version={api_version}"
          video_response = requests.get(video_url, headers=headers)
          if video_response.ok:
              output_filename = "outputcat.mp4"
              with open("Videos/" + output_filename, "wb") as file:
                  file.write(video_response.content)
              print(f'Generated video saved as "{output_filename}"')
