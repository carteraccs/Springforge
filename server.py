from mcp.server.fastmcp import FastMCP
from layout import describe,digest,plan,ROOT
from editor import inventory,swap,create_folder
from workflow import snapshot,preview
import subprocess,base64
from batch import describe_all,build
mcp=FastMCP('springforge')
@mcp.tool()
def inspect_layout()->dict:
    """Read all pages, including read-only dock and nested folder contents."""
    _,data=snapshot();return {'hash':digest(data),'items':inventory(data),'dock':describe_all(data)[0],'pages':describe_all(data)[1:],'usage_frequency_available':False}
def result(uid,before,after):
    return {'before':inventory(before),'after':inventory(after),'file':str(preview(before,after,uid)),'apply_instruction':'Open GUI or run python3 cli.py apply FILE --confirm yourself.'}
@mcp.tool()
def preview_layout(order:list[str])->dict:
    """Preview reordering direct apps only; no phone writes."""
    uid,data=snapshot();return result(uid,data,plan(data,order))
@mcp.tool()
def preview_swap(page:int,slot:int,target_page:int,target_slot:int)->dict:
    """Preview app/folder or compatible widget swap."""
    uid,data=snapshot();return result(uid,data,swap(data,page,slot,target_page,target_slot))
@mcp.tool()
def preview_folder(name:str,positions:list[list[int]],template_page:int,template_slot:int)->dict:
    """Preview grouping 2–9 apps using a supported existing folder as template."""
    uid,data=snapshot();return result(uid,data,create_folder(data,name,positions,(template_page,template_slot)))
@mcp.tool()
def app_icon(bundle_id:str)->dict:
    """Retrieve an installed app icon as base64 PNG."""
    snapshot(); raw=subprocess.check_output([str(ROOT/'bridge'),'icon',bundle_id],timeout=10);return {'png_base64':base64.b64encode(raw).decode()}
@mcp.tool()
def preview_batch(expected_hash:str,groups:list[dict],order:list[str]|None=None,compact:bool=False)->dict:
    """Build ONE cumulative preview from current device layout. groups contains objects with name and bundle_ids (2–9 direct apps each). IDs must be unique across groups. Optional order lists all remaining direct app IDs after grouping. compact fills earlier unprotected pages using observed capacity and removes trailing empty pages. Dock, existing folder contents and widget/unknown pages are preserved. No device writes. Use hash from inspect_layout."""
    uid,data=snapshot()
    if digest(data)!=expected_hash: raise ValueError('Layout changed; inspect again')
    after=build(data,groups,order,compact)
    r=result(uid,data,after);r['pages_before']=len(data)-1;r['pages_after']=len(after)-1;r['layout']=describe_all(after);return r
if __name__=='__main__':mcp.run(transport='stdio')
