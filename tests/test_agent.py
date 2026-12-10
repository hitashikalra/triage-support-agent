import pytest
from app.agent import draft,approve,send,DRAFTS
@pytest.mark.asyncio
async def test_human_approval_gate():
 d=await draft('T-1001'); did=d['draft_id']
 with pytest.raises(PermissionError): await send(did)
 assert approve(did,'reviewer@example.test')['status']=='approved'
 result=await send(did)
 assert result['sent'] is False and result['mode']=='local_demo'
@pytest.mark.asyncio
async def test_unknown_ticket():
 from app.crm import CRMError
 with pytest.raises(CRMError): await draft('UNKNOWN')
