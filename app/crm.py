import json
from pathlib import Path
import httpx
from .config import settings
SAMPLE=json.loads((Path(__file__).resolve().parents[1]/'data/sample_tickets.json').read_text())
class CRMError(RuntimeError): pass
class CRMClient:
    async def get_ticket_context(self,ticket_id:str)->dict:
        if not settings.salesforce_instance_url or not settings.salesforce_access_token:
            if ticket_id not in SAMPLE: raise CRMError('Ticket not found in local sample data')
            return SAMPLE[ticket_id]
        soql=("SELECT Id, CaseNumber, Subject, Description, Status, Priority, AccountId, "
              "Account.Name, Account.Type FROM Case WHERE CaseNumber = '") + ticket_id.replace("'","\'") + "' LIMIT 1"
        async with httpx.AsyncClient(timeout=15) as client:
            r=await client.get(settings.salesforce_instance_url+'/services/data/v60.0/query',
              params={'q':soql},headers={'Authorization':f'Bearer {settings.salesforce_access_token}'})
        if r.status_code>=400: raise CRMError(f'Salesforce query failed ({r.status_code})')
        records=r.json().get('records',[])
        if not records: raise CRMError('Ticket not found')
        case=records[0]; account=case.get('Account') or {}
        return {'ticket_id':ticket_id,'subject':case.get('Subject',''),'description':case.get('Description',''),
          'status':case.get('Status',''),'priority':case.get('Priority',''),'account_name':account.get('Name','Unknown'),
          'account_type':account.get('Type','Unknown')}
    async def send_reply(self,ticket_id:str,reply:str)->dict:
        if not settings.salesforce_instance_url or not settings.salesforce_access_token:
            return {'sent':False,'mode':'local_demo','message':'No message was sent; configure Salesforce credentials to enable sending.'}
        # Deliberately no send implementation against an unverified org schema.
        raise CRMError('Live reply sending is disabled until an org-specific, audited Case update/comment adapter is configured.')
