'''
Connector between Python and azure video indexer
'''
import os
import logging
import time
import requests
import yt_dlp
from azure.identity import DefaultAzureCredential

logger = logging.getLogger("video_indexer")


AZURE_VI_NAME="azure-yt-compliance-video-indexer"
AZURE_VI_LOCATION="eastus"
AZURE_VIDEO_INDEXER_ENDPOINT="56bd87b3-1daf-4859-ab3d-b74c95fa4b04"
AZURE_SUBSCRIPTION_ID="Azure subscription 1"
AZURE_RESOURCE_GROUP="azureYTcompliance"

class VideoIndexerService:
    def __init__(self):
        self.subscription_id = os.getenv("AZURE_SUBSCRIPTION_ID")
        self.resource_group = os.getenv("AZURE_RESOURCE_GROUP")
        self.account_id = os.getenv("AZURE_VI_ACCOUNT_ID")
        self.location = os.getenv("AZURE_VI_LOCATION")
        self.vi_name= os.getenv("AZURE_VI_NAME")
        self.credential = DefaultAzureCredential()
        
    def get_access_token(self):
        '''
        Get access token for Azure Video Indexer API
        '''
        try:
            token_object = self.credential.get_token("https://management.azure.com/.default")
            return token_object.token
        except Exception as e:
            logger.error(f"Error getting access token: {e}")
            raise
        
        
    def get_account_token(self,arm_access_token):
        '''
        Exchanges the ARM token for video indexer account team
        '''
        
        url = (
            f"https://management.azure.com/subscriptions/{self.subscription_id}"
            f"/resourceGroups/{self.resource_group}"
            f"/providers/Microsoft.VideoIndexer/accounts/{self.vi_name}"
            f"/generateAccessToken?api-version=2024-01-01"
        )
        
        headers = {"Authorization": f"Bearer {arm_access_token}"}
        payload = {"permissionType": "Contributor","scope": "Account"}
        
        response = requests.post(url, headers=headers, json=payload)
        if response.status_code != 200:
            raise Exception(f"Error getting account token: {response.text}")
        return response.json().get("accessToken")
        
    def download_youtube_video(self,url,output_path="temp_video.mp4"):
        '''
        Download youtube video using yt-dlp
        '''
        
        logger.info(f"Downloading video from {url} to {output_path}")
        ydl_opts = {
            'format': 'best[ext=mp4]',
            'outtmpl': output_path,
            'quiet': True,
            'overwrites': True,
        }
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            logger.info(f"Video downloaded successfully to {output_path}")
            return output_path
        except Exception as e:
            raise Exception(f"Error downloading video: {e}")
        
        
    def upload_video(self,video_path,video_name):
        arm_token = self.get_access_token()
        vi_token = self.get_account_token(arm_token)
        
        api_url = f"https://api.videoindexer.ai/{self.location}/Accounts/{self.account_id}/Videos"
        
        parms = {
            "accessToken": vi_token,
            "name": video_name,
            "privacy": "Private",
            "indexingPreset": "Default"        
        }
        
        logger.info(f"Uploading video")
        
        with open(video_path, 'rb') as video_file:
            files = {'file': video_file}
            response = requests.post(api_url, params=parms, files=files)
            
        if response.status_code != 200:
            raise Exception(f"Error uploading video: {response.text}")

        return response.json().get("id")

        
    def wait_for_processing(self,video_id):
        '''
        Wait for video processing to complete
        '''
        logger.info("Waiting for video processing to complete...")
        while True:
            arm_token = self.get_access_token()
            vi_token = self.get_account_token(arm_token)

            url = f"https://api.videoindexer.ai/{self.location}/Accounts/{self.account_id}/Videos/{video_id}/Index"

            parms = {
                "accessToken": vi_token,
            }
            response = requests.get(url, params=parms)
            data = response.json()

            state = data.get("state")
            if state == "Processed":
                return data
            elif state == "Failed":
                raise Exception("Video Indexing failed.")
            elif state == "Quarantined":
                raise Exception("Video is quarantined.")
            logger.info(f"Current state: {state}. Checking again in 30 seconds...")
            time.sleep(30)
            
    def extract_data(self,vi_json):
        
        transcript_lines = []
        for v in vi_json.get("videos", []):
            for insight in v.get("insights", {}).get("transcript", []):
                transcript_lines.append(insight.get("text"))
        
        ocr_lines = []
        for v in vi_json.get("videos", []):
            for insight in v.get("insights", {}).get("ocr", []):
                ocr_lines.append(insight.get("text"))
                
        return {
            "transcript": " ".join(transcript_lines),
            "ocr": ocr_lines,
            "video_metadata": {
                "duration": vi_json.get("summarizedInsights", {}).get("duration"),
                "platform": "youtube"
            }
            
        }
        