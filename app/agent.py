import logging, time, uuid, os
from .crm import CRMClient
from .config import settings
logger=logging.getLogger('triage')
CRM=CRMClient(); DRAFTS={}

def emit_metric(name:str,value:float,unit:str='Count'):
    logger.info('metric',extra={'metric_name':name,'metric_value':value,'metric_unit':unit})
    if settings.cloudwatch_enabled:
        import boto3
        boto3.client('cloudwatch',region_name=settings.aws_region).put_metric_data(Namespace=settings.cloudwatch_namespace,
          MetricData=[{'MetricName':name,'Value':value,'Unit':unit}])

async def context(ticket_id:str):
    start=time.perf_counter(); data=await CRM.get_ticket_context(ticket_id)
    emit_metric('ContextLookupLatencyMs',(time.perf_counter()-start)*1000,'Milliseconds')
    return data

async def draft(ticket_id:str)->dict:
    data=await context(ticket_id)
    # Conservative, transparent template baseline; replace with an approved Bedrock model adapter if desired.
    text=(f"Hello {data.get('account_name','there')} team,\n\n"
      f"Thank you for contacting support about: {data.get('subject','your request')}. "
      "We have reviewed the details provided and are investigating. We will follow up with the next update once the relevant checks are complete.\n\n"
      "Regards,\nSupport Team")
    draft_id=str(uuid.uuid4())
    DRAFTS[draft_id]={'ticket_id':ticket_id,'reply':text,'approved':False,'sent':False}
    emit_metric('DraftCreated',1)
    return {'draft_id':draft_id,'ticket_id':ticket_id,'reply':text,'requires_human_approval':True,'status':'pending_approval'}

def approve(draft_id:str,reviewer:str)->dict:
    item=DRAFTS.get(draft_id)
    if not item: raise ValueError('Draft not found')
    if not reviewer.strip(): raise ValueError('Reviewer identity is required')
    item.update({'approved':True,'reviewer':reviewer})
    emit_metric('DraftApproved',1)
    return {'draft_id':draft_id,'status':'approved','reviewer':reviewer}

async def send(draft_id:str)->dict:
    item=DRAFTS.get(draft_id)
    if not item: raise ValueError('Draft not found')
    if not item['approved']: raise PermissionError('Human approval is required before sending')
    result=await CRM.send_reply(item['ticket_id'],item['reply'])
    item['sent']=bool(result.get('sent'))
    emit_metric('ReplySendAttempt',1)
    return {'draft_id':draft_id,**result}
