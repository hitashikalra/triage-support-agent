import logging
from fastmcp import FastMCP
from .agent import context,draft,approve,send
from .crm import CRMError
logging.basicConfig(level=logging.INFO,format='%(asctime)s %(levelname)s %(name)s %(message)s')
mcp=FastMCP('triage-support-agent')
@mcp.tool()
async def get_ticket_context(ticket_id:str)->dict:
    """Retrieve support case and account context. Does not modify Salesforce."""
    try: return await context(ticket_id)
    except CRMError as exc: return {'error':str(exc)}
@mcp.tool()
async def draft_reply(ticket_id:str)->dict:
    """Create a response draft for human review; never sends a message."""
    try: return await draft(ticket_id)
    except CRMError as exc: return {'error':str(exc)}
@mcp.tool()
def approve_reply(draft_id:str,reviewer:str)->dict:
    """Approve a draft after a human has reviewed its contents."""
    try: return approve(draft_id,reviewer)
    except ValueError as exc: return {'error':str(exc)}
@mcp.tool()
async def send_approved_reply(draft_id:str)->dict:
    """Attempt to send an approved draft. Live sending remains disabled until an org-specific adapter is implemented."""
    try: return await send(draft_id)
    except (ValueError,PermissionError,CRMError) as exc: return {'error':str(exc)}
if __name__=='__main__': mcp.run()
