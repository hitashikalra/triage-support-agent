import os
from dataclasses import dataclass
@dataclass(frozen=True)
class Settings:
    salesforce_instance_url:str=os.getenv('SALESFORCE_INSTANCE_URL','').rstrip('/')
    salesforce_access_token:str=os.getenv('SALESFORCE_ACCESS_TOKEN','')
    aws_region:str=os.getenv('AWS_REGION','us-east-1')
    cloudwatch_enabled:bool=os.getenv('ENABLE_CLOUDWATCH','false').lower()=='true'
    cloudwatch_namespace:str=os.getenv('CLOUDWATCH_NAMESPACE','Portfolio/Triage')
settings=Settings()
